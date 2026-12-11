"""Assemble le rapport HTML (diagrammes, inventaire, codes) puis l'imprime en PDF avec Chrome/Edge headless.

Usage : python scripts/build_rapport.py [chemin_pdf_sortie]
"""
import csv
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "rapport" / "rapport_L1.html"
BUILD = ROOT / "docs" / "rapport" / "build"
DEFAULT_PDF = ROOT / "livrables" / "Livrable_1" / "L1_MaintiDoc_FARIH-RAIS" / "L1_MaintiDoc_FARIH-RAIS_Rapport.pdf"

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "msedge",
]


def table(headers, rows):
    h = "".join(f"<th>{html.escape(x)}</th>" for x in headers)
    b = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{b}</table>"


def inventaire_html():
    with open(ROOT / "corpus" / "inventaire.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cols = ["document_id", "famille_equipement", "equipement_id", "type_document", "version",
            "nb_pages", "format", "elements_visuels", "groupe_acces", "usage_test"]
    return table(["document_id", "famille", "équipement", "type", "version", "p.", "format",
                  "éléments visuels", "groupes", "usage"], [[r[c] for c in cols] for r in rows])


def md_tables(md, start, end):
    """Extrait les tableaux markdown entre deux titres."""
    seg = md[md.index(start): md.index(end)]
    out, cur = [], []
    for line in seg.splitlines():
        if line.startswith("|"):
            cur.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [[r for r in t if not set("".join(r)) <= set("-: ")] for t in out]


def clean(s):
    return re.sub(r"\*\*|`", "", s)


def codes_html():
    md = (ROOT / "docs" / "table_reference.md").read_text(encoding="utf-8")
    parts = []
    for title, start, end in [("Famille 1 : régulateur FrigoNord FN-R300", "### 5.1", "### 5.2"),
                              ("Famille 2 : régulateur AéroMaroc AM-C500", "### 5.2", "## 6.")]:
        t = md_tables(md, start, end)[0]
        keep = [0, 1, 2, 5, 6]  # Code, Libellé, Équipements, Voyant, Ambigu
        parts.append(f"<h3>{title}</h3>" + table([clean(t[0][i]) for i in keep],
                                                 [[clean(r[i]) for i in keep] for r in t[1:]]))
    t = md_tables(md, "## 6.", "## 7.")[0]
    parts.append("<h3>Ambiguïtés entre familles</h3>" + table([clean(c) for c in t[0]], [[clean(c) for c in r] for r in t[1:]]))
    return "".join(parts)


def main():
    out_pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PDF
    page = SRC.read_text(encoding="utf-8")
    for mmd in (ROOT / "docs" / "diagrammes").glob("*.mmd"):
        page = page.replace("{{DIAG_%s}}" % mmd.stem, html.escape(mmd.read_text(encoding="utf-8")))
    page = page.replace("{{INVENTAIRE}}", inventaire_html()).replace("{{CODES}}", codes_html())
    left = re.findall(r"\{\{(?:DIAG_\w+|INVENTAIRE|CODES)\}\}", page)
    assert not left, f"marqueurs non remplacés : {left}"
    BUILD.mkdir(parents=True, exist_ok=True)
    built = BUILD / "rapport_L1_complet.html"
    built.write_text(page, encoding="utf-8")

    browser = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
    if not browser:
        sys.exit("Chrome/Edge introuvable : ouvrir " + str(built) + " et imprimer en PDF.")
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=20000", "--run-all-compositor-stages-before-draw",
                    f"--print-to-pdf={out_pdf}", built.as_uri()], check=True, timeout=180)
    print("PDF :", out_pdf)


if __name__ == "__main__":
    main()
