"""Contrôle d'accès par groupe (points de contrôle C2 et C3 du livrable 1).

- C2 : le filtre Qdrant construit ici est appliqué PENDANT la recherche vectorielle, donc avant
  tout classement : un élément interdit ne peut jamais entrer dans la liste des candidats.
- C3 : `verifier()` est appelé avant de servir une page, une figure ou une photo.
Un utilisateur inconnu n'a aucun droit (refus par défaut).
"""
from __future__ import annotations

from pathlib import Path

import yaml
from qdrant_client import models

from src.config import CONFIG_UTILISATEURS


class AccesRefuse(PermissionError):
    pass


class Droits:
    def __init__(self, fichier: Path = CONFIG_UTILISATEURS):
        data = yaml.safe_load(Path(fichier).read_text(encoding="utf-8"))
        self.groupes_connus = set(data["groupes"])
        self.utilisateurs = {u: set(v["groupes"]) for u, v in data["utilisateurs"].items()}
        for u, gs in self.utilisateurs.items():
            inconnus = gs - self.groupes_connus
            if inconnus:
                raise ValueError(f"{u} : groupes inconnus {inconnus}")

    def groupes(self, utilisateur: str) -> set[str]:
        if utilisateur not in self.utilisateurs:
            raise AccesRefuse(f"utilisateur inconnu : {utilisateur!r}")
        return self.utilisateurs[utilisateur]

    def autorise(self, utilisateur: str, groupes_element: list[str] | set[str]) -> bool:
        try:
            return bool(self.groupes(utilisateur) & set(groupes_element))
        except AccesRefuse:
            return False

    def verifier(self, utilisateur: str, groupes_element: list[str] | set[str]) -> None:
        if not self.autorise(utilisateur, groupes_element):
            raise AccesRefuse("accès refusé à cet élément")

    def filtre_qdrant(self, utilisateur: str) -> models.Filter:
        """Filtre sur la charge utile `groupes_acces` : au moins un groupe en commun."""
        return models.Filter(must=[models.FieldCondition(
            key="groupes_acces", match=models.MatchAny(any=sorted(self.groupes(utilisateur))))])
