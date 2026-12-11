"""Configuration : chemins du dépôt et variables d'environnement (fichier .env, jamais versionné)."""
from __future__ import annotations

import os
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CORPUS = RACINE / "corpus"
DONNEES = RACINE / "data"                 # sorties locales de l'ingestion (ignorées par Git)
CONFIG_UTILISATEURS = RACINE / "config" / "utilisateurs.yaml"

# Version de l'index : à incrémenter si le découpage ou les modèles changent (traçabilité).
INDEX_VERSION = "idx-v0.2"


def charger_env(fichier: Path = RACINE / ".env") -> None:
    """Charge un fichier KEY=VALUE dans os.environ sans écraser les variables déjà définies."""
    if not fichier.exists():
        return
    for ligne in fichier.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        cle, valeur = ligne.split("=", 1)
        os.environ.setdefault(cle.strip(), valeur.strip())


charger_env()


def env(cle: str, defaut: str | None = None) -> str | None:
    return os.environ.get(cle, defaut)
