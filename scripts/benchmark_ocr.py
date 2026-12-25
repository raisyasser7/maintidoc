"""Benchmark OCR (exigé par les consignes) : Tesseract 5 (fra) contre EasyOCR (fr), mêmes pages, même machine.

Pages : les 7 pages des 3 documents scannés du corpus (format pdf_scanne), rastérisées à 200 dpi.
Qualité : CER et WER par rapport à la vérité terrain (eval/verite_ocr), et rappel des « termes
critiques » (valeurs numériques, codes d'alarme, unités) : une erreur sur « +15 °C » est plus grave
qu'une erreur sur un article. Temps par page, licence, VRAM GPU et RAM maximale ajoutée : modèle
compris, et programmes lancés par Python compris (Tesseract tourne dans son propre processus).
Sortie : lignes OCR de eval/benchmark_outils.csv + eval/benchmark_ocr_detail.csv
Usage : python scripts/benchmark_ocr.py
"""
from __future__ import annotations

import csv
import re
import sys
import threading
import time
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

import psutil  # noqa: E402
import pymupdf  # noqa: E402
from PIL import Image  # noqa: E402

from src.config import CORPUS  # noqa: E402
from src.ingestion.modele import lire_inventaire  # noqa: E402
from src.ingestion.ocr import MOTEURS  # noqa: E402
from benchmark_commun import ecrire_benchmark  # noqa: E402

LICENCES = {"tesseract": "Apache 2.0 (moteur et modèles tessdata_fast)", "easyocr": "Apache 2.0"}
VERSIONS = {}


def normaliser(t: str) -> str:
    t = unicodedata.normalize("NFC", t).replace("’", "'").replace("–", "-").replace("—", "-")
    return " ".join(t.split())


def levenshtein(a, b) -> int:
    prec = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cour = [i]
        for j, cb in enumerate(b, 1):
            cour.append(min(prec[j] + 1, cour[j - 1] + 1, prec[j - 1] + (ca != cb)))
        prec = cour
    return prec[-1]


def termes_critiques(t: str) -> list[str]:
    """Valeurs chiffrées et codes : +15, 45, 3, -5, dFt, HP, E1, °C, CF-02..."""
    return re.findall(r"[+-]?\d+(?:[.,]\d+)?|\b(?:[A-Z]{1,3}\d?|d[A-Z][a-z]?\w?)\b|°C", t)


def rappel_termes(ref: str, hyp: str) -> float:
    att, obt = termes_critiques(ref), termes_critiques(hyp)
    if not att:
        return 1.0
    reste, ok = list(obt), 0
    for x in att:
        if x in reste:
            reste.remove(x)
            ok += 1
    return ok / len(att)


def pages_scannees():
    for d in lire_inventaire(CORPUS / "inventaire.csv"):
        if d.format != "pdf_scanne":
            continue
        for page in pymupdf.open(CORPUS / d.fichier):
            pix = page.get_pixmap(dpi=200, colorspace=pymupdf.csGRAY)
            img = Image.frombytes("L", (pix.width, pix.height), pix.samples)
            ref = (RACINE / "eval" / "verite_ocr" / f"{d.document_id}_p{page.number + 1}.txt").read_text(encoding="utf-8")
            yield d.document_id, page.number + 1, img, ref


class PicRam(threading.Thread):
    """Relève toutes les 5 ms la RAM du processus et de ses enfants ; garde le maximum."""

    def __init__(self):
        super().__init__(daemon=True)
        self.proc, self.fin = psutil.Process(), threading.Event()
        self.depart = self.pic = self.mesurer()

    def mesurer(self) -> int:
        total = self.proc.memory_info().rss
        for p in self.proc.children(recursive=True):
            try:
                total += p.memory_info().rss
            except psutil.Error:                   # programme terminé entre-temps
                pass
        return total

    def run(self):
        while not self.fin.wait(0.005):
            self.pic = max(self.pic, self.mesurer())

    def arreter(self) -> float:
        self.fin.set()
        self.join()
        return (self.pic - self.depart) / 2**20


def main():
    import torch
    import easyocr
    import pytesseract
    from src.ingestion.ocr import _tesseract
    _tesseract()
    VERSIONS["tesseract"] = f"Tesseract {pytesseract.get_tesseract_version()}"
    VERSIONS["easyocr"] = f"EasyOCR {easyocr.__version__} (GPU {'oui' if torch.cuda.is_available() else 'non'})"
    pages = list(pages_scannees())
    detail, synthese = [], []
    for moteur, fn in MOTEURS.items():
        ram = PicRam()                             # avant la chauffe : compte aussi le modèle chargé
        ram.start()
        fn(pages[0][2])                            # chauffe : chargement des modèles hors chronométrage
        if torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
        t_total = 0.0
        cer_n = cer_d = wer_n = wer_d = 0
        rappels = []
        for doc_id, p, img, ref in pages:
            t0 = time.perf_counter()
            hyp = fn(img)
            t_total += time.perf_counter() - t0
            r, h = normaliser(ref), normaliser(hyp)
            ce, we = levenshtein(r, h), levenshtein(r.split(), h.split())
            cer_n, cer_d, wer_n, wer_d = cer_n + ce, cer_d + len(r), wer_n + we, wer_d + len(r.split())
            rt = rappel_termes(r, h)
            rappels.append(rt)
            detail.append(dict(moteur=moteur, document_id=doc_id, page=p, cer=round(ce / max(len(r), 1), 3),
                               wer=round(we / max(len(r.split()), 1), 3), rappel_termes_critiques=round(rt, 3),
                               secondes=round(time.perf_counter() - t0, 2)))
            print(f"{moteur:9s} {doc_id:28s} p.{p}  CER {ce / max(len(r), 1):.3f}  termes {rt:.2f}")
        ram_mo = ram.arreter()
        vram = torch.cuda.max_memory_allocated() / 2**30 if (torch.cuda.is_available() and moteur == "easyocr") else 0
        synthese.append(dict(
            composant="OCR", option=VERSIONS[moteur],
            qualite=(f"CER {cer_n / cer_d:.1%} ; WER {wer_n / wer_d:.1%} ; termes critiques "
                     f"{sum(rappels) / len(rappels):.1%} (7 pages, 3 documents scannés)"),
            temps=f"{t_total / len(pages):.1f} s/page ({t_total:.0f} s pour les 7 pages)",
            memoire=f"RAM max +{ram_mo:.0f} Mo" + (f" ; VRAM {vram:.2f} Go" if vram else ""),
            licence=LICENCES[moteur], cer=cer_n / cer_d, termes=sum(rappels) / len(rappels)))

    # Critère principal : rappel des termes critiques (valeurs, codes), puis CER.
    meilleur = max(synthese, key=lambda s: (round(s["termes"], 2), -s["cer"]))
    for s in synthese:
        s["decision"] = "Retenu" if s is meilleur else "Écarté"
    with open(RACINE / "eval" / "benchmark_ocr_detail.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(detail[0]))
        w.writeheader()
        w.writerows(detail)
    ecrire_benchmark("OCR", synthese)
    print("Retenu :", meilleur["option"])


if __name__ == "__main__":
    main()
