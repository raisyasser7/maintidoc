"""Chaîne complète : inventaire -> extraction/OCR -> stockage (objets + métadonnées) -> index Qdrant."""
from __future__ import annotations

import io
import json
import time
from collections import Counter
from pathlib import Path

from PIL import Image

from src.config import DONNEES, INDEX_VERSION
from src.indexation import index_qdrant as iq
from src.ingestion.extraction import extraire
from src.ingestion.modele import Element, lire_inventaire


def extraire_corpus(corpus: Path, moteur_ocr: str = "tesseract", seulement: list[str] | None = None,
                    journal=print) -> tuple[list[Element], dict[str, bytes]]:
    docs = lire_inventaire(corpus / "inventaire.csv")
    if seulement:
        docs = [d for d in docs if d.document_id in seulement]
    elements, objets = [], {}
    for d in docs:
        chemin = corpus / d.fichier
        if not chemin.exists():
            raise FileNotFoundError(f"{d.document_id} : fichier absent {chemin}")
        t0 = time.perf_counter()
        els, objs = extraire(d, chemin, moteur_ocr)
        vus = Counter()
        for e in els:                       # identifiants uniques dans un document
            vus[e.element_id] += 1
            if vus[e.element_id] > 1:
                e.element_id = f"{e.element_id}_{vus[e.element_id]}"
            e.index_version = INDEX_VERSION
        elements += els
        objets.update(objs)
        types = Counter(e.type_element for e in els)
        journal(f"  {d.document_id:38s} {d.format:10s} {dict(types)}  ({time.perf_counter() - t0:.1f} s)")
    return elements, objets


def indexer_corpus(elements: list[Element], objets: dict[str, bytes], store, meta, client,
                   enc_texte, enc_image, journal=print) -> dict:
    mesures = {}
    t0 = time.perf_counter()
    for cle, data in objets.items():
        store.put(cle, data)
    payloads = [e.payload() for e in elements]
    meta.remplacer_tout(payloads)
    mesures["stockage_s"] = round(time.perf_counter() - t0, 1)

    t0 = time.perf_counter()
    txt = [p for p in payloads if p["type_element"] in iq.TYPES_TEXTE]
    vt = enc_texte.encoder([p["texte"] for p in txt])
    iq.creer_collection(client, iq.COLL_TEXTE, enc_texte.dim)
    iq.indexer(client, iq.COLL_TEXTE, txt, vt, "texte")
    mesures["index_texte_s"] = round(time.perf_counter() - t0, 1)

    t0 = time.perf_counter()
    img = [p for p in payloads if p["type_element"] in iq.TYPES_IMAGE and p.get("uri_image")]
    vi = enc_image.encoder_images([Image.open(io.BytesIO(objets[p["uri_image"]])) for p in img])
    iq.creer_collection(client, iq.COLL_IMAGE, enc_image.dim)
    iq.indexer(client, iq.COLL_IMAGE, img, vi, "image")
    mesures["index_image_s"] = round(time.perf_counter() - t0, 1)

    mesures.update(elements=len(payloads), points_texte=len(txt), points_image=len(img),
                   objets=len(objets), encodeur_texte=enc_texte.nom, encodeur_image=enc_image.nom,
                   index_version=INDEX_VERSION, store=store.nom())
    journal(json.dumps(mesures, ensure_ascii=False))
    return mesures


def sauver_resume(elements: list[Element], mesures: dict, fichier: Path = DONNEES / "ingestion_resume.json"):
    fichier.parent.mkdir(parents=True, exist_ok=True)
    resume = dict(mesures, par_type=dict(Counter(e.type_element for e in elements)),
                  par_source=dict(Counter(e.source_extraction for e in elements)))
    fichier.write_text(json.dumps(resume, ensure_ascii=False, indent=2), encoding="utf-8")
    return resume
