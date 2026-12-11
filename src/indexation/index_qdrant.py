"""Index vectoriels dans Qdrant : une collection texte (BGE-M3) et une collection image (CLIP).

Chaque point porte en charge utile toutes les métadonnées de l'élément, dont `groupes_acces`,
indexé comme mot-clé pour que le filtre d'accès s'applique pendant la recherche (C2).
"""
from __future__ import annotations

import uuid

from qdrant_client import QdrantClient, models

from src.config import env

COLL_TEXTE, COLL_IMAGE = "maintidoc_texte", "maintidoc_image"
TYPES_IMAGE = {"figure", "photo", "page"}
TYPES_TEXTE = {"passage", "tableau", "figure", "photo"}   # légende de figure et titre de photo inclus


def client_qdrant(memoire: bool = False) -> QdrantClient:
    return QdrantClient(":memory:") if memoire else QdrantClient(url=env("QDRANT_URL", "http://localhost:6333"))


def point_id(uid: str, espace: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"maintidoc:{espace}:{uid}"))


def creer_collection(client: QdrantClient, nom: str, dim: int) -> None:
    if client.collection_exists(nom):
        client.delete_collection(nom)
    client.create_collection(nom, vectors_config=models.VectorParams(size=dim, distance=models.Distance.COSINE))
    for champ in ("groupes_acces", "document_id", "type_element", "famille_equipement"):
        client.create_payload_index(nom, champ, models.PayloadSchemaType.KEYWORD)


def indexer(client: QdrantClient, nom: str, payloads: list[dict], vecteurs, espace: str) -> None:
    pts = [models.PointStruct(id=point_id(p["uid"], espace), vector=v.tolist(), payload=p)
           for p, v in zip(payloads, vecteurs)]
    for i in range(0, len(pts), 128):
        client.upsert(nom, pts[i:i + 128], wait=True)


def rechercher(client: QdrantClient, nom: str, vecteur, filtre: models.Filter, k: int):
    return client.query_points(nom, query=vecteur.tolist(), query_filter=filtre, limit=k, with_payload=True).points
