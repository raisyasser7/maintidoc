"""Ingestion complète du corpus : extraction, OCR, stockage MinIO + PostgreSQL, index Qdrant.

Usage :
    python scripts/ingest.py --corpus corpus/
    python scripts/ingest.py --corpus corpus/ --docs manuel_cf01 manuel_cta01   # sous-ensemble
Options : --ocr tesseract|easyocr  --encodeur-image mclip|siglip  --local (dossier + Qdrant en mémoire : test)
Prérequis : docker compose up -d ; fichier .env (voir .env.example).
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", default="corpus/", type=Path)
    ap.add_argument("--docs", nargs="*", help="document_id à ingérer (par défaut : tout l'inventaire)")
    ap.add_argument("--ocr", default="easyocr", choices=["tesseract", "easyocr"])
    ap.add_argument("--encodeur-image", default=None, choices=["mclip", "siglip"])
    ap.add_argument("--local", action="store_true", help="stockage local, sans Docker (vérification rapide)")
    a = ap.parse_args()
    if a.local:
        os.environ["STOCKAGE"] = "local"

    from src.config import env
    from src.indexation.encodeurs import EncodeurTexte, encodeur_image
    from src.indexation.index_qdrant import client_qdrant
    from src.ingestion.pipeline import extraire_corpus, indexer_corpus, sauver_resume
    from src.stockage.metadonnees import ouvrir_meta
    from src.stockage.objets import ouvrir_store

    t0 = time.perf_counter()
    print(f"[1/3] Extraction du corpus {a.corpus} (OCR : {a.ocr})")
    elements, objets = extraire_corpus(a.corpus, a.ocr, a.docs)
    t_extr = time.perf_counter() - t0

    nom_img = a.encodeur_image or env("ENCODEUR_IMAGE", "siglip")
    print(f"[2/3] Chargement des modèles : bge-m3 + {nom_img}")
    enc_t, enc_i = EncodeurTexte(), encodeur_image(nom_img)

    print("[3/3] Stockage et indexation")
    client = client_qdrant(memoire=a.local)
    mesures = indexer_corpus(elements, objets, ouvrir_store(), ouvrir_meta(), client, enc_t, enc_i)
    mesures.update(extraction_s=round(t_extr, 1), total_s=round(time.perf_counter() - t0, 1), ocr=a.ocr)
    resume = sauver_resume(elements, mesures)
    print(f"Terminé : {resume['elements']} éléments, {resume['points_texte']} points texte, "
          f"{resume['points_image']} points image en {resume['total_s']} s -> data/ingestion_resume.json")


if __name__ == "__main__":
    main()
