"""Recherche multimodale avec contrôle d'accès.

1. Droits : le filtre de groupe de l'utilisateur est construit AVANT toute requête (C2).
2. Recherche texte (BGE-M3 -> collection texte) et recherche visuelle (encodeur CLIP du texte
   de la question -> collection image), toutes deux filtrées dans Qdrant.
3. Si une photo est jointe : recherche des images similaires à la photo (même filtre).
4. Fusion des listes par Reciprocal Rank Fusion pondérée : score(d) = somme w_liste / (k + rang), k = 60
   (forme pondérée documentée par Qdrant). Poids retenus : texte 1, question -> image 0, photo -> image 0,5.
5. Les 5 premiers éléments sont renvoyés avec document, page, type, extrait et score.

Configurations évaluées : "texte" (liste 1 seule), "texte_image" (fusion pondérée, défaut) et
"texte_image_egal" (fusion à poids égaux, réglage de départ, conservé pour la comparaison).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from PIL import Image

from src.acces import AccesRefuse, Droits
from src.indexation import index_qdrant as iq

K_RRF = 60
CANDIDATS = 20
# Poids retenus après mesure (rapport L2, § 6) : la liste question -> image (encodeur texte de SigLIP sur des
# questions techniques en français) dégrade le classement ; seule la liste photo -> image est conservée.
POIDS = {"texte_image": {"texte": 1.0, "image_question": 0.0, "image_photo": 0.5},
         "texte_image_egal": {"texte": 1.0, "image_question": 1.0, "image_photo": 1.0},
         "texte": {"texte": 1.0}}
CONFIGS = tuple(POIDS)


@dataclass
class Resultat:
    rang: int
    uid: str
    document_id: str
    titre_document: str
    version: str
    page: int
    element_id: str
    type_element: str
    extrait: str
    score_rrf: float
    sources: dict = field(default_factory=dict)   # rang dans chaque liste : {"texte": 1, "image_question": 4}
    uri_image: str | None = None
    uri_page: str | None = None
    famille_equipement: str = ""
    groupes_acces: list = field(default_factory=list)


def rrf(listes: dict[str, list], k: int = K_RRF, poids: dict | None = None) -> list[tuple[str, float, dict, dict]]:
    scores, rangs, payloads = {}, {}, {}
    for nom, points in listes.items():
        w = 1.0 if poids is None else poids.get(nom, 0.0)
        for r, pt in enumerate(points, 1):
            uid = pt.payload["uid"]
            scores[uid] = scores.get(uid, 0.0) + w / (k + r)
            rangs.setdefault(uid, {})[nom] = r
            payloads.setdefault(uid, pt.payload)
    ordre = sorted(scores, key=lambda u: -scores[u])
    return [(u, scores[u], rangs[u], payloads[u]) for u in ordre]


def _extrait(p: dict, n: int = 260) -> str:
    t = (p.get("extra") or {}).get("extrait") or p.get("texte") or ""
    t = " ".join(t.split())
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"


class Moteur:
    def __init__(self, client, enc_texte, enc_image, droits: Droits | None = None):
        self.client, self.enc_texte, self.enc_image = client, enc_texte, enc_image
        self.droits = droits or Droits()

    def listes(self, utilisateur: str, question: str, photo: Image.Image | None, config: str,
               k: int = CANDIDATS) -> dict[str, list]:
        filtre = self.droits.filtre_qdrant(utilisateur)        # lève AccesRefuse si inconnu
        out = {}
        if question.strip():
            out["texte"] = iq.rechercher(self.client, iq.COLL_TEXTE, self.enc_texte.encoder([question])[0], filtre, k)
        if config != "texte":
            if question.strip():
                out["image_question"] = iq.rechercher(self.client, iq.COLL_IMAGE,
                                                      self.enc_image.encoder_textes([question])[0], filtre, k)
            if photo is not None:
                out["image_photo"] = iq.rechercher(self.client, iq.COLL_IMAGE,
                                                   self.enc_image.encoder_images([photo])[0], filtre, k)
        return out

    def rechercher(self, utilisateur: str, question: str, photo: Image.Image | None = None,
                   config: str = "texte_image", top: int = 5) -> dict:
        t0 = time.perf_counter()
        listes = self.listes(utilisateur, question, photo, config)
        fusion = rrf(listes, poids=POIDS[config])
        resultats = []
        for r, (uid, score, rangs, p) in enumerate(fusion[:top], 1):
            # Défense en profondeur : le filtre Qdrant a déjà exclu les éléments interdits.
            if not self.droits.autorise(utilisateur, p["groupes_acces"]):
                raise AccesRefuse(f"élément interdit renvoyé par l'index : {uid}")
            resultats.append(Resultat(rang=r, uid=uid, document_id=p["document_id"], titre_document=p["titre_document"],
                                      version=p["version"], page=p["page"], element_id=p["element_id"],
                                      type_element=p["type_element"], extrait=_extrait(p), score_rrf=round(score, 5),
                                      sources=rangs, uri_image=p.get("uri_image"), uri_page=p.get("uri_page"),
                                      famille_equipement=p["famille_equipement"], groupes_acces=p["groupes_acces"]))
        return {"utilisateur": utilisateur, "groupes": sorted(self.droits.groupes(utilisateur)),
                "config": config, "question": question, "photo": photo is not None,
                "duree_ms": round((time.perf_counter() - t0) * 1000), "resultats": resultats,
                "classement_complet": [u for u, *_ in fusion[:10]]}
