"""OCR local des pages scannées. Deux moteurs comparés dans le benchmark : Tesseract et EasyOCR.

Le moteur retenu pour l'ingestion est choisi par `scripts/benchmark_ocr.py` (voir docs/outils_L2.md).
"""
from __future__ import annotations

import os
from functools import lru_cache

from PIL import Image

from src.config import RACINE, env


def _tesseract():
    import pytesseract
    cmd = env("TESSERACT_CMD")
    if cmd and os.path.exists(cmd):
        pytesseract.pytesseract.tesseract_cmd = cmd
    prefix = env("TESSDATA_PREFIX", ".cache/tessdata")
    if not os.path.isabs(prefix):
        prefix = str(RACINE / prefix)
    os.environ["TESSDATA_PREFIX"] = prefix
    return pytesseract


def ocr_tesseract(image: Image.Image) -> str:
    # psm 3 : segmentation automatique de la page ; modèle « fast » français (tessdata_fast)
    return _tesseract().image_to_string(image, lang="fra", config="--psm 3")


@lru_cache(maxsize=1)
def _lecteur_easyocr():
    import easyocr
    import torch
    return easyocr.Reader(["fr"], gpu=torch.cuda.is_available(), verbose=False,
                          model_storage_directory=str(RACINE / ".cache" / "easyocr"))


def ocr_easyocr(image: Image.Image) -> str:
    import numpy as np
    lignes = _lecteur_easyocr().readtext(np.array(image.convert("RGB")), detail=0, paragraph=True)
    return "\n".join(lignes)


MOTEURS = {"tesseract": ocr_tesseract, "easyocr": ocr_easyocr}


def ocr(image: Image.Image, moteur: str = "tesseract") -> str:
    return MOTEURS[moteur](image)
