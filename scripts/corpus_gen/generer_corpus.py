"""Génère les documents synthétiques du corpus et vérifie leur cohérence avec corpus/inventaire.csv.

Usage (depuis maintidoc/) : python scripts/corpus_gen/generer_corpus.py
Dépendances : pymupdf, pillow (scripts/requirements-corpus.txt) et Chrome ou Edge.
"""
import csv
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import contenu_f1
import contenu_f2
import svg as S
from render import pages_debordantes, degrader_photo, html_to_pdf, html_to_png, overflow_pages, simuler_scan

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "corpus"
CODES_F1 = {"E1", "E2", "HA", "LA", "dA", "HP", "LP", "dEF", "Ho", "PF"}
CODES_F2 = {"E1", "E2", "E3", "HA", "LA", "AF", "FI", "dA", "dEF", "FS"}
CODE_RE = re.compile(r"(?<![\w-])(E[1-9]|HA|LA|dA|HP|LP|dEF|Ho|PF|AF|FI|FS)(?![\w-])")


def inventaire():
    with open(CORPUS / "inventaire.csv", encoding="utf-8") as f:
        return {r["document_id"]: r for r in csv.DictReader(f)}


def elements_attendus(s):
    if s.strip() == "aucun":
        return set()
    out = set()
    for m in re.finditer(r"(fig|tableau) (\d+\.\d+) p\.(\d+)", s):
        out.add((m.group(1), m.group(2), int(m.group(3))))
    return out


def main():
    inv = inventaire()
    erreurs, tmp = [], Path(tempfile.mkdtemp(prefix="maintidoc_"))
    docs = [(d, "famille_1") for d in contenu_f1.documents()] + [(d, "famille_2") for d in contenu_f2.documents()]
    for doc, fam in docs:
        r = inv.get(doc.id)
        if not r:
            erreurs.append(f"{doc.id} : absent de l'inventaire"); continue
        out = CORPUS / r["fichier"]
        out.parent.mkdir(parents=True, exist_ok=True)
        html = tmp / f"{doc.id}.html"
        html.write_text(doc.html(), encoding="utf-8")
        deb = pages_debordantes(html)
        if deb:
            erreurs.append(f"{doc.id} : contenu qui déborde sur les pages {deb}")
        cible = tmp / f"{doc.id}_texte.pdf" if doc.scan else out
        html_to_pdf(html, cible)
        n = overflow_pages(cible)
        if n != len(doc.pages) or n != int(r["nb_pages"]):
            erreurs.append(f"{doc.id} : {n} pages imprimées, {len(doc.pages)} prévues, {r['nb_pages']} à l'inventaire")
        if doc.scan:
            simuler_scan(cible, out, seed=doc.id)
        if (r["format"] == "pdf_scanne") != doc.scan:
            erreurs.append(f"{doc.id} : format incohérent avec l'inventaire")
        attendus, obtenus = elements_attendus(r["elements_visuels"]), set(doc.elements())
        if attendus != obtenus:
            erreurs.append(f"{doc.id} : éléments visuels {sorted(obtenus ^ attendus)} non concordants")
        texte = html.read_text(encoding="utf-8")
        texte = re.sub(r"<style>.*?</style>|<svg.*?</svg>|<[^>]+>", " ", texte, flags=re.S)
        autorises = CODES_F1 if fam == "famille_1" else CODES_F2
        hors = sorted(set(CODE_RE.findall(texte)) - autorises)
        if hors:
            erreurs.append(f"{doc.id} : codes d'une autre famille {hors}")
        print(f"ok {doc.id:38s} {n:2d} p.{'  (scan)' if doc.scan else ''}")

    photos = {**contenu_f1.PHOTOS, **contenu_f2.PHOTOS}
    for pid, spec in photos.items():
        r = inv[pid]
        scene = tmp / f"{pid}.html"
        scene.write_text(S.photo_scene(spec["panel"](), angle=spec["angle"], glare=spec.get("glare", False), plein_cadre=spec.get("plein_cadre", False)), encoding="utf-8")
        brut = tmp / f"{pid}.png"
        html_to_png(scene, brut)
        out = CORPUS / r["fichier"]
        out.parent.mkdir(parents=True, exist_ok=True)
        degrader_photo(brut, out, flou=spec["flou"], seed=sum(map(ord, pid)))
        print(f"ok {pid:38s} image")

    presents = {p.relative_to(CORPUS).as_posix() for p in CORPUS.rglob("*") if p.is_file() and p.parent != CORPUS and p.name != ".gitkeep"}
    manquants = sorted({r["fichier"] for r in inv.values()} - presents)
    en_trop = sorted(presents - {r["fichier"] for r in inv.values()})
    print(f"\n{len(presents)} fichiers présents ; manquants : {manquants or 'aucun'} ; hors inventaire : {en_trop or 'aucun'}")
    if erreurs:
        print("\nERREURS :\n- " + "\n- ".join(erreurs))
        sys.exit(1)
    print("Contrôles de cohérence : aucune erreur.")


if __name__ == "__main__":
    main()
