"""Photos de requête du jeu d'évaluation (eval/photos/), DISTINCTES des images du corpus.

Une photo de requête identique à une image indexée serait retrouvée trivialement. Ces photos
montrent les mêmes régulateurs (FN-R300, AM-C500) avec d'autres codes, un autre équipement,
un autre angle, un autre fond et un autre flou que les maquettes du corpus.
Usage : python scripts/generer_photos_test.py   (nécessite Chrome, comme la génération du corpus)
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts" / "corpus_gen"))

import svg as S  # noqa: E402
from render import degrader_photo, html_to_png  # noqa: E402

PHOTOS = {
    "q_fnr300_e1_cf02": dict(panel=lambda: S.panel_fnr300("E1", {"COMP": True, "ALARM": True}, eq="CF-02"),
                             angle=4, flou=1.0, mur="#b9c4c9"),
    "q_fnr300_ha_cf02": dict(panel=lambda: S.panel_fnr300("HA", {"COMP": True, "FAN": True, "ALARM": True},
                                                          blink=("ALARM",), eq="CF-02"), angle=-5, flou=1.2, mur="#d8d2c4"),
    "q_fnr300_def_cf01": dict(panel=lambda: S.panel_fnr300("dEF", {"DEF": True}, eq="CF-01"),
                              angle=6, flou=0.9, mur="#c9cfd6"),
    "q_amc500_e1_cta01": dict(panel=lambda: S.panel_amc500("AL: E1", "TS 24.6 C", {"ALARM": True}, eq="CTA-01"),
                              angle=-4, flou=1.0, mur="#c7cdbf"),
    "q_amc500_antigivre_cta02": dict(panel=lambda: S.panel_amc500("AL: dEF", "TE -3.5 C", {"RUN": True, "ANTIGIVRE": True},
                                                                  eq="CTA-02"), angle=3, flou=0.9, mur="#d3d7dc"),
    "q_amc500_ha_cta01": dict(panel=lambda: S.panel_amc500("AL: HA", "TS 30.4 C", {"RUN": True, "ALARM": True},
                                                           blink=("ALARM",), eq="CTA-01"), angle=5, flou=1.1, mur="#cfc8c0"),
}


def main():
    out_dir = RACINE / "eval" / "photos"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="photos_test_"))
    for pid, spec in PHOTOS.items():
        scene = tmp / f"{pid}.html"
        scene.write_text(S.photo_scene(spec["panel"](), wall=spec["mur"], angle=spec["angle"]), encoding="utf-8")
        brut = tmp / f"{pid}.png"
        html_to_png(scene, brut)
        degrader_photo(brut, out_dir / f"{pid}.jpg", flou=spec["flou"], seed=sum(map(ord, pid)) + 7)
        print("ok", pid)


if __name__ == "__main__":
    main()
