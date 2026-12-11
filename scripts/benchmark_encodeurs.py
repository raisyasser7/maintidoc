"""Benchmark des encodeurs texte-image (exigé) : M-CLIP multilingue contre SigLIP multilingue.

Mêmes images (toutes les figures, photos et pages scannées du corpus, lues dans le stockage
alimenté par l'ingestion), mêmes requêtes (eval/requetes_figures.csv : questions en français et
photos de requête), même machine. Recherche sur l'index image seul, sans filtre d'accès
(on mesure l'encodeur, pas les droits).
Qualité : nombre de requêtes dont une figure attendue (document_id + page) est dans le top 5.
Temps : encodage de toutes les images du corpus. Mémoire : pic de VRAM. Licence : fiche du modèle.
Usage : python scripts/benchmark_encodeurs.py   (après scripts/ingest.py)
"""
from __future__ import annotations

import csv
import gc
import io
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "scripts"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

from benchmark_commun import ecrire_benchmark  # noqa: E402
from evaluer_recherche import attendus  # noqa: E402
from src.indexation.encodeurs import MODELES, encodeur_image  # noqa: E402
from src.indexation.index_qdrant import TYPES_IMAGE  # noqa: E402
from src.stockage.metadonnees import ouvrir_meta  # noqa: E402
from src.stockage.objets import ouvrir_store  # noqa: E402

OPTIONS = {
    "mclip": ("M-CLIP : clip-ViT-B-32 + clip-ViT-B-32-multilingual-v1 (sentence-transformers)",
              "Apache 2.0 (encodeur texte) ; CLIP ViT-B/32 : licence non déclarée sur la fiche HF, "
              "dépôt d'origine OpenAI CLIP sous MIT (à vérifier)"),
    "siglip": ("SigLIP base multilingue (google/siglip-base-patch16-256-multilingual)", "Apache 2.0"),
}


def main():
    meta, store = ouvrir_meta(), ouvrir_store()
    elements = [e for e in meta.tous() if e["type_element"] in TYPES_IMAGE and e["uri_image"]]
    images = [Image.open(io.BytesIO(store.get(e["uri_image"]))).convert("RGB") for e in elements]
    with open(RACINE / "eval" / "requetes_figures.csv", encoding="utf-8", newline="") as f:
        requetes = list(csv.DictReader(f))
    print(f"{len(images)} images du corpus, {len(requetes)} requêtes")

    lignes, detail = [], []
    for nom, (libelle, licence) in OPTIONS.items():
        gc.collect()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        t0 = time.perf_counter()
        enc = encodeur_image(nom)
        t_charge = time.perf_counter() - t0
        t0 = time.perf_counter()
        vi = enc.encoder_images(images)
        t_img = time.perf_counter() - t0
        ok_txt = ok_photo = n_txt = n_photo = 0
        for r in requetes:
            if r["photo"]:
                q = enc.encoder_images([Image.open(RACINE / "eval" / r["photo"]).convert("RGB")])[0]
            else:
                q = enc.encoder_textes([r["requete"]])[0]
            top = np.argsort(-(vi @ q))[:5]
            trouves = [(elements[i]["document_id"], elements[i]["page"]) for i in top]
            ok = any(t in attendus(r["attendus"]) for t in trouves)
            if r["photo"]:
                n_photo, ok_photo = n_photo + 1, ok_photo + ok
            else:
                n_txt, ok_txt = n_txt + 1, ok_txt + ok
            detail.append(dict(encodeur=nom, requete=r["requete"] or r["photo"], ok=int(ok),
                               top5=" | ".join(f"{d} p.{p}" for d, p in trouves)))
        vram = torch.cuda.max_memory_allocated() / 2**30 if torch.cuda.is_available() else 0
        lignes.append(dict(
            composant="Encodeur texte-image", option=libelle,
            qualite=(f"{ok_txt + ok_photo} requêtes sur {n_txt + n_photo} avec une figure attendue dans le top 5 "
                     f"(questions en français : {ok_txt}/{n_txt} ; photos : {ok_photo}/{n_photo})"),
            temps=f"{t_img:.1f} s pour les {len(images)} images du corpus (chargement {t_charge:.0f} s)",
            memoire=f"VRAM max {vram:.2f} Go", licence=licence, score=ok_txt + ok_photo, t=t_img,
            revision=MODELES["siglip"][1][:10] if nom == "siglip" else MODELES["mclip-image"][1][:10]))
        print(lignes[-1]["option"], "|", lignes[-1]["qualite"], "|", lignes[-1]["temps"], "|", lignes[-1]["memoire"])
        del enc

    meilleur = max(lignes, key=lambda l: (l["score"], -l["t"]))
    for l in lignes:
        l["decision"] = "Retenu" if l is meilleur else "Écarté"
    ecrire_benchmark("Encodeur texte-image", lignes)
    with open(RACINE / "eval" / "benchmark_encodeurs_detail.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(detail[0]))
        w.writeheader()
        w.writerows(detail)
    print("Retenu :", meilleur["option"])


if __name__ == "__main__":
    main()
