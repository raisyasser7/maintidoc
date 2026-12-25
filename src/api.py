"""API FastAPI du livrable 2.

POST /search                                   recherche (question, photo facultative)
GET  /elements/{document_id}/{element_id}/image  image d'une figure, photo ou page scannée
GET  /documents/{document_id}/pages/{page}       image d'une page
Authentification SIMULÉE : l'utilisateur fictif est transmis dans l'en-tête X-Utilisateur.
Chaque ouverture d'image ou de page vérifie les groupes de l'élément (C3) : 403 sinon.

Lancement : uvicorn src.api:app --port 8000
"""
from __future__ import annotations

import io
from dataclasses import asdict

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import Response
from PIL import Image

from src.acces import AccesRefuse, Droits

TAILLE_MAX_PHOTO = 8 * 1024 * 1024


def creer_app(moteur, store, meta, droits: Droits) -> FastAPI:
    app = FastAPI(title="MaintiDoc - recherche multimodale (livrable 2)", version="0.2")

    def _utilisateur(x_utilisateur: str | None) -> str:
        if not x_utilisateur or x_utilisateur not in droits.utilisateurs:
            raise HTTPException(401, "utilisateur inconnu (en-tête X-Utilisateur)")
        return x_utilisateur

    def _servir(utilisateur: str, ligne: dict | None, cle: str | None):
        if ligne is None or not cle:
            raise HTTPException(404, "élément introuvable")
        try:
            droits.verifier(utilisateur, ligne["groupes_acces"])
        except AccesRefuse:
            raise HTTPException(403, "accès refusé : document hors de vos groupes")
        return Response(store.get(cle), media_type="image/png")

    @app.get("/sante")
    def sante():
        return {"statut": "ok"}

    @app.post("/search")
    async def search(question: str = Form(""), config: str = Form("texte_image"), top: int = Form(5),
                     photo: UploadFile | None = File(None), x_utilisateur: str | None = Header(None)):
        u = _utilisateur(x_utilisateur)
        if config not in ("texte", "texte_image", "texte_image_egal"):
            raise HTTPException(422, "config : texte, texte_image ou texte_image_egal")
        image = None
        if photo is not None and photo.filename:
            data = await photo.read()
            if len(data) > TAILLE_MAX_PHOTO:
                raise HTTPException(413, "photo trop volumineuse (8 Mo max)")
            try:
                image = Image.open(io.BytesIO(data)).convert("RGB")
            except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
                raise HTTPException(422, "photo illisible : envoyer une image PNG ou JPEG valide")
            image.thumbnail((1024, 1024))
        if not question.strip() and image is None:
            raise HTTPException(422, "question ou photo requise")
        rep = moteur.rechercher(u, question, image, config=config, top=min(max(top, 1), 10))
        res = []
        for r in rep["resultats"]:
            d = asdict(r)
            d["miniature"] = (f"/elements/{r.document_id}/{r.element_id}/image" if r.uri_image
                              else f"/documents/{r.document_id}/pages/{r.page}")
            d.pop("uri_image"), d.pop("uri_page")
            res.append(d)
        rep["resultats"] = res
        return rep

    @app.get("/elements/{document_id}/{element_id}/image")
    def image_element(document_id: str, element_id: str, x_utilisateur: str | None = Header(None)):
        u = _utilisateur(x_utilisateur)
        ligne = meta.element(f"{document_id}/{element_id}")
        return _servir(u, ligne, ligne and ligne.get("uri_image"))

    @app.get("/documents/{document_id}/pages/{page}")
    def page_document(document_id: str, page: int, x_utilisateur: str | None = Header(None)):
        u = _utilisateur(x_utilisateur)
        ligne = meta.page(document_id, page)
        return _servir(u, ligne, ligne and ligne.get("uri_page"))

    return app


def _app_services() -> FastAPI:
    from src.config import env
    from src.indexation.encodeurs import EncodeurTexte, encodeur_image
    from src.indexation.index_qdrant import client_qdrant
    from src.recherche.moteur import Moteur
    from src.stockage.metadonnees import ouvrir_meta
    from src.stockage.objets import ouvrir_store
    droits = Droits()
    moteur = Moteur(client_qdrant(), EncodeurTexte(), encodeur_image(env("ENCODEUR_IMAGE", "siglip")), droits)
    return creer_app(moteur, ouvrir_store(), ouvrir_meta(), droits)


def __getattr__(nom):           # `uvicorn src.api:app` : construit l'application à la demande
    if nom == "app":
        globals()["app"] = _app_services()
        return globals()["app"]
    raise AttributeError(nom)
