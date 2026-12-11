"""Modèle de données : métadonnées d'un document (inventaire) et d'un élément indexé.

Schéma repris de la partie 4.4 du rapport du livrable 1.
"""
from __future__ import annotations

import csv
from dataclasses import asdict, dataclass, field
from pathlib import Path


def _liste(valeur: str) -> list[str]:
    return [v.strip() for v in valeur.split(";") if v.strip()]


@dataclass
class DocMeta:
    document_id: str
    fichier: str
    titre: str
    famille: str
    equipement_id: list[str]
    type_document: str
    version: str
    nb_pages: int
    format: str
    groupes_acces: list[str]
    usage_test: list[str]


def lire_inventaire(chemin: Path) -> list[DocMeta]:
    with open(chemin, encoding="utf-8", newline="") as f:
        return [DocMeta(
            document_id=r["document_id"], fichier=r["fichier"], titre=r["titre"],
            famille=r["famille_equipement"], equipement_id=_liste(r["equipement_id"]),
            type_document=r["type_document"], version=r["version"], nb_pages=int(r["nb_pages"]),
            format=r["format"], groupes_acces=_liste(r["groupe_acces"]),
            usage_test=_liste(r["usage_test"]),
        ) for r in csv.DictReader(f)]


@dataclass
class Element:
    """Unité recherchable : passage, tableau, figure, page (scan) ou photo."""
    element_id: str            # <type>_<page>_<n>, ex. figure_12_1, passage_13_2
    document_id: str
    version: str
    page: int
    type_element: str          # passage | tableau | figure | page | photo
    texte: str                 # texte indexé (passage, tableau en markdown, légende de figure...)
    famille_equipement: str
    equipement_id: list[str]
    type_document: str
    titre_document: str
    groupes_acces: list[str]
    usage_test: list[str]
    source_extraction: str     # pymupdf | ocr | inventaire
    uri_image: str | None = None   # clé de l'objet (figure, page ou photo) dans le stockage
    uri_page: str | None = None    # clé de l'image de la page d'origine
    bbox: list[float] | None = None
    index_version: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def uid(self) -> str:
        return f"{self.document_id}/{self.element_id}"

    def payload(self) -> dict:
        d = asdict(self)
        d["uid"] = self.uid
        return d
