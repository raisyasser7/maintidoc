"""Vérité terrain du benchmark OCR : texte exact des 3 documents scannés.

Les scans du corpus ont été produits en rastérisant une version texte (scripts/corpus_gen). Ce script
régénère cette version texte et en extrait le texte page par page avec PyMuPDF, dans
eval/verite_ocr/<document_id>_p<n>.txt (fichiers versionnés). En-tête et pied de page exclus.
Usage : python scripts/preparer_verite_ocr.py   (nécessite Chrome, comme la génération du corpus)
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts" / "corpus_gen"))

import contenu_f1  # noqa: E402
import contenu_f2  # noqa: E402
import pymupdf  # noqa: E402
from render import html_to_pdf  # noqa: E402

SORTIE = RACINE / "eval" / "verite_ocr"


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="verite_ocr_"))
    for doc in [*contenu_f1.documents(), *contenu_f2.documents()]:
        if not doc.scan:
            continue
        html = tmp / f"{doc.id}.html"
        html.write_text(doc.html(), encoding="utf-8")
        pdf = tmp / f"{doc.id}.pdf"
        html_to_pdf(html, pdf)
        for page in pymupdf.open(pdf):
            lignes = [b[4].strip() for b in page.get_text("blocks") if 60 <= b[1] <= 800 and b[4].strip()]
            (SORTIE / f"{doc.id}_p{page.number + 1}.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8")
            print(doc.id, page.number + 1, sum(len(l.split()) for l in lignes), "mots")


if __name__ == "__main__":
    main()
