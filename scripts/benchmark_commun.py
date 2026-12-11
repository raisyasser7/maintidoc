"""Écriture de eval/benchmark_outils.csv : une ligne par option, colonnes imposées par les consignes."""
from __future__ import annotations

import csv
from pathlib import Path

FICHIER = Path(__file__).resolve().parent.parent / "eval" / "benchmark_outils.csv"
COLONNES = ["composant", "option", "qualite", "temps", "memoire", "licence", "decision"]


def ecrire_benchmark(composant: str, lignes: list[dict]) -> None:
    """Remplace les lignes du composant donné, conserve celles des autres composants."""
    existantes = []
    if FICHIER.exists():
        with open(FICHIER, encoding="utf-8", newline="") as f:
            existantes = [r for r in csv.DictReader(f) if r["composant"] != composant]
    with open(FICHIER, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, extrasaction="ignore")
        w.writeheader()
        w.writerows(existantes + lignes)
