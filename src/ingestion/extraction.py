"""Extraction et découpage des documents du corpus en éléments recherchables.

Stratégie de découpage (justifiée dans le rapport et la veille) :
- découpage selon la STRUCTURE du document : un passage = un titre de section + son contenu,
  sans jamais franchir une page (pour que la citation page soit exacte) ;
- une section longue est redécoupée en fenêtres de ~180 mots avec 30 mots de chevauchement ;
- tableaux et figures sont des éléments à part entière, repérés par leur légende numérotée
  (« Tableau 12.1 », « Figure 6.1 ») : identifiants stables tableau_12_1, figure_6_1 ;
- le texte indexé d'un passage est préfixé par le titre du document et de la section
  (en-tête contextuel), ce qui aide à distinguer deux familles qui partagent les mêmes codes.
"""
from __future__ import annotations

import io
import re

import pymupdf
from PIL import Image

from src.ingestion.modele import DocMeta, Element
from src.ingestion.ocr import ocr

HAUT, BAS = 60, 800            # en-tête et pied de page répétés sur chaque page (exclus)
TITRE_MIN = 11.9               # taille minimale d'un titre de section (en gras)
FENETRE, CHEVAUCHEMENT = 180, 30
DPI_FIGURE, DPI_PAGE, DPI_OCR = 150, 100, 200
RE_LEGENDE = re.compile(r"^(Figure|Tableau)\s+(\d+)[.,](\d+)\s*[-–—:]?\s*(.*)", re.S)


def _png(pix_ou_image) -> bytes:
    buf = io.BytesIO()
    if isinstance(pix_ou_image, Image.Image):
        pix_ou_image.save(buf, "PNG", optimize=True)
        return buf.getvalue()
    return pix_ou_image.tobytes("png")


def _fenetres(mots: list[str]) -> list[str]:
    if len(mots) <= FENETRE + CHEVAUCHEMENT:
        return [" ".join(mots)]
    pas = FENETRE - CHEVAUCHEMENT
    return [" ".join(mots[i:i + FENETRE]) for i in range(0, max(len(mots) - CHEVAUCHEMENT, 1), pas)]


def _dans(bbox, zone, marge=2.0) -> bool:
    x0, y0, x1, y1 = bbox
    return x0 >= zone[0] - marge and y0 >= zone[1] - marge and x1 <= zone[2] + marge and y1 <= zone[3] + marge


def _base(doc: DocMeta, **kw) -> dict:
    return dict(document_id=doc.document_id, version=doc.version, famille_equipement=doc.famille,
                equipement_id=doc.equipement_id, type_document=doc.type_document,
                titre_document=doc.titre, groupes_acces=doc.groupes_acces, usage_test=doc.usage_test, **kw)


def _ligne_utile(ligne: str) -> bool:
    """OCR : écarte les lignes parasites (traits et cadres lus comme « ——…— ») et l'en-tête du site."""
    l = ligne.strip()
    if len(l) < 2 or l.startswith("Atlas Frais"):
        return False
    return sum(c.isalnum() for c in l) / len(l) >= 0.4


def cle_page(doc_id: str, page: int) -> str:
    return f"pages/{doc_id}/p{page:02d}.png"


def extraire_pdf_texte(doc: DocMeta, chemin) -> tuple[list[Element], dict[str, bytes]]:
    pdf = pymupdf.open(chemin)
    elements, objets = [], {}
    section = doc.titre
    for page in pdf:
        p = page.number + 1
        objets[cle_page(doc.document_id, p)] = _png(page.get_pixmap(dpi=DPI_PAGE))

        lignes = []
        for b in page.get_text("dict")["blocks"]:
            if b["type"] != 0:
                continue
            for l in b["lines"]:
                texte = "".join(s["text"] for s in l["spans"]).strip()
                if texte and HAUT <= l["bbox"][1] <= BAS:
                    s = l["spans"][0]
                    lignes.append(dict(bbox=l["bbox"], texte=texte, taille=s["size"], gras=bool(s["flags"] & 16)))

        tables = page.find_tables().tables
        zones_tables = [t.bbox for t in tables]
        clusters = [tuple(r) for r in page.cluster_drawings()]
        legendes = [l for l in lignes if RE_LEGENDE.match(l["texte"])]
        utilisees = set()

        # --- Tableaux : contenu en markdown + légende numérotée située juste en dessous
        for k, t in enumerate(tables, 1):
            leg = next((l for l in legendes if l["texte"].startswith("Tableau") and 0 <= l["bbox"][1] - t.bbox[3] <= 30), None)
            if leg:
                m = RE_LEGENDE.match(leg["texte"])
                eid, titre = f"tableau_{m[2]}_{m[3]}", leg["texte"]
                utilisees.add(id(leg))
            else:
                titres = [l["texte"] for l in lignes if l["gras"] and l["taille"] >= TITRE_MIN and l["bbox"][3] <= t.bbox[1]]
                eid, titre = f"tableau_{p}_{k}", f"Tableau sans légende (section : {titres[-1] if titres else section})"
            elements.append(Element(element_id=eid, page=p, type_element="tableau",
                                    texte=f"{doc.titre} — {titre}\n{t.to_markdown()}", source_extraction="pymupdf",
                                    uri_page=cle_page(doc.document_id, p), bbox=list(t.bbox),
                                    **_base(doc)))

        # --- Figures : groupe de tracés vectoriels qui se termine juste au-dessus de la légende
        zones_figures = []
        for leg in (l for l in legendes if l["texte"].startswith("Figure")):
            m = RE_LEGENDE.match(leg["texte"])
            cands = [c for c in clusters if -3 <= leg["bbox"][1] - c[3] <= 30
                     and not any(_dans(c, z, 4) for z in zones_tables)]
            zone = max(cands, key=lambda c: c[3]) if cands else None
            eid = f"figure_{m[2]}_{m[3]}"
            cle = f"figures/{doc.document_id}/{eid}.png"
            clip = pymupdf.Rect(zone) if zone else page.rect
            objets[cle] = _png(page.get_pixmap(dpi=DPI_FIGURE, clip=clip))
            etiquettes = [l["texte"] for l in lignes if zone and _dans(l["bbox"], zone)]
            if zone:
                zones_figures.append(zone)
            utilisees.add(id(leg))
            texte = f"{doc.titre} — {leg['texte']}" + ("\nÉtiquettes : " + " · ".join(etiquettes) if etiquettes else "")
            elements.append(Element(element_id=eid, page=p, type_element="figure", texte=texte,
                                    source_extraction="pymupdf", uri_image=cle,
                                    uri_page=cle_page(doc.document_id, p), bbox=list(clip),
                                    **_base(doc)))

        # --- Passages : le reste du texte, regroupé par section
        blocs, courant = [], []
        for l in lignes:
            if id(l) in utilisees or any(_dans(l["bbox"], z) for z in zones_tables + zones_figures):
                continue
            if l["gras"] and l["taille"] >= TITRE_MIN and len(l["texte"]) < 120:
                if courant:
                    blocs.append((section, courant))
                section, courant = l["texte"], []
            else:
                courant.append(l["texte"])
        if courant:
            blocs.append((section, courant))
        n = 0
        for titre_section, contenu in blocs:
            for fen in _fenetres(" ".join(contenu).split()):
                if len(fen.split()) < 4:
                    continue
                n += 1
                elements.append(Element(element_id=f"passage_{p}_{n}", page=p, type_element="passage",
                                        texte=f"{doc.titre} — {titre_section}\n{fen}",
                                        source_extraction="pymupdf", uri_page=cle_page(doc.document_id, p),
                                        extra={"section": titre_section, "extrait": fen}, **_base(doc)))
    return elements, objets


def extraire_pdf_scanne(doc: DocMeta, chemin, moteur_ocr: str = "tesseract") -> tuple[list[Element], dict[str, bytes]]:
    """Page image sans couche texte : OCR, puis découpage en paragraphes ; la page entière est
    indexée comme image, et chaque légende « Figure x.y » lue par l'OCR crée un élément figure."""
    pdf = pymupdf.open(chemin)
    elements, objets = [], {}
    for page in pdf:
        p = page.number + 1
        cle = cle_page(doc.document_id, p)
        objets[cle] = _png(page.get_pixmap(dpi=DPI_PAGE))
        pix = page.get_pixmap(dpi=DPI_OCR, colorspace=pymupdf.csGRAY)
        image = Image.frombytes("L", (pix.width, pix.height), pix.samples)
        texte = ocr(image, moteur_ocr)
        lignes = [l.strip() for l in texte.splitlines() if _ligne_utile(l)]
        # en-tête et pied de page répétés : retirés (identifiant du document)
        lignes = [l for l in lignes if doc.document_id not in l.replace(" ", "")]
        elements.append(Element(element_id=f"page_{p}", page=p, type_element="page",
                                texte=f"{doc.titre} — page {p} (document scanné)\n" + " ".join(lignes)[:1500],
                                source_extraction="ocr", uri_image=cle, uri_page=cle, **_base(doc)))
        for l in lignes:
            m = RE_LEGENDE.match(l)
            if m and m[1] == "Figure":
                elements.append(Element(element_id=f"figure_{m[2]}_{m[3]}", page=p, type_element="figure",
                                        texte=f"{doc.titre} — {l}", source_extraction="ocr", uri_image=cle, uri_page=cle,
                                        extra={"region": "page entière (document scanné)"}, **_base(doc)))
        n = 0
        for fen in _fenetres(" ".join(lignes).split()):
            if len(fen.split()) < 4:
                continue
            n += 1
            elements.append(Element(element_id=f"passage_{p}_{n}", page=p, type_element="passage",
                                    texte=f"{doc.titre}\n{fen}", source_extraction="ocr", uri_page=cle,
                                    extra={"extrait": fen}, **_base(doc)))
    return elements, objets


def extraire_image(doc: DocMeta, chemin) -> tuple[list[Element], dict[str, bytes]]:
    """Photo ou maquette d'afficheur : indexée comme image ; son texte est le titre de l'inventaire."""
    image = Image.open(chemin).convert("RGB")
    cle = f"photos/{doc.document_id}.png"
    objets = {cle: _png(image)}
    el = Element(element_id="photo_1_1", page=1, type_element="photo", texte=doc.titre,
                 source_extraction="inventaire", uri_image=cle, uri_page=cle, **_base(doc))
    return [el], objets


def extraire(doc: DocMeta, chemin, moteur_ocr: str = "tesseract"):
    if doc.format == "pdf_texte":
        return extraire_pdf_texte(doc, chemin)
    if doc.format == "pdf_scanne":
        return extraire_pdf_scanne(doc, chemin, moteur_ocr)
    if doc.format == "image":
        return extraire_image(doc, chemin)
    raise ValueError(f"format inconnu : {doc.format}")
