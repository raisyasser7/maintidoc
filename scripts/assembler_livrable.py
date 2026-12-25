"""Assemble le dossier L1_MaintiDoc_FARIH-RAIS/ et son ZIP, puis vérifie l'inventaire.

Usage : python scripts/assembler_livrable.py
"""
import csv
import shutil
import sys
from pathlib import Path

EQUIPE = "FARIH-RAIS"
ROOT = Path(__file__).resolve().parent.parent
NOM = f"L1_MaintiDoc_{EQUIPE}"
OUT = ROOT / "Livrable_1" / NOM
CORPUS_OUT = OUT / f"{NOM}_Corpus"


def main():
    rapport = OUT / f"{NOM}_Rapport.pdf"
    if not rapport.exists():
        sys.exit("Rapport absent : lancer d'abord scripts/build_rapport.py")
    lien = OUT / f"{NOM}_LienGitHub.txt"
    if not lien.exists():
        lien.write_text("https://github.com/raisyasser7/maintidoc\n", encoding="utf-8")
    # Le README du livrable 1 lui est propre : celui de la racine décrit la version courante du dépôt.
    if not (OUT / "README.md").exists():
        sys.exit("README.md du livrable 1 absent")

    if CORPUS_OUT.exists():
        shutil.rmtree(CORPUS_OUT)
    shutil.copytree(ROOT / "corpus", CORPUS_OUT, ignore=shutil.ignore_patterns(".gitkeep"))
    for sub in ("documents/famille_1", "documents/famille_2", "images"):
        (CORPUS_OUT / sub).mkdir(parents=True, exist_ok=True)

    # Contrôle : chaque document de l'inventaire existe, et inversement
    with open(CORPUS_OUT / "inventaire.csv", encoding="utf-8") as f:
        attendus = {r["fichier"] for r in csv.DictReader(f)}
    presents = {p.relative_to(CORPUS_OUT).as_posix() for p in CORPUS_OUT.rglob("*")
                if p.is_file() and p.parent != CORPUS_OUT}
    manquants, en_trop = sorted(attendus - presents), sorted(presents - attendus)
    print(f"inventaire : {len(attendus)} ; présents : {len(presents)}")
    if manquants:
        print(f"MANQUANTS ({len(manquants)}) : " + ", ".join(manquants[:5]) + (" ..." if len(manquants) > 5 else ""))
    if en_trop:
        print("HORS INVENTAIRE : " + ", ".join(en_trop))

    autorises = {rapport.name, lien.name, "README.md", CORPUS_OUT.name}
    intrus = [p.name for p in OUT.iterdir() if p.name not in autorises]
    if intrus:
        print("ATTENTION, éléments en trop à la racine : " + ", ".join(intrus))
    if "à compléter" in lien.read_text(encoding="utf-8"):
        print("ATTENTION : URL GitHub non renseignée dans " + lien.name)

    zip_path = shutil.make_archive(str(OUT), "zip", root_dir=OUT.parent, base_dir=NOM)
    print("ZIP :", zip_path)


if __name__ == "__main__":
    main()
