"""Stockage des fichiers (images des figures, pages, photos).

- MinioStore : stockage cible du cahier des charges (MinIO, lancé par docker-compose).
- DossierStore : même interface sur un dossier local, utilisé par les tests automatiques
  et quand MinIO n'est pas lancé (STOCKAGE=local).
"""
from __future__ import annotations

import io
from pathlib import Path

from src.config import DONNEES, env


class DossierStore:
    def __init__(self, racine: Path = DONNEES / "objets"):
        self.racine = Path(racine)

    def put(self, cle: str, data: bytes, type_mime: str = "image/png") -> None:
        f = self.racine / cle
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)

    def get(self, cle: str) -> bytes:
        return (self.racine / cle).read_bytes()

    def nom(self) -> str:
        return f"dossier local {self.racine}"


class MinioStore:
    def __init__(self):
        from minio import Minio
        self.bucket = env("MINIO_BUCKET", "maintidoc-elements")
        self.client = Minio(env("MINIO_ENDPOINT", "localhost:9000"), access_key=env("MINIO_ROOT_USER"),
                            secret_key=env("MINIO_ROOT_PASSWORD"), secure=False)
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)   # bucket privé : servi uniquement via l'API (C3)

    def put(self, cle: str, data: bytes, type_mime: str = "image/png") -> None:
        self.client.put_object(self.bucket, cle, io.BytesIO(data), len(data), content_type=type_mime)

    def get(self, cle: str) -> bytes:
        r = self.client.get_object(self.bucket, cle)
        try:
            return r.read()
        finally:
            r.close()
            r.release_conn()

    def nom(self) -> str:
        return f"MinIO bucket {self.bucket}"


def ouvrir_store():
    return DossierStore() if env("STOCKAGE", "services") == "local" else MinioStore()
