"""Livrable 2 : rapport PDF, veille PDF, dossier de résultats et ZIP L2_MaintiDoc_FARIH-RAIS.

Les tableaux chiffrés du rapport sont lus dans les fichiers produits par les scripts
(eval/*.csv, eval/metriques.json, data/ingestion_resume.json) : aucun chiffre n'est recopié à la main.
Usage : python scripts/build_livrable_L2.py
"""
from __future__ import annotations

import csv
import html
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOM = "L2_MaintiDoc_FARIH-RAIS"
OUT = ROOT / "livrables" / "Livrable_2" / NOM
RES = OUT / f"{NOM}_Resultats"
BUILD = ROOT / "docs" / "rapport" / "build"
URL_DEPOT, TAG = "https://github.com/raisyasser7/maintidoc", "v0.2-L2"
CONFIGS = ("texte", "texte_image", "texte_image_egal")
NOMS = {"texte": "texte seul", "texte_image": "texte + images, RRF pondérée (retenue)",
        "texte_image_egal": "texte + images, RRF à poids égaux"}
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "google-chrome", "chromium"]


def esc(x) -> str:
    return html.escape(str(x))


def table(headers, rows, cls=""):
    h = "".join(f"<th>{esc(x)}</th>" for x in headers)
    b = "".join("<tr>" + "".join(f"<td>{c if str(c).startswith('<') else esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><tr>{h}</tr>{b}</table>'


def lire_csv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def md_vers_html(md: str) -> str:
    """Markdown minimal (titres, listes, tableaux, gras, code) pour le document de veille."""
    out, tab, liste = [], [], False

    def inline(t):
        t = esc(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
        return re.sub(r"`(.+?)`", r"<code>\1</code>", t)

    def fin_tab():
        nonlocal tab
        if tab:
            rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in tab]
            rows = [r for r in rows if not set("".join(r)) <= set("-: ")]
            out.append("<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>" +
                       "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:]) + "</table>")
            tab = []

    for l in md.splitlines():
        if l.startswith("|"):
            tab.append(l)
            continue
        fin_tab()
        if l.startswith("- "):
            if not liste:
                out.append("<ul>")
                liste = True
            out.append(f"<li>{inline(l[2:])}</li>")
            continue
        if liste:
            out.append("</ul>")
            liste = False
        if l.startswith("### "):
            out.append(f"<h3>{inline(l[4:])}</h3>")
        elif l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>")
        elif l.startswith("# "):
            out.append(f"<h1>{inline(l[2:])}</h1>")
        elif l.strip():
            out.append(f"<p>{inline(l)}</p>")
    fin_tab()
    if liste:
        out.append("</ul>")
    return "\n".join(out)


def imprimer(src_html: Path, pdf: Path):
    exe = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
    if not exe:
        sys.exit("Chrome ou Edge introuvable")
    pdf.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=20000",
                    "--run-all-compositor-stages-before-draw", f"--print-to-pdf={pdf}", src_html.as_uri()],
                   check=True, capture_output=True, timeout=180)


def remplacements() -> dict[str, str]:
    ev = ROOT / "eval"
    resume = json.loads((ROOT / "data" / "ingestion_resume.json").read_text(encoding="utf-8"))
    metr = json.loads((ev / "metriques.json").read_text(encoding="utf-8"))
    res = lire_csv(ev / "resultats_evaluation.csv")
    qs = {q["question_id"]: q for q in lire_csv(ev / "questions_test.csv")}
    bench = lire_csv(ev / "benchmark_outils.csv")
    r = {}
    r["INGESTION"] = table(["Mesure", "Valeur"], [
        ["Éléments indexés", resume["elements"]],
        ["Par type", " · ".join(f"{k} {v}" for k, v in resume["par_type"].items())],
        ["Par source d'extraction", " · ".join(f"{k} {v}" for k, v in resume["par_source"].items())],
        ["Points de l'index texte (BGE-M3)", resume["points_texte"]],
        ["Points de l'index image", f"{resume['points_image']} ({resume['encodeur_image']})"],
        ["Fichiers dans MinIO (figures, pages, photos)", resume["objets"]],
        ["Durées", f"extraction + OCR {resume['extraction_s']} s · stockage {resume['stockage_s']} s · "
                   f"index texte {resume['index_texte_s']} s · index image {resume['index_image_s']} s · "
                   f"total {resume['total_s']} s (RTX 4060 8 Go)"]])
    r["BENCHMARK"] = table(["Composant", "Option", "Qualité", "Temps", "Mémoire", "Licence", "Décision"],
                           [[b["composant"], b["option"], b["qualite"], b["temps"], b["memoire"], b["licence"],
                             f"<b>{esc(b['decision'])}</b>"] for b in bench], "small")
    lignes = []
    for qid, q in qs.items():
        cell = {}
        for l in (x for x in res if x["question_id"] == qid):
            if q["type_question"] == "acces":
                cell[l["config"]] = "refus respecté" if l["acces_respecte"] == "1" else "FUITE"
            else:
                cell[l["config"]] = (f"rang {l['rang_premier_bon']}" if l["rang_premier_bon"] else "absent du top 10")
                cell[l["config"]] = ("✔ " if l["dans_top5"] == "1" else "✘ ") + cell[l["config"]]
        lignes.append([qid, q["type_question"], q["utilisateur"], "oui" if q["photo"] else "", q["question"],
                       cell.get("texte", ""), cell.get("texte_image", ""), cell.get("texte_image_egal", "")])
    r["EVAL"] = table(["ID", "Type", "Utilisateur", "Photo", "Question", "Texte seul", "Texte + images (pondérée)",
                       "Texte + images (poids égaux)"], lignes, "small")
    r["METRIQUES"] = table(["Configuration", "Questions", "Recall@5", "MRR@10", "Accès respecté"], [
        [NOMS[c], metr[c]["questions"], f"{metr[c]['recall@5']:.2f}", f"{metr[c]['mrr@10']:.2f}", metr[c]["acces_respecte"]]
        for c in CONFIGS])
    types = sorted(metr["texte"]["par_type"])
    r["PAR_TYPE"] = table(["Type de question", "n"] + [f"Recall@5 {NOMS[c]}" for c in CONFIGS], [
        [t, metr["texte"]["par_type"][t]["n"]] + [f"{metr[c]['par_type'][t]['recall@5']:.2f}" for c in CONFIGS]
        for t in types])
    bal = lire_csv(ev / "balayage_poids_rrf.csv")
    r["BALAYAGE"] = table(["Poids texte", "Poids question → image", "Poids photo → image", "Recall@5", "MRR@10",
                           "Questions hors top 5"],
                          [[b["poids_texte"], b["poids_image_question"], b["poids_image_photo"], b["recall_at_5"],
                            b["mrr_at_10"], b["echecs_top5"] or "aucune"] for b in bal], "small")
    tests = (ROOT / "eval" / "tests_acces.txt")
    r["TESTS"] = f"<pre>{esc(tests.read_text(encoding='utf-8'))}</pre>" if tests.exists() else ""
    ex = ROOT / "eval" / "exemple_element.json"
    r["EXEMPLE"] = f"<pre>{esc(ex.read_text(encoding='utf-8'))}</pre>" if ex.exists() else ""
    for mmd in (ROOT / "docs" / "diagrammes").glob("*.mmd"):
        r["DIAG_" + mmd.stem] = esc(mmd.read_text(encoding="utf-8"))
    for nom in ("recherche_texte", "recherche_photo", "acces_refuse"):
        r["CAPTURE_" + nom] = (ROOT / "eval" / "captures" / f"{nom}.png").as_uri()
    return r


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    page = (ROOT / "docs" / "rapport" / "rapport_L2.html").read_text(encoding="utf-8")
    for k, v in remplacements().items():
        page = page.replace("{{" + k + "}}", v)
    reste = re.findall(r"\{\{[A-Z_0-9a-z]+\}\}", page)
    assert not reste, f"marqueurs non remplacés : {reste}"
    (BUILD / "rapport_L2.html").write_text(page, encoding="utf-8")
    imprimer(BUILD / "rapport_L2.html", OUT / f"{NOM}_Rapport.pdf")

    gabarit = (ROOT / "docs" / "rapport" / "rapport_L2.html").read_text(encoding="utf-8")
    style = gabarit[gabarit.index("<style>"): gabarit.index("</style>") + 8]
    corps = md_vers_html((ROOT / "docs" / "veille" / "veille_rag.md").read_text(encoding="utf-8"))
    (BUILD / "veille.html").write_text(f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
                                       f'<title>{NOM} - Veille</title>{style}<style>h1{{break-before:auto}}'
                                       f'h2{{break-before:auto}}</style></head><body class="veille">{corps}</body></html>',
                                       encoding="utf-8")
    imprimer(BUILD / "veille.html", OUT / f"{NOM}_Veille.pdf")

    (OUT / f"{NOM}_LienGitHub.txt").write_text(f"{URL_DEPOT}\n{TAG}\n", encoding="utf-8")
    shutil.copy2(ROOT / "README.md", OUT / "README.md")
    if RES.exists():
        shutil.rmtree(RES)
    (RES / "captures").mkdir(parents=True)
    for src, dst in [("eval/questions_test.csv", "questions_test.csv"), ("eval/resultats_evaluation.csv", "resultats_evaluation.csv"),
                     ("corpus/inventaire.csv", "inventaire.csv"), ("docs/veille/sources_veille.csv", "sources_veille.csv"),
                     ("eval/benchmark_outils.csv", "benchmark_outils.csv")]:
        shutil.copy2(ROOT / src, RES / dst)
    for nom in ("recherche_texte", "recherche_photo", "acces_refuse"):
        shutil.copy2(ROOT / "eval" / "captures" / f"{nom}.png", RES / "captures" / f"{nom}.png")

    attendu = {f"{NOM}_Rapport.pdf", f"{NOM}_Veille.pdf", f"{NOM}_LienGitHub.txt", "README.md", f"{NOM}_Resultats"}
    present = {p.name for p in OUT.iterdir()}
    assert present == attendu, f"contenu du dossier : en trop {present - attendu}, manquant {attendu - present}"
    zp = OUT.parent / f"{NOM}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.rglob("*")):
            z.write(f, f.relative_to(OUT.parent).as_posix())
    import pymupdf
    for pdf in (f"{NOM}_Rapport.pdf", f"{NOM}_Veille.pdf"):
        print(pdf, len(pymupdf.open(OUT / pdf)), "pages")
    print("ZIP :", zp, f"{zp.stat().st_size / 1e6:.1f} Mo")


if __name__ == "__main__":
    main()
