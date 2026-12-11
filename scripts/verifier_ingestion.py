"""Contrôle de cohérence ingestion / inventaire.

Chaque figure et tableau déclaré dans la colonne elements_visuels de corpus/inventaire.csv
(« fig 12.1 p.12 », « tableau 5.1 p.5 ») doit exister dans les éléments indexés, à la même page,
avec l'identifiant figure_12_1 / tableau_5_1 ; les métadonnées (version, groupes) doivent être
identiques à l'inventaire. Écrit aussi eval/exemple_element.json (exemple d'élément pour le rapport).
Usage : python scripts/verifier_ingestion.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from src.config import CORPUS  # noqa: E402
from src.ingestion.modele import lire_inventaire  # noqa: E402
from src.stockage.metadonnees import ouvrir_meta  # noqa: E402


def main():
    elements = ouvrir_meta().tous()
    par_doc = {}
    for e in elements:
        par_doc.setdefault(e["document_id"], []).append(e)
    erreurs, verifies = [], 0
    for d in lire_inventaire(CORPUS / "inventaire.csv"):
        els = par_doc.get(d.document_id, [])
        if not els:
            erreurs.append(f"{d.document_id} : aucun élément indexé")
            continue
        for e in els:
            if e["version"] != d.version or sorted(e["groupes_acces"]) != sorted(d.groupes_acces):
                erreurs.append(f"{e['uid']} : version ou groupes différents de l'inventaire")
        r = next(x for x in __import__("csv").DictReader(open(CORPUS / "inventaire.csv", encoding="utf-8"))
                 if x["document_id"] == d.document_id)
        for typ, num, page in re.findall(r"(fig|tableau) (\d+\.\d+) p\.(\d+)", r["elements_visuels"]):
            eid = f"{'figure' if typ == 'fig' else 'tableau'}_{num.replace('.', '_')}"
            verifies += 1
            if not any(e["element_id"] == eid and e["page"] == int(page) for e in els):
                erreurs.append(f"{d.document_id} : {eid} p.{page} attendu (inventaire), absent des éléments")
    print(f"{len(elements)} éléments ; {verifies} figures/tableaux de l'inventaire vérifiés ; {len(erreurs)} écart(s)")
    for x in erreurs:
        print("  -", x)
    ex = next(e for e in elements if e["uid"] == "manuel_cf01/figure_6_1")
    ex = {k: v for k, v in ex.items() if k != "texte"} | {"texte": ex["texte"][:160] + " …"}
    (RACINE / "eval" / "exemple_element.json").write_text(json.dumps(ex, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
