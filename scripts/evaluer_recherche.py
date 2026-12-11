"""Évaluation de la recherche sur eval/questions_test.csv : « texte » (texte seul), « texte_image » (fusion
pondérée, configuration retenue) et « texte_image_egal » (fusion à poids égaux, réglage de départ).

Pour chaque question et chaque configuration : rang du premier élément attendu (document_id + page)
dans les 10 premiers résultats, présence dans le top 5, et pour les questions d'accès, vérification
qu'aucun document interdit n'apparaît.
Métriques (bonus) : Recall@5 = part des questions avec un élément attendu dans le top 5 ;
MRR@10 = moyenne de 1/rang du premier bon résultat (0 s'il est absent du top 10).
Les questions de type « acces » sont comptées à part (taux de refus respecté).
Sorties : eval/resultats_evaluation.csv, eval/metriques.json, eval/balayage_poids_rrf.csv
Usage : python scripts/evaluer_recherche.py [--encodeur-image mclip|siglip]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

CONFIGS = ("texte", "texte_image", "texte_image_egal")


def attendus(s: str) -> set[tuple[str, int]]:
    return {(m[1], int(m[2])) for m in re.finditer(r"([a-z0-9_]+) p\.(\d+)", s)}


def evaluer(moteur, questions: list[dict], k: int = 10) -> list[dict]:
    from PIL import Image
    from src.recherche.moteur import POIDS, rrf
    lignes = []
    for q in questions:
        photo = Image.open(RACINE / "eval" / q["photo"]).convert("RGB") if q["photo"] else None
        att = attendus(q["elements_attendus"])
        for config in CONFIGS:
            fusion = rrf(moteur.listes(q["utilisateur"], q["question"], photo, config), poids=POIDS[config])[:k]
            classement = [(p["document_id"], p["page"], p["element_id"]) for _, _, _, p in fusion]
            rang = next((i for i, (d, pg, _) in enumerate(classement, 1) if (d, pg) in att), None)
            interdits = [d for _, _, _, p in fusion if not moteur.droits.autorise(q["utilisateur"], p["groupes_acces"])
                         for d in [p["document_id"]]]
            acces = q["type_question"] == "acces"
            lignes.append(dict(
                question_id=q["question_id"], type_question=q["type_question"], utilisateur=q["utilisateur"],
                config=config, elements_attendus=q["elements_attendus"],
                rang_premier_bon="" if acces else (rang or ""),
                dans_top5="" if acces else int(bool(rang and rang <= 5)),
                rr_at_10="" if acces else round(1 / rang, 4) if rang else 0,
                acces_respecte=int(not interdits) if acces else "",
                top5=" | ".join(f"{d} p.{pg} {e}" for d, pg, e in classement[:5])))
    return lignes


GRILLE = [(1, 1, 1), (1, 0.5, 0.5), (1, 0.25, 0.5), (1, 0.25, 0.25), (1, 0.1, 0.1), (1, 0, 0.5), (1, 0, 0.25), (1, 0, 0)]


def balayage(moteur, questions: list[dict]) -> list[dict]:
    """Recall@5 / MRR@10 de la fusion pour plusieurs jeux de poids (texte, question->image, photo->image),
    sur les mêmes listes de candidats. Sert à documenter le choix des poids (risque de surapprentissage)."""
    from PIL import Image
    from src.recherche.moteur import rrf
    cache = []
    for q in questions:
        if q["type_question"] == "acces":
            continue
        photo = Image.open(RACINE / "eval" / q["photo"]).convert("RGB") if q["photo"] else None
        cache.append((q, moteur.listes(q["utilisateur"], q["question"], photo, "texte_image_egal"),
                      attendus(q["elements_attendus"])))
    out = []
    for w in GRILLE:
        poids = dict(texte=w[0], image_question=w[1], image_photo=w[2])
        r5, rr, echecs = 0, 0.0, []
        for q, listes, att in cache:
            fusion = rrf(listes, poids=poids)[:10]
            rang = next((i for i, (_, _, _, p) in enumerate(fusion, 1) if (p["document_id"], p["page"]) in att), None)
            r5 += bool(rang and rang <= 5)
            rr += 1 / rang if rang else 0
            if not (rang and rang <= 5):
                echecs.append(q["question_id"])
        out.append(dict(poids_texte=w[0], poids_image_question=w[1], poids_image_photo=w[2],
                        recall_at_5=round(r5 / len(cache), 3), mrr_at_10=round(rr / len(cache), 3),
                        echecs_top5=" ".join(echecs)))
    return out


def metriques(lignes: list[dict]) -> dict:
    out = {}
    for config in CONFIGS:
        ls = [l for l in lignes if l["config"] == config and l["type_question"] != "acces"]
        acc = [l for l in lignes if l["config"] == config and l["type_question"] == "acces"]
        par_type = {}
        for t in sorted({l["type_question"] for l in ls}):
            lt = [l for l in ls if l["type_question"] == t]
            par_type[t] = {"n": len(lt), "recall@5": round(sum(l["dans_top5"] for l in lt) / len(lt), 3)}
        out[config] = {"questions": len(ls), "recall@5": round(sum(l["dans_top5"] for l in ls) / len(ls), 3),
                       "mrr@10": round(sum(l["rr_at_10"] for l in ls) / len(ls), 3),
                       "acces_respecte": f"{sum(l['acces_respecte'] for l in acc)}/{len(acc)}", "par_type": par_type}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default=str(RACINE / "eval" / "questions_test.csv"))
    ap.add_argument("--encodeur-image", default=None)
    a = ap.parse_args()
    from src.config import env
    from src.indexation.encodeurs import EncodeurTexte, encodeur_image
    from src.indexation.index_qdrant import client_qdrant
    from src.recherche.moteur import Moteur

    with open(a.questions, encoding="utf-8", newline="") as f:
        questions = list(csv.DictReader(f))
    moteur = Moteur(client_qdrant(), EncodeurTexte(), encodeur_image(a.encodeur_image or env("ENCODEUR_IMAGE", "siglip")))
    lignes = evaluer(moteur, questions)
    with open(RACINE / "eval" / "resultats_evaluation.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    m = metriques(lignes)
    (RACINE / "eval" / "metriques.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    bal = balayage(moteur, questions)
    with open(RACINE / "eval" / "balayage_poids_rrf.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(bal[0]))
        w.writeheader()
        w.writerows(bal)
    for c in CONFIGS:
        print(f"{c:17s} Recall@5 = {m[c]['recall@5']:.3f}   MRR@10 = {m[c]['mrr@10']:.3f}   "
              f"accès respecté {m[c]['acces_respecte']}   {m[c]['par_type']}")
    for l in lignes:
        if l["type_question"] != "acces" and not l["dans_top5"]:
            print(f"  échec {l['question_id']} [{l['config']}] attendu {l['elements_attendus']} -> {l['top5'][:140]}")


if __name__ == "__main__":
    main()
