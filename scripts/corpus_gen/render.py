"""Mise en page des documents synthétiques (HTML A4 -> PDF via Chrome) et simulation de scan."""
import html
import io
import random
import shutil
import subprocess
from pathlib import Path

BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "google-chrome", "chromium"]
BROWSER = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)

BRANDS = {
    "frigonord": ("FrigoNord", "#1f5fa8", "Équipements frigorifiques - document technique"),
    "aeromaroc": ("AéroMaroc", "#0f6e74", "Traitement de l'air - document technique"),
    "interne": ("Atlas Frais", "#5d4a8a", "Service maintenance - document interne"),
}

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: Calibri, "Segoe UI", Arial, sans-serif; font-size: 10.6pt; color: #1d2733; }
.page { width: 210mm; height: 297mm; padding: 14mm 16mm 16mm; position: relative; break-after: page; overflow: hidden; }
.page:last-child { break-after: auto; }
.hd { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2.5px solid var(--c);
      padding-bottom: 4px; margin-bottom: 9mm; font-size: 8.6pt; color: #555; }
.hd b { font-size: 13pt; color: var(--c); letter-spacing: .5px; }
.ft { position: absolute; left: 16mm; right: 16mm; bottom: 8mm; border-top: 1px solid #bbb; padding-top: 3px;
      font-size: 8.2pt; color: #555; display: flex; justify-content: space-between; }
h1 { font-size: 15pt; color: var(--c); margin: 0 0 8px; }
h2 { font-size: 12pt; color: var(--c); margin: 12px 0 5px; }
p { margin: 4px 0 7px; text-align: justify; line-height: 1.38; }
ul, ol { margin: 3px 0 8px; padding-left: 20px; line-height: 1.35; }
li { margin: 2px 0; }
table { border-collapse: collapse; width: 100%; margin: 4px 0 4px; font-size: 9pt; }
th, td { border: 1px solid #9aa8b8; padding: 3px 5px; vertical-align: top; text-align: left; }
th { background: #e9eef5; }
.cap { font-size: 8.8pt; font-style: italic; color: #333; margin: 2px 0 10px; }
.fig { border: 1px solid #ccd5df; padding: 6px; margin: 6px 0 2px; text-align: center; }
.fig svg { max-height: 120mm; }
.note { border-left: 3px solid var(--c); background: #f3f6fa; padding: 5px 8px; margin: 6px 0 9px; }
.warn { border: 1.5px solid #c0392b; background: #fdf0ee; padding: 6px 9px; margin: 6px 0 9px; }
.warn b:first-child { color: #c0392b; }
.cover { display: flex; flex-direction: column; justify-content: center; height: 220mm; }
.cover .t { font-size: 24pt; font-weight: bold; color: var(--c); line-height: 1.2; }
.cover .s { font-size: 13pt; margin-top: 8mm; color: #333; }
.cover table { width: 75%; margin-top: 18mm; font-size: 10.5pt; }
.toc td { border: none; border-bottom: 1px dotted #999; padding: 4px 2px; font-size: 10.5pt; }
.sig td { height: 16mm; }
.mono { font-family: Consolas, monospace; }
"""


# ------------------------------------------------------------------ blocs de contenu
def H(t): return ("h1", t)
def H2(t): return ("h2", t)
def P(t): return ("p", t)
def UL(items): return ("ul", items)
def OL(items): return ("ol", items)
def NOTE(t): return ("note", t)
def WARN(t): return ("warn", t)
def RAW(t): return ("raw", t)
def TAB(num, caption, headers, rows, widths=None): return ("tab", num, caption, headers, rows, widths)
def FIG(num, caption, svg_code, maxh=None): return ("fig", num, caption, svg_code, maxh)
def TOC(): return ("toc",)
def COVER(sous_titre, extra=None): return ("cover", sous_titre, extra or [])
def SIGN(): return ("sign",)


def esc(s):
    """Échappe le texte ; **gras** est autorisé."""
    s = html.escape(str(s))
    parts = s.split("**")
    return "".join(f"<b>{p}</b>" if i % 2 else p for i, p in enumerate(parts))


class Doc:
    def __init__(self, id, titre, version, eq, marque, pages, scan=False):
        self.id, self.titre, self.version, self.eq, self.marque = id, titre, version, eq, marque
        self.pages, self.scan = pages, scan

    # titres de page (pour le sommaire et les contrôles)
    def titres(self):
        out = []
        for i, blocs in enumerate(self.pages, 1):
            t = next((b[1] for b in blocs if b[0] == "h1"), None)
            if t:
                out.append((i, t))
        return out

    def elements(self):
        """Liste des (type, numéro, page) des figures et tableaux."""
        out = []
        for i, blocs in enumerate(self.pages, 1):
            for b in blocs:
                if b[0] in ("tab", "fig") and b[1]:
                    out.append(("tableau" if b[0] == "tab" else "fig", b[1], i))
        return out

    def bloc_html(self, b):
        k = b[0]
        if k == "h1": return f"<h1>{esc(b[1])}</h1>"
        if k == "h2": return f"<h2>{esc(b[1])}</h2>"
        if k == "p": return f"<p>{esc(b[1])}</p>"
        if k in ("ul", "ol"): return f"<{k}>" + "".join(f"<li>{esc(x)}</li>" for x in b[1]) + f"</{k}>"
        if k == "note": return f'<div class="note">{esc(b[1])}</div>'
        if k == "warn": return f'<div class="warn">{esc(b[1])}</div>'
        if k == "raw": return b[1]
        if k == "tab":
            _, num, cap, hd, rows, widths = b
            ws = widths or [None] * len(hd)
            th = "".join(f'<th{f" style=width:{w}" if w else ""}>{esc(h)}</th>' for h, w in zip(hd, ws))
            tr = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
            cap_html = f'<div class="cap">Tableau {num} - {esc(cap)}</div>' if num else '<div style="height:8px"></div>'
            return f'<table><tr>{th}</tr>{tr}</table>{cap_html}'
        if k == "fig":
            _, num, cap, code, maxh = b
            if maxh:  # la hauteur maximale s'applique au dessin lui-même (mise à l'échelle sans débordement)
                code = code.replace('style="max-height:100%"', f'style="max-height:{maxh}"', 1)
            return f'<div class="fig">{code}</div><div class="cap">Figure {num} - {esc(cap)}</div>'
        if k == "toc":
            rows = "".join(f"<tr><td>{esc(t)}</td><td style='text-align:right'>{p}</td></tr>" for p, t in self.titres() if p > 2)
            return f"<h1>Sommaire</h1><table class='toc'>{rows}</table>"
        if k == "cover":
            _, sous, extra = b
            rows = [("Document", self.id), ("Version", self.version), ("Équipement(s)", self.eq)] + list(extra)
            tr = "".join(f"<tr><th>{esc(a)}</th><td>{esc(v)}</td></tr>" for a, v in rows)
            return (f'<div class="cover"><div class="t">{esc(self.titre)}</div><div class="s">{esc(sous)}</div>'
                    f"<table>{tr}</table></div>")
        if k == "sign":
            return ('<table class="sig"><tr><th>Rédigé par</th><th>Vérifié par</th><th>Approuvé par</th></tr>'
                    f"<tr><td>{'Technicien F1' if self.eq.startswith('CF') else 'Technicien C1'}</td><td>Responsable R1</td><td>Responsable R1</td></tr></table>")
        raise ValueError(k)

    def html(self):
        nom, couleur, sous = BRANDS[self.marque]
        n = len(self.pages)
        pages = []
        for i, blocs in enumerate(self.pages, 1):
            corps = "".join(self.bloc_html(b) for b in blocs)
            pages.append(
                f'<div class="page"><div class="hd"><span><b>{esc(nom)}</b>&nbsp;&nbsp;{esc(sous)}</span>'
                f"<span>{esc(self.id)} · {esc(self.version)}</span></div>{corps}"
                f'<div class="ft"><span>{self.id} · {esc(self.version)} · page {i}/{n}</span>'
                f"<span>Document synthétique - données fictives</span></div></div>")
        return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{esc(self.titre)}</title>'
                f"<style>:root{{--c:{couleur};}}{CSS}</style></head><body>{''.join(pages)}{CHECK_JS}</body></html>")


CHECK_JS = """<script>const r=[];document.querySelectorAll('.page').forEach((p,i)=>{
const ft=p.querySelector('.ft').getBoundingClientRect().top;let m=0;
p.querySelectorAll('*').forEach(c=>{if(!c.closest('.ft')&&!c.closest('svg')||c.tagName==='svg')m=Math.max(m,c.getBoundingClientRect().bottom)});
if(m>ft-2)r.push(i+1)});document.body.setAttribute('data-overflow',r.join(','));</script>"""


def pages_debordantes(html_path):
    """Numéros des pages dont le contenu empiète sur le pied de page (mesure dans Chrome)."""
    out = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--window-size=900,1200", "--virtual-time-budget=3000",
                          "--dump-dom", Path(html_path).as_uri()], capture_output=True, timeout=120)
    import re
    m = re.search(rb'data-overflow="([^"]*)"', out.stdout)
    if m is None:
        return ["mesure impossible"]
    return [x for x in m.group(1).decode().split(",") if x]


def chrome(args, timeout=120):
    if not BROWSER:
        raise SystemExit("Chrome ou Edge introuvable")
    subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--hide-scrollbars", *args],
                   check=True, timeout=timeout, capture_output=True)


def html_to_pdf(html_path, pdf_path):
    chrome(["--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", Path(html_path).as_uri()])


def html_to_png(html_path, png_path, w=1000, h=750):
    chrome([f"--window-size={w},{h}", f"--screenshot={png_path}", Path(html_path).as_uri()])


def overflow_pages(pdf_path):
    import pymupdf
    return pymupdf.open(pdf_path).page_count


def simuler_scan(pdf_in, pdf_out, seed):
    """Rasterise chaque page (niveaux de gris, inclinaison, bruit, JPEG) : PDF image sans couche texte."""
    import pymupdf
    from PIL import Image, ImageFilter
    rnd = random.Random(seed)
    src, dst = pymupdf.open(pdf_in), pymupdf.open()
    for page in src:
        pix = page.get_pixmap(dpi=200, colorspace=pymupdf.csGRAY)
        img = Image.frombytes("L", (pix.width, pix.height), pix.samples)
        img = img.rotate(rnd.uniform(-1.4, 1.4), resample=Image.BICUBIC, expand=False, fillcolor=245)
        px = img.load()
        for _ in range(img.width * img.height // 400):  # poussières
            x, y = rnd.randrange(img.width), rnd.randrange(img.height)
            px[x, y] = rnd.choice((40, 90, 160))
        img = img.filter(ImageFilter.GaussianBlur(0.6))
        img = img.point(lambda v: min(255, int(v * 0.93 + 14)))  # papier légèrement gris
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=62)
        p = dst.new_page(width=page.rect.width, height=page.rect.height)
        p.insert_image(p.rect, stream=buf.getvalue())
    dst.save(pdf_out, deflate=True)


def degrader_photo(png_in, out, flou=0.8, qualite=80, seed=0):
    from PIL import Image, ImageFilter, ImageEnhance
    rnd = random.Random(seed)
    img = Image.open(png_in).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(flou))
    img = ImageEnhance.Brightness(img).enhance(rnd.uniform(0.92, 1.05))
    px = img.load()
    for _ in range(img.width * img.height // 60):  # bruit capteur
        x, y = rnd.randrange(img.width), rnd.randrange(img.height)
        r, g, b = px[x, y]
        d = rnd.randint(-22, 22)
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))
    if str(out).endswith(".png"):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=qualite)  # artefacts de compression d'un smartphone
        Image.open(buf).save(out, "PNG")
    else:
        img.save(out, "JPEG", quality=qualite)
