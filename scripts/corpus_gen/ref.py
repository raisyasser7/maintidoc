"""Lecture de docs/table_reference.md : la table de référence est la source unique des valeurs."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MD = (ROOT / "docs" / "table_reference.md").read_text(encoding="utf-8")


def _clean(s):
    return re.sub(r"\*\*|`", "", s).replace(" ⚠", "").replace("⚠", "").strip()


def _tables(seg):
    out, cur = [], []
    for line in seg.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not set("".join(cells)) <= set("-: "):
                cur.append(cells)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _section(start, end):
    i = MD.index(start)
    return MD[i: MD.index(end, i + 1)]


def _fiche(start, end):
    t = _tables(_section(start, end))[0]
    d = {}
    for champ, val in t[1:]:
        champ = _clean(champ)
        if champ.startswith("Dégivrage"):
            champ = "Dégivrage"
        d[champ] = _clean(val)
    return d


FICHES = {
    "CF-01": _fiche("### 3.1", "### 3.2"),
    "CF-02": _fiche("### 3.2", "### 3.3"),
    "CTA-01": _fiche("### 3.3", "### 3.4"),
    "CTA-02": _fiche("### 3.4", "## 4."),
}


def _codes(start, end):
    t = _tables(_section(start, end))[0]
    keys = ["code", "libelle", "equipements", "cause", "action", "voyant", "ambigu"]
    return [dict(zip(keys, [_clean(c) for c in r])) for r in t[1:]]


CODES = {"chambres_froides": _codes("### 5.1", "### 5.2"), "cta": _codes("### 5.2", "**Total")}


def codes_pour(eq):
    fam = "chambres_froides" if eq.startswith("CF") else "cta"
    return [c for c in CODES[fam] if eq in c["equipements"]]


def code(fam, c):
    return next(x for x in CODES[fam] if x["code"] == c)


def caracteristiques(eq):
    """Lignes (champ, valeur) d'une fiche, sans les champs internes au projet."""
    return [(k, v) for k, v in FICHES[eq].items() if k not in ("equipement_id", "Groupes d'accès")]


if __name__ == "__main__":
    for k, v in FICHES.items():
        print(k, len(v), list(v)[:4])
    for f, l in CODES.items():
        print(f, [c["code"] for c in l])
