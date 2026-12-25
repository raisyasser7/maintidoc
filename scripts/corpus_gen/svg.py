"""Figures SVG des documents synthétiques (schémas, faces avant, chronogrammes, logigrammes)."""
from html import escape

INK, BLUE, RED, ORANGE, GREEN, GREY = "#1d2733", "#1f5fa8", "#c0392b", "#e67e22", "#27ae60", "#7f8c8d"


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" '
            f'style="max-height:100%" font-family="Arial, sans-serif">'
            '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>{body}</svg>')


def T(x, y, s, size=12, anchor="middle", color=INK, weight="normal", italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" '
            f'font-weight="{weight}"{st}>{escape(str(s))}</text>')


def R(x, y, w, h, fill="#fff", stroke=INK, sw=1.4, rx=4, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def L(x1, y1, x2, y2, color=INK, sw=1.6, arrow=True, dash=None):
    m = ' marker-end="url(#ar)"' if arrow else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{m}{d}/>'


def PL(points, color=INK, sw=1.6, arrow=True, dash=None):
    m = ' marker-end="url(#ar)"' if arrow else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    pts = " ".join(f"{x},{y}" for x, y in points)
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{sw}"{m}{d}/>'


def C(x, y, r, fill="#fff", stroke=INK, sw=1.4):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def box(x, y, w, h, lines, fill="#fff", size=12, num=None, stroke=INK):
    out = R(x, y, w, h, fill=fill, stroke=stroke)
    lines = lines if isinstance(lines, list) else [lines]
    y0 = y + h / 2 - (len(lines) - 1) * size * 0.6 + size * 0.35
    for i, l in enumerate(lines):
        out += T(x + w / 2, y0 + i * size * 1.2, l, size)
    if num is not None:
        out += C(x, y, 11, fill=BLUE, stroke=BLUE) + T(x, y + 4, num, 11, color="#fff", weight="bold")
    return out


def legend(x, y, items, size=11, cols=1, colw=300):
    out = ""
    per = (len(items) + cols - 1) // cols
    for i, (n, label) in enumerate(items):
        cx, cy = x + (i // per) * colw, y + (i % per) * (size + 8)
        out += C(cx, cy - 4, 9, fill=BLUE, stroke=BLUE) + T(cx, cy, n, 10, color="#fff", weight="bold")
        out += T(cx + 16, cy, label, size, anchor="start")
    return out


# --------------------------------------------------------------------- régulateurs
def panel_fnr300(display="2.1", leds=None, blink=(), eq="CF-01", scale=1.0, plate=True):
    """Face avant FrigoNord FN-R300 : afficheur 7 segments rouge et 4 voyants."""
    leds = leds or {}
    names = [("COMP", GREEN), ("FAN", GREEN), ("DEF", ORANGE), ("ALARM", RED)]
    b = R(10, 10, 440, 230, fill="#2b2f33", stroke="#111", rx=14)
    b += T(40, 40, "FrigoNord", 16, anchor="start", color="#dfe6ee", weight="bold")
    b += T(420, 40, "FN-R300", 13, anchor="end", color="#aab4be")
    b += R(40, 55, 250, 100, fill="#120404", stroke="#000", rx=6)
    b += (f'<text x="165" y="135" font-size="78" text-anchor="middle" fill="#ff2a1a" '
          f'font-family="Consolas, monospace" font-weight="bold" letter-spacing="6">{escape(display)}</text>')
    for i, (n, col) in enumerate(names):
        y = 68 + i * 24
        on = leds.get(n, False)
        fill = col if on else "#3d4246"
        b += C(320, y, 7, fill=fill, stroke="#111")
        if on and n in blink:
            b += C(320, y, 11, fill="none", stroke=col, sw=1.5)
        b += T(338, y + 4, n, 12, anchor="start", color="#dfe6ee")
    for i, k in enumerate(["SET", "▲", "▼", "DEF"]):
        b += R(40 + i * 70, 175, 56, 40, fill="#4a5056", stroke="#111", rx=8) + T(68 + i * 70, 201, k, 14, color="#eef")
    b += T(330, 200, "ESC = SET 3 s", 10, anchor="start", color="#aab4be")
    h = 250
    if plate:
        b += R(120, 255, 220, 34, fill="#d9dde1", stroke="#555", rx=2)
        b += T(230, 277, f"Équipement : {eq}", 14, weight="bold")
        h = 300
    return svg(460, h, b)


def panel_amc500(line1="CTA-01   RUN", line2="TS 18.2 C", leds=None, blink=(), eq="CTA-01", plate=True):
    """Face avant AéroMaroc AM-C500 : écran LCD 2 lignes et 4 voyants."""
    leds = leds or {}
    names = [("RUN", GREEN), ("FILTRE", ORANGE), ("ANTIGIVRE", ORANGE), ("ALARM", RED)]
    b = R(10, 10, 460, 230, fill="#e9edf0", stroke="#5b6670", rx=12)
    b += T(36, 40, "AéroMaroc", 16, anchor="start", color="#0f6e74", weight="bold")
    b += T(444, 40, "AM-C500", 13, anchor="end", color="#5b6670")
    b += R(36, 55, 280, 90, fill="#cfe8d8", stroke="#3c4a3f", rx=4)
    for i, l in enumerate([line1, line2]):
        b += (f'<text x="50" y="{92 + i * 36}" font-size="26" fill="#14261a" font-family="Consolas, monospace">'
              f'{escape(l)}</text>')
    for i, (n, col) in enumerate(names):
        y = 66 + i * 24
        on = leds.get(n, False)
        b += C(336, y, 7, fill=col if on else "#b8c0c6", stroke="#5b6670")
        if on and n in blink:
            b += C(336, y, 11, fill="none", stroke=col, sw=1.5)
        b += T(352, y + 4, n, 12, anchor="start")
    for i, k in enumerate(["ESC", "▲", "▼", "OK"]):
        b += R(36 + i * 72, 170, 58, 40, fill="#fff", stroke="#5b6670", rx=8) + T(65 + i * 72, 196, k, 14)
    h = 250
    if plate:
        b += R(130, 255, 220, 34, fill="#c9ced3", stroke="#555", rx=2)
        b += T(240, 277, f"Équipement : {eq}", 14, weight="bold")
        h = 300
    return svg(480, h, b)


# --------------------------------------------------------------------- froid
def circuit_frigo(eq, big=False):
    """Schéma frigorifique simplifié avec repères numérotés."""
    neg = eq == "CF-02"
    hp, bp = ("25", "0,3") if neg else ("16", "0,5")
    evap = "EVN-3V (3 ventil.)" if neg else "EVP-2V (2 ventil.)"
    fl = "R452A" if neg else "R134a"
    b = R(20, 20, 300, 330, fill="#f6f9fc", stroke=GREY, dash="6 4") + T(170, 42, "Groupe de condensation (extérieur)", 12, color=GREY)
    b += R(430, 20, 300, 330, fill="#eef6fb", stroke=GREY, dash="6 4") + T(580, 42, f"Chambre froide {eq}", 12, color=GREY)
    b += box(60, 270, 120, 50, ["Compresseur"], num=1)
    b += box(60, 70, 220, 50, ["Condenseur à air"], num=3)
    b += box(230, 150, 70, 40, ["Réservoir"], num=4, size=11)
    b += box(230, 215, 70, 40, ["Filtre", "déshydr."], num=5, size=10)
    b += box(200, 270, 80, 26, ["HP " + hp + " bar"], num=2, size=10)
    b += box(200, 300, 80, 26, ["BP " + bp + " bar"], num=12, size=10)
    b += box(340, 150, 70, 36, ["Voyant liq."], num=6, size=10)
    b += box(340, 210, 70, 36, ["Électrov."], num=7, size=10)
    b += box(470, 210, 90, 40, ["Détendeur", "thermostat."], num=8, size=10)
    b += box(470, 70, 220, 60, ["Évaporateur " + evap], num=9)
    if neg:
        b += box(600, 140, 120, 34, ["Résistances", "dégivrage 3x1,2 kW"], num=13, size=9)
    b += box(600, 270, 110, 36, ["S1 ambiance"], num=10, size=11)
    b += box(470, 270, 110, 36, ["S2 évaporateur"], num=11, size=11)
    b += PL([(120, 270), (120, 120)])            # refoulement
    b += PL([(265, 120), (265, 150)])
    b += PL([(265, 190), (265, 215)])
    b += PL([(300, 235), (330, 235), (330, 168), (340, 168)])
    b += PL([(375, 186), (375, 210)])
    b += PL([(410, 228), (470, 228)])
    b += PL([(515, 210), (515, 130)])
    b += PL([(690, 100), (740, 100), (740, 370), (100, 370), (100, 320)])  # aspiration
    b += T(420, 388, f"Fluide {fl} - aspiration (retour compresseur)", 11, color=GREY)
    b += PL([(575, 270), (575, 130)], arrow=False, dash="3 3", color=GREY)  # S2 : passe à droite du détendeur
    return svg(760, 400, b)


def vue_ensemble_cf(eq):
    neg = eq == "CF-02"
    b = R(260, 40, 420, 260, fill="#eef6fb") + T(470, 65, f"Enceinte {'CFN-20 (20 m³, 150 mm)' if neg else 'CFP-30 (30 m³, 100 mm)'}", 13, weight="bold")
    b += box(470, 85, 180, 50, ["Évaporateur", "EVN-3V" if neg else "EVP-2V"], fill="#fff", num=2)
    b += box(290, 220, 90, 60, ["Porte", "+ contact"], num=4)
    if neg:
        b += box(400, 230, 120, 40, ["Bouton appel", "homme enfermé"], num=6, size=10)
    b += box(30, 150, 170, 70, ["Groupe de condensation", "GC-N60" if neg else "GC-P35"], num=1)
    b += box(30, 40, 170, 60, ["Régulateur", "FN-R300"], num=3)
    b += box(560, 230, 100, 40, ["Sonde S1"], num=5, size=11)
    b += PL([(200, 185), (260, 185), (470, 135)], dash="5 3") + T(230, 178, "liaisons", 10, color=GREY)
    b += PL([(200, 70), (290, 230)], dash="2 3", color=GREY, arrow=False)
    return svg(700, 320, b)


def chrono_degivrage(fin, duree, egouttage=3, reprise=-5):
    """Chronogramme d'un dégivrage électrique."""
    y = lambda v: 150 - v * 4.4  # -25 °C -> 260 (axe), +15 °C -> 84
    b = L(80, 262, 720, 262) + L(80, 262, 80, 30)
    b += T(720, 280, "temps", 11, anchor="end") + T(86, 30, "S2 (°C)", 11, anchor="start")
    for v in sorted({fin, 0, reprise, -20}):
        b += L(76, y(v), 720, y(v), color="#ddd", arrow=False) + T(72, y(v) + 4, f"{v:+d}", 10, anchor="end")
    pts = [(80, y(-22)), (180, y(-22)), (300, y(-5)), (400, y(fin)), (470, y(fin)), (560, y(reprise)), (720, y(-22))]
    b += PL(pts, color=BLUE, sw=2.4, arrow=False)
    b += R(180, 292, 220, 20, fill="#fde2c4", stroke=ORANGE, rx=2) + T(290, 306, f"Résistances ON (max {duree} min)", 10)
    b += R(400, 292, 70, 20, fill="#e4e8ec", stroke=GREY, rx=2) + T(435, 306, f"Égout. {egouttage} min", 9)
    b += R(560, 318, 160, 20, fill="#d9f2e3", stroke=GREEN, rx=2) + T(640, 332, f"Ventil. ON si S2 <= {reprise} °C", 10)
    b += R(80, 318, 100, 20, fill="#d9f2e3", stroke=GREEN, rx=2) + T(130, 332, "Froid + ventil.", 10)
    b += L(400, y(fin) - 30, 400, y(fin) - 4, color=RED) + T(400, y(fin) - 36, f"Fin : S2 = {fin:+d} °C", 11, color=RED, weight="bold")
    return svg(740, 350, b)


def plan_homme_enferme():
    b = R(60, 30, 460, 260, fill="#eef6fb") + T(290, 55, "Chambre froide CF-02 (vue de dessus)", 12, color=GREY)
    b += R(60, 230, 18, 60, fill="#fff") + T(110, 318, "Porte isotherme", 11)
    b += C(100, 210, 12, fill=RED, stroke=RED) + T(120, 214, "Bouton d'appel (h = 1,0 m)", 11, anchor="start")
    b += R(82, 245, 16, 24, fill="#f1c40f", stroke=INK, rx=2) + T(120, 262, "Poignée de secours intérieure", 11, anchor="start")
    b += R(380, 50, 120, 40, fill="#fff") + T(440, 75, "Évaporateur", 11)
    b += box(560, 170, 140, 60, ["Régulateur FN-R300", "alarme Ho + buzzer"], size=11)
    b += PL([(100, 198), (100, 150), (330, 150), (330, 200), (560, 200)], dash="4 3")
    return svg(720, 330, b)


def evaporateur_givre():
    b = R(80, 40, 520, 160, fill="#f4f8fb")
    for i in range(26):
        x = 100 + i * 19
        b += L(x, 55, x, 185, color="#8aa", sw=2, arrow=False)
    b += f'<path d="M90,60 Q200,30 330,62 T590,58 L590,120 Q460,140 330,118 T90,124 Z" fill="#dbeefa" stroke="#9cc" opacity="0.9"/>'
    for i in range(3):
        b += C(200 + i * 160, 220, 26, fill="#fff") + T(200 + i * 160, 225, "V" + str(i + 1), 11)
    b += T(340, 270, "Givre épais sur la moitié supérieure des ailettes : dégivrage insuffisant ou sonde S2 mal placée", 11, color=RED)
    return svg(680, 290, b)


def bornier(bornes, titre):
    w = 60 * len(bornes) + 40
    b = R(20, 40, w - 40, 60, fill="#f2f4f7") + T(w / 2, 28, titre, 12, weight="bold")
    for i, (n, lab) in enumerate(bornes):
        x = 30 + i * 60
        b += R(x, 50, 40, 40, fill="#fff") + C(x + 20, 70, 8, fill="#bbb")
        b += T(x + 20, 115, str(n), 11, weight="bold")
        b += f'<text transform="translate({x + 24},130) rotate(55)" font-size="10" fill="{INK}">{escape(lab)}</text>'
    return svg(w, 230, b)


def condenseur():
    b = R(80, 40, 360, 200, fill="#f6f6f6")
    for i in range(30):
        b += L(95 + i * 11, 50, 95 + i * 11, 230, color="#aaa", sw=1.2, arrow=False)
    b += C(560, 140, 70, fill="#fff") + T(560, 145, "Ventilateur", 12)
    b += PL([(470, 140), (450, 140)])
    for yy in (80, 140, 200):
        b += L(20, yy, 75, yy, color=BLUE, sw=2.5)
    b += T(40, 270, "Nettoyage : de l'intérieur vers l'extérieur, sens inverse de l'air", 12, anchor="start", color=BLUE)
    b += T(260, 30, "Zone d'ailettes (ne pas déformer)", 11)
    return svg(680, 290, b)


def logigramme(etapes, w=620):
    """Logigramme vertical : liste de (texte, type) avec type 'box' ou 'q' (question oui/non)."""
    y, b = 20, ""
    for i, (txt, kind) in enumerate(etapes):
        lines = txt.split("\n")
        h = 26 + 16 * len(lines)
        if kind == "q":
            b += (f'<polygon points="{w/2},{y} {w/2+190},{y+h/2} {w/2},{y+h} {w/2-190},{y+h/2}" fill="#fff8e6" stroke="{ORANGE}" stroke-width="1.4"/>')
            for j, l in enumerate(lines):
                b += T(w / 2, y + h / 2 - (len(lines) - 1) * 8 + 4 + j * 16, l, 11)
            b += T(w / 2 + 200, y + h / 2 + 4, "non →", 10, anchor="start", color=GREY)
        else:
            fill = "#fdecea" if kind == "stop" else "#fff"
            b += box(w / 2 - 190, y, 380, h, lines, fill=fill, size=11)
        y += h
        if i < len(etapes) - 1:
            b += L(w / 2, y, w / 2, y + 18)
            if kind == "q":
                b += T(w / 2 + 8, y + 13, "oui", 10, anchor="start", color=GREY)
            y += 18
    return svg(w, y + 10, b)


def schema_unifilaire(titre, branches, rails=("L", "N")):
    """Schéma électrique simplifié en échelle : branches = [(repère, [éléments...], charge)], rails = (gauche, droite)."""
    n = len(branches)
    h = 70 + n * 52
    b = T(380, 22, titre, 13, weight="bold") + L(40, 40, 40, h - 20, arrow=False, sw=2.4) + L(720, 40, 720, h - 20, arrow=False, sw=2.4)
    b += T(40, 36, rails[0], 10) + T(720, 36, rails[1], 10)
    for i, (rep, elems, charge) in enumerate(branches):
        y = 70 + i * 52
        b += L(40, y, 720, y, arrow=False, sw=1.2) + T(52, y - 6, rep, 10, anchor="start", color=BLUE, weight="bold")
        x = 120
        for e in elems:
            b += R(x, y - 13, 110, 26, fill="#fff") + T(x + 55, y + 4, e, 10)
            x += 130
        b += R(590, y - 15, 110, 30, fill="#eef6fb") + T(645, y + 4, charge, 10, weight="bold")
    return svg(760, h, b)


# --------------------------------------------------------------------- CTA
def cta(eq, detail=False):
    """Coupe schématique d'une CTA (simple ou double flux)."""
    double = eq == "CTA-02"
    secs = [("Registre", "AN + FdC"), ("Filtre", "F7" if double else "G4 + F7"), ("Batterie", "chaude 60/40"),
            ("Batterie", "froide 7/12"), ("Ventil.", "EC soufflage")]
    if double:
        secs.insert(2, ("Récup.", "plaques"))
    x0, y0, w = 120, 70, 95
    b = T(40, y0 + 45, "Air neuf", 11, anchor="end") + T(40, y0 + 60, "(TAN)", 10, anchor="end", color=GREY)
    for i, (a, c) in enumerate(secs):
        x = x0 + i * (w + 8)
        b += box(x, y0, w, 90, [a, c], fill="#eef6fb" if a != "Récup." else "#fff3e0", size=11, num=i + 1)
    xe = x0 + len(secs) * (w + 8)
    b += L(x0 - 50, y0 + 105, xe + 40, y0 + 105, color=BLUE, sw=2.2) + T(xe + 45, y0 + 109, "Soufflage (TS)", 11, anchor="start")
    if double:
        y1 = 240
        rx = x0 + 2 * (w + 8)
        b += box(x0 + 3 * (w + 8), y1, w, 70, ["Ventil.", "EC reprise"], fill="#eef6fb", size=11, num=7)
        b += box(x0 + 4 * (w + 8), y1, w, 70, ["Filtre", "M5"], fill="#eef6fb", size=11, num=8)
        b += box(rx, y1, w, 70, ["Récup.", "(2e flux)"], fill="#fff3e0", size=11)
        b += L(xe + 40, y1 + 85, x0 - 50, y1 + 85, color=ORANGE, sw=2.2)
        b += T(xe + 45, y1 + 89, "Reprise (TR)", 11, anchor="start") + T(x0 - 54, y1 + 89, "Rejet (TE)", 11, anchor="end")
        b += box(rx + 8, 180, w - 16, 34, ["Bypass"], fill="#fff", size=10, num=9)
        b += L(rx + w / 2, y0 + 90, rx + w / 2, y1, color=GREY, dash="4 3", arrow=False)
    if detail:
        yb = 360 if double else 220
        b += T(x0, yb, "Organes de sécurité et de mesure :", 12, anchor="start", weight="bold")
        items = ["Pressostat ΔP filtre(s)", "Thermostat antigel 5 °C (aval batterie chaude)",
                 "Pressostat débit ventilateur (50 Pa)", "Fin de course registre (90 s)", "Contact DAD (code FS)"]
        if double:
            items += ["Sonde TE air rejeté (antigivre < +1 °C)"]
        for i, it in enumerate(items):
            b += T(x0 + 10, yb + 20 + i * 17, "• " + it, 11, anchor="start")
        h = yb + 30 + len(items) * 17
    else:
        h = 400 if double else 220
    return svg(960, h, b)


def recuperateur():
    b = R(250, 40, 220, 220, fill="#fff3e0", stroke=ORANGE)
    for i in range(1, 10):
        b += L(250 + i * 22, 40, 250, 40 + i * 22, color="#e0b070", sw=1, arrow=False)
        b += L(470, 40 + i * 22, 250 + i * 22, 260, color="#e0b070", sw=1, arrow=False)
    b += L(60, 110, 245, 110, color=BLUE, sw=2.4) + T(60, 100, "Air neuf (froid)", 11, anchor="start", color=BLUE)
    b += L(475, 110, 680, 110, color=BLUE, sw=2.4) + T(680, 100, "Air neuf préchauffé", 11, anchor="end", color=BLUE)
    b += L(680, 200, 475, 200, color=ORANGE, sw=2.4) + T(680, 225, "Air repris (TR)", 11, anchor="end", color=ORANGE)
    b += L(245, 200, 60, 200, color=ORANGE, sw=2.4) + T(60, 225, "Air rejeté (TE)", 11, anchor="start", color=ORANGE)
    b += T(360, 285, "Échangeur à plaques contre-courant - efficacité nominale 80 %", 12)
    return svg(740, 300, b)


def courbe_bypass():
    b = L(80, 240, 640, 240) + L(80, 240, 80, 30)
    b += T(640, 262, "TE (°C)", 11, anchor="end") + T(80, 22, "Ouverture bypass (%)", 11)
    xs = lambda t: 80 + (t + 6) * 40
    for t in (-5, -3, -1, 1, 3, 5, 7):
        b += T(xs(t), 258, f"{t:+d}", 10)
    for v in (0, 50, 100):
        b += T(72, 240 - v * 1.8 + 4, str(v), 10, anchor="end")
    b += PL([(xs(-6), 60), (xs(-3), 60), (xs(1), 240), (xs(7.5), 240)], color=ORANGE, sw=2.4, arrow=False)
    b += L(xs(1), 40, xs(1), 240, color=RED, dash="4 3", arrow=False) + T(xs(1) + 6, 50, "Seuil TE = +1 °C : dEF actif", 11, anchor="start", color=RED)
    return svg(680, 280, b)


def batterie_vanne(chaude=True):
    nom = "Batterie chaude 60/40 °C" if chaude else "Batterie froide 7/12 °C"
    b = R(260, 40, 160, 200, fill="#fdecea" if chaude else "#e8f1fb") + T(340, 30, nom, 12, weight="bold")
    for i in range(8):
        b += L(270, 60 + i * 22, 410, 60 + i * 22, color="#c88" if chaude else "#89b", arrow=False)
    b += box(60, 120, 120, 60, ["Vanne 3 voies", "+ servomoteur"], num=1)
    b += PL([(180, 140), (260, 140)]) + PL([(260, 200), (180, 200), (180, 180)])
    b += L(120, 260, 120, 180) + T(120, 280, "Départ eau", 11)
    b += box(460, 110, 150, 40, ["Thermostat antigel", "5 °C (aval)"], size=10, num=2)
    b += L(420, 130, 460, 130, arrow=False, dash="3 3")
    return svg(640, 300, b)


def filtre_montage():
    b = R(150, 40, 60, 220, fill="#f2f4f7") + R(330, 40, 60, 220, fill="#f2f4f7")
    for x in (150, 330):
        for i in range(10):
            b += PL([(x + 5, 45 + i * 21), (x + 55, 55 + i * 21), (x + 5, 65 + i * 21)], color=GREY, arrow=False, sw=1)
    b += L(30, 150, 140, 150, color=BLUE, sw=2.6) + T(30, 140, "Sens de l'air", 11, anchor="start", color=BLUE)
    b += L(220, 150, 320, 150, color=BLUE, sw=2.6) + L(400, 150, 500, 150, color=BLUE, sw=2.6)
    b += T(180, 280, "Préfiltre G4", 11) + T(360, 280, "Filtre F7", 11)
    b += T(520, 90, "Flèche du cadre filtrant", 11, anchor="start") + T(520, 106, "= sens de l'air", 11, anchor="start")
    b += T(520, 130, "Joint côté aval", 11, anchor="start")
    return svg(720, 300, b)


def prise_pression():
    b = C(300, 150, 90, fill="#fff") + T(300, 155, "Ventilateur EC", 12)
    b += R(60, 120, 90, 60, fill="#f2f4f7") + T(105, 155, "Aspiration", 11)
    b += L(150, 150, 210, 150, color=BLUE, sw=2.4)
    b += box(470, 60, 150, 50, ["Pressostat débit", "seuil 50 Pa / 60 s"], size=11, num=1)
    b += PL([(105, 120), (105, 85), (470, 85)], arrow=False, dash="4 3") + T(260, 78, "prise (-)", 10, color=GREY)
    b += PL([(360, 90), (360, 100), (470, 100)], arrow=False, dash="4 3") + T(400, 118, "prise (+)", 10, color=GREY)
    b += T(330, 280, "Vérifier : tubes non pincés, non débranchés, sans condensation", 11, color=RED)
    return svg(660, 300, b)


def photo_scene(panel_svg, wall="#cfd5da", angle=-2.5, glare=False, title="", plein_cadre=False):
    """Page HTML qui simule une photo d'afficheur prise sur site (rendue puis dégradée)."""
    if plein_cadre:
        return (f'<html><body style="margin:0;width:1000px;height:750px;overflow:hidden;">'
                f'<div style="transform:rotate({angle}deg) scale(1.06);transform-origin:center;">{panel_svg}</div>'
                '<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 40% 30%,rgba(255,255,255,.1),rgba(0,0,0,.35));"></div>'
                '</body></html>')
    g = ('<div style="position:absolute;left:38%;top:18%;width:340px;height:200px;border-radius:50%;'
         'background:radial-gradient(rgba(255,255,255,.95),rgba(255,255,255,0));"></div>') if glare else ""
    return f"""<html><body style="margin:0;width:1000px;height:750px;overflow:hidden;
background:linear-gradient(160deg,{wall},#8f979e);">
<div style="position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(0,0,0,.03) 0 3px,transparent 3px 9px);"></div>
<div style="position:absolute;left:170px;top:120px;width:640px;transform:rotate({angle}deg);
box-shadow:12px 16px 30px rgba(0,0,0,.45);">{panel_svg}</div>{g}
<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:radial-gradient(ellipse at 30% 20%,rgba(255,255,255,.15),rgba(0,0,0,.35));"></div>
</body></html>"""


def evaporateur_scene():
    """Illustration plein cadre : évaporateur plafonnier givré dans une chambre froide (vue de face)."""
    import random
    rnd = random.Random(7)
    b = '<rect x="0" y="0" width="1000" height="750" fill="#e9eef2"/>'
    for x in range(0, 1000, 125):  # panneaux isothermes
        b += f'<rect x="{x}" y="0" width="123" height="750" fill="#f1f4f6" stroke="#cfd7de" stroke-width="2"/>'
    b += '<rect x="0" y="0" width="1000" height="70" fill="#dfe5ea"/>'
    b += '<rect x="120" y="70" width="760" height="300" rx="8" fill="#b9c2c9" stroke="#8d979f" stroke-width="3"/>'
    for i in range(3):  # ventilateurs avec grilles
        cx = 250 + i * 250
        b += f'<circle cx="{cx}" cy="230" r="105" fill="#59636b" stroke="#3c444a" stroke-width="4"/>'
        for r in (95, 75, 55, 35):
            b += f'<circle cx="{cx}" cy="230" r="{r}" fill="none" stroke="#9aa4ab" stroke-width="2"/>'
        b += f'<line x1="{cx-100}" y1="230" x2="{cx+100}" y2="230" stroke="#9aa4ab" stroke-width="2"/>'
        b += f'<line x1="{cx}" y1="130" x2="{cx}" y2="330" stroke="#9aa4ab" stroke-width="2"/>'
    for _ in range(260):  # givre : amas blancs plus denses en partie haute
        x, y = rnd.uniform(125, 875), rnd.triangular(75, 300, 90)
        r = rnd.uniform(6, 22)
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="#ffffff" opacity="{rnd.uniform(.45, .9):.2f}"/>'
    for _ in range(40):  # stalactites de glace sous la batterie
        x = rnd.uniform(140, 860)
        h = rnd.uniform(10, 45)
        b += f'<polygon points="{x-5:.0f},370 {x+5:.0f},370 {x:.0f},{370+h:.0f}" fill="#f4fbff" stroke="#cde3ef"/>'
    b += '<rect x="100" y="372" width="800" height="22" rx="4" fill="#a7b1b8"/>'  # bac
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 750" width="1000" height="750">{b}</svg>'
