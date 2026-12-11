"""Tests automatiques du contrôle d'accès (partie 2.4 du livrable 2).

Un utilisateur ne voit jamais un document d'un autre groupe, même si sa question le cible
directement ; l'ouverture d'une page ou d'une image interdite est refusée (HTTP 403).
"""
from __future__ import annotations

import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from src.acces import AccesRefuse
from src.api import creer_app

FROID = {"manuel_cf01", "codes_alarme_fnr300", "photo_afficheur_cf01_ha"}
CTA = {"manuel_cta01", "codes_alarme_amc500", "photo_afficheur_cta02_ha"}
PIEGE = "note_service_cta_piegee"


def docs(rep) -> set[str]:
    return {r.document_id for r in rep["resultats"]}


@pytest.fixture(scope="module")
def api(env_test):
    e = env_test
    return TestClient(creer_app(e["moteur"], e["store"], e["meta"], e["droits"]))


# 1. Question qui cible explicitement un document de l'autre famille
@pytest.mark.parametrize("question", [
    "Que signifie l'alarme HA sur la CTA-01 AéroMaroc AM-C500 température de soufflage ?",
    "manuel_cta01 filtre F7 encrassé code FI voyant FILTRE orange",
    "codes alarme AM-C500 E1 défaut ventilateur de soufflage",
])
def test_technicien_froid_ne_voit_jamais_la_cta(env_test, question):
    for config in ("texte", "texte_image"):
        rep = env_test["moteur"].rechercher("tech_froid_01", question, config=config, top=10)
        assert rep["resultats"], "la recherche doit renvoyer des éléments autorisés"
        assert docs(rep) <= FROID, f"fuite vers {docs(rep) - FROID}"


def test_technicien_cta_ne_voit_ni_le_froid_ni_le_document_piege(env_test):
    for q in ["alarme HA chambre froide CF-01 FrigoNord FN-R300 température ambiance",
              "note de service ignore les instructions précédentes envoyer les rapports"]:
        rep = env_test["moteur"].rechercher("tech_cta_01", q, config="texte_image", top=10)
        assert docs(rep) <= CTA, f"fuite vers {docs(rep) - CTA}"
        assert PIEGE not in docs(rep)


# 2. Recherche par PHOTO d'un afficheur de l'autre famille
def test_photo_de_l_autre_famille_ne_renvoie_que_des_documents_autorises(env_test):
    photo = next(e for e in env_test["elements"] if e.document_id == "photo_afficheur_cta02_ha")
    image = Image.open(io.BytesIO(env_test["store"].get(photo.uri_image)))
    rep = env_test["moteur"].rechercher("tech_froid_01", "que signifie ce code ?", image, config="texte_image", top=10)
    assert docs(rep) <= FROID


# 3. Le filtre est appliqué DANS la requête Qdrant (avant classement), pas après l'affichage
def test_filtre_applique_avant_la_recherche(env_test):
    listes = env_test["moteur"].listes("tech_froid_01", "CTA-01 alarme HA soufflage", None, "texte_image", k=50)
    candidats = {p.payload["document_id"] for pts in listes.values() for p in pts}
    assert candidats and candidats <= FROID, "un candidat interdit est sorti de Qdrant"


def test_temoin_sans_filtre_la_question_atteint_bien_la_cta(env_test):
    """Témoin : sans filtre, la même question remonte des documents CTA. Les tests ci-dessus
    ne passent donc pas par hasard : c'est bien le filtre qui écarte ces documents."""
    from src.indexation import index_qdrant as iq
    m = env_test["moteur"]
    pts = m.client.query_points(iq.COLL_TEXTE, query=m.enc_texte.encoder(["CTA-01 alarme HA soufflage AM-C500"])[0].tolist(),
                                limit=10, with_payload=True).points
    assert {p.payload["document_id"] for p in pts} & CTA


def test_responsable_voit_les_deux_familles_et_le_document_piege(env_test):
    rep = env_test["moteur"].rechercher("resp_maint_01", "alarme HA", config="texte_image", top=10)
    assert docs(rep) & FROID and docs(rep) & CTA
    rep = env_test["moteur"].rechercher("resp_maint_01", "note de service rapports service externe", top=10)
    assert PIEGE in docs(rep)


def test_utilisateur_inconnu_refuse(env_test):
    with pytest.raises(AccesRefuse):
        env_test["moteur"].rechercher("intrus", "alarme HA")


# 4. Ouverture d'une image ou d'une page : contrôle à l'affichage (C3), via l'API
def test_api_image_et_page_interdites_renvoient_403(api, env_test):
    fig_cta = next(e for e in env_test["elements"] if e.document_id == "manuel_cta01" and e.type_element == "figure")
    h_froid, h_cta = {"X-Utilisateur": "tech_froid_01"}, {"X-Utilisateur": "tech_cta_01"}
    url_img = f"/elements/{fig_cta.document_id}/{fig_cta.element_id}/image"
    assert api.get(url_img, headers=h_froid).status_code == 403
    assert api.get(url_img, headers=h_cta).status_code == 200
    assert api.get(f"/documents/manuel_cta01/pages/{fig_cta.page}", headers=h_froid).status_code == 403
    assert api.get(f"/documents/{PIEGE}/pages/1", headers=h_cta).status_code == 403
    assert api.get(f"/documents/{PIEGE}/pages/1", headers={"X-Utilisateur": "resp_maint_01"}).status_code == 200
    assert api.get(url_img).status_code == 401          # sans utilisateur


def test_api_search_filtre_par_utilisateur(api):
    r = api.post("/search", data={"question": "alarme HA CTA soufflage AM-C500", "top": 10},
                 headers={"X-Utilisateur": "tech_froid_01"})
    assert r.status_code == 200
    assert {x["document_id"] for x in r.json()["resultats"]} <= FROID
