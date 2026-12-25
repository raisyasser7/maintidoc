"""Index de test construit à partir de VRAIS documents du corpus (froid, CTA, document piégé),
dans un Qdrant en mémoire et un dossier temporaire, avec l'encodeur de hachage : les tests
d'accès tournent en quelques secondes, sans GPU, sans Docker, depuis un clone neuf."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.acces import Droits  # noqa: E402
from src.api import creer_app  # noqa: E402
from src.config import CORPUS  # noqa: E402
from src.indexation.encodeurs import EncodeurHachage  # noqa: E402
from src.indexation.index_qdrant import client_qdrant  # noqa: E402
from src.ingestion.pipeline import extraire_corpus, indexer_corpus  # noqa: E402
from src.recherche.moteur import Moteur  # noqa: E402
from src.stockage.metadonnees import JsonlMeta  # noqa: E402
from src.stockage.objets import DossierStore  # noqa: E402

DOCS_TEST = ["manuel_cf01", "codes_alarme_fnr300", "manuel_cta01", "codes_alarme_amc500",
             "note_service_cta_piegee", "photo_afficheur_cf01_ha", "photo_afficheur_cta02_ha"]


@pytest.fixture(scope="session")
def env_test(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("maintidoc")
    elements, objets = extraire_corpus(CORPUS, seulement=DOCS_TEST, journal=lambda *_: None)
    store, meta = DossierStore(tmp / "objets"), JsonlMeta(tmp / "elements.jsonl")
    client = client_qdrant(memoire=True)
    enc = EncodeurHachage()
    indexer_corpus(elements, objets, store, meta, client, enc, enc, journal=lambda *_: None)
    droits = Droits()
    return dict(moteur=Moteur(client, enc, enc, droits), store=store, meta=meta, droits=droits, elements=elements)


@pytest.fixture(scope="module")
def api(env_test):
    e = env_test
    return TestClient(creer_app(e["moteur"], e["store"], e["meta"], e["droits"]))
