"""Encodeurs d'embeddings. Modèles et révisions figés (voir docs/outils_L2.md).

- Texte : BGE-M3 (BAAI, MIT), vecteur dense 1024, imposé par le cahier des charges.
- Texte-image : deux candidats comparés par scripts/benchmark_encodeurs.py
    * mclip  : CLIP ViT-B/32 (images) + encodeur texte multilingue distillé (Apache 2.0), 512 dim.
    * siglip : SigLIP base multilingue de Google (Apache 2.0), 768 dim.
- Hachage : encodeur déterministe sans modèle, réservé aux tests automatiques (rapides, sans GPU).
"""
from __future__ import annotations

import hashlib
import re
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from PIL import Image

from src.config import RACINE

CACHE = str(RACINE / ".cache" / "huggingface")

MODELES = {
    "bge-m3": ("BAAI/bge-m3", "5617a9f61b028005a4858fdac845db406aefb181"),
    "mclip-texte": ("sentence-transformers/clip-ViT-B-32-multilingual-v1", "58edf8cada9e398793dca955574a48cbb7f18be2"),
    "mclip-image": ("sentence-transformers/clip-ViT-B-32", "327ab6726d33c0e22f920c83f2ff9e4bd38ca37f"),
    "siglip": ("google/siglip-base-patch16-256-multilingual", "8952a4eafcde3cb7ab46b1dd629b33f8784ca9c6"),
}


def _device() -> str:
    import torch
    return "cuda" if torch.cuda.is_available() else "cpu"


def _norm(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=np.float32)
    return v / np.clip(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12, None)


class EncodeurTexte:
    """BGE-M3, vecteurs denses normalisés (similarité cosinus)."""
    nom, dim = "bge-m3", 1024

    def __init__(self):
        from sentence_transformers import SentenceTransformer
        repo, rev = MODELES["bge-m3"]
        dev = _device()
        self.model = SentenceTransformer(repo, revision=rev, device=dev, cache_folder=CACHE,
                                         model_kwargs={"torch_dtype": "float16"} if dev == "cuda" else {})
        self.model.max_seq_length = 1024

    def encoder(self, textes: list[str], batch: int = 16) -> np.ndarray:
        return _norm(self.model.encode(textes, batch_size=batch, normalize_embeddings=True, show_progress_bar=False))


class EncodeurMClip:
    nom, dim = "mclip", 512

    def __init__(self):
        from sentence_transformers import SentenceTransformer
        dev = _device()
        self.texte = SentenceTransformer(*MODELES["mclip-texte"][:1], revision=MODELES["mclip-texte"][1],
                                         device=dev, cache_folder=CACHE)
        self.image = SentenceTransformer(*MODELES["mclip-image"][:1], revision=MODELES["mclip-image"][1],
                                         device=dev, cache_folder=CACHE)

    def encoder_textes(self, textes: list[str]) -> np.ndarray:
        return _norm(self.texte.encode(textes, batch_size=32, show_progress_bar=False))

    def encoder_images(self, images: list[Image.Image]) -> np.ndarray:
        return _norm(self.image.encode([i.convert("RGB") for i in images], batch_size=16, show_progress_bar=False))


def _tenseur(sortie):
    """transformers 5 renvoie parfois un objet de sortie au lieu du tenseur : on prend pooler_output."""
    return sortie if hasattr(sortie, "float") else sortie.pooler_output


@contextmanager
def _sentencepiece_chemins_accentues():
    """Sous Windows, sentencepiece n'ouvre pas un fichier dont le chemin contient des accents.
    Le temps du chargement, Python lit le fichier et en transmet le contenu."""
    from sentencepiece import SentencePieceProcessor as SPP
    origine = SPP.LoadFromFile
    SPP.LoadFromFile = lambda self, fichier: self.LoadFromSerializedProto(Path(fichier).read_bytes())
    try:
        yield
    finally:
        SPP.LoadFromFile = origine


class EncodeurSiglip:
    nom, dim = "siglip", 768

    def __init__(self):
        import torch
        from transformers import AutoModel, AutoProcessor
        repo, rev = MODELES["siglip"]
        self.dev = _device()
        self.torch = torch
        self.model = AutoModel.from_pretrained(repo, revision=rev, cache_dir=CACHE).to(self.dev).eval()
        with _sentencepiece_chemins_accentues():
            self.proc = AutoProcessor.from_pretrained(repo, revision=rev, cache_dir=CACHE)

    def encoder_textes(self, textes: list[str]) -> np.ndarray:
        out = []
        for i in range(0, len(textes), 32):
            x = self.proc(text=[t.lower() for t in textes[i:i + 32]], padding="max_length",
                          max_length=64, truncation=True, return_tensors="pt").to(self.dev)
            with self.torch.no_grad():
                out.append(_tenseur(self.model.get_text_features(**x)).float().cpu().numpy())
        return _norm(np.concatenate(out))

    def encoder_images(self, images: list[Image.Image]) -> np.ndarray:
        out = []
        for i in range(0, len(images), 16):
            x = self.proc(images=[im.convert("RGB") for im in images[i:i + 16]], return_tensors="pt").to(self.dev)
            with self.torch.no_grad():
                out.append(_tenseur(self.model.get_image_features(**x)).float().cpu().numpy())
        return _norm(np.concatenate(out))


class EncodeurHachage:
    """Tests uniquement : sac de mots haché (texte) et vignette 8x8 (image). Aucun modèle."""
    nom, dim = "hachage", 256

    def _vec_texte(self, t: str) -> np.ndarray:
        v = np.zeros(self.dim, dtype=np.float32)
        for mot in re.findall(r"\w+", t.lower()):
            v[int(hashlib.md5(mot.encode()).hexdigest(), 16) % self.dim] += 1
        return v

    def encoder(self, textes):
        return _norm(np.stack([self._vec_texte(t) for t in textes]) + 1e-6)

    encoder_textes = encoder

    def encoder_images(self, images):
        vs = [np.resize(np.asarray(i.convert("L").resize((16, 16)), dtype=np.float32).ravel(), self.dim) for i in images]
        return _norm(np.stack(vs) + 1e-6)


def encodeur_image(nom: str):
    return {"mclip": EncodeurMClip, "siglip": EncodeurSiglip, "hachage": EncodeurHachage}[nom]()
