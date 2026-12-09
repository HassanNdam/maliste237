"""Génère le logo MaListe237 et ses déclinaisons (SVG), sans dépendre d'une police au rendu.

Idée : un repère de carte (« chez moi ») dont la tête contient une liste ;
la première ligne, la tête de liste, est en jaune.

Lancer :  python branding/src/logo.py
Sorties : branding/logo/*.svg, branding/favicon/*.svg
Le mot est tiré de Parkinsans Bold (SIL OFL), converti en contours avec fontTools.
"""
import math
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "src" / "Parkinsans-Bold.ttf"

# ---------- Couleurs ----------
INK = "#121614"
GREEN = "#007A5E"
YELLOW = "#FCD116"
WHITE = "#FFFFFF"
GREEN_D = "#2FB58E"

THEMES = {
    "couleur":        dict(ink=INK,   pin=GREEN,   head=YELLOW),
    "couleur-sombre": dict(ink=WHITE, pin=GREEN_D, head=YELLOW),
    "noir":           dict(ink=INK,   pin=INK,     head=None),
    "blanc":          dict(ink=WHITE, pin=WHITE,   head=None),
}

# ---------- Mot ----------
TEXT = "MaListe237"
TRACK = -12  # resserrement en unités de police


def wordmark_path():
    f = TTFont(str(FONT))
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    upm = f["head"].unitsPerEm
    pen = SVGPathPen(gs)
    x = 0
    for ch in TEXT:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))
        x += gs[g].width + TRACK
    bp = BoundsPen(gs)
    gs[cmap[ord("M")]].draw(bp)
    cap = bp.bounds[3]
    return pen.getCommands(), x - TRACK, cap, upm


WM_D, WM_W_U, CAP_U, UPM = wordmark_path()
WM_S = 100 / CAP_U          # échelle : capitale = 100 unités
WM_W = WM_W_U * WM_S


def wordmark(t, dx=0, dy=0, s=1):
    k = WM_S * s
    return (f'<g transform="translate({dx:.2f} {dy + 100 * s:.2f}) scale({k:.5f})">'
            f'<path d="{WM_D}" fill="{t["ink"]}"/></g>')


# ---------- Symbole (boîte 100 x 100) ----------
CX, CY, R, TIP = 50, 38, 34, 97


def pin_path():
    d = TIP - CY
    a = math.asin(R / d)                       # demi-angle au sommet
    tx = R * math.cos(a)                        # point de tangence
    ty = CY + R * math.sin(a)
    return (f"M{CX} {TIP}L{CX - tx:.2f} {ty:.2f}"
            f"A{R} {R} 0 1 1 {CX + tx:.2f} {ty:.2f}Z")


def bar(x, y, w, h):
    return f'<rect x="{x}" y="{y - h / 2}" width="{w}" height="{h}" rx="{h / 2}"/>'


def symbol(t, uid, fav=False, dx=0, dy=0, s=1):
    if fav:
        bars = [(30, 27, 40, 14), (30, 49, 28, 14)]
    else:
        bars = [(30, 23, 40, 10), (30, 38, 40, 10), (30, 53, 24, 10)]
    head, rest = bars[0], bars[1:]
    cut = "".join(bar(*b) for b in rest)
    if t["head"] is None:
        cut += bar(*head)
        top = ""
    else:
        top = f'<g fill="{t["head"]}">{bar(*head)}</g>'
    return (
        f'<g transform="translate({dx:.2f} {dy:.2f}) scale({s:.5f})">'
        f'<defs><mask id="m{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">'
        f'<rect width="100" height="100" fill="#fff"/><g fill="#000">{cut}</g></mask></defs>'
        f'<path d="{pin_path()}" fill="{t["pin"]}" mask="url(#m{uid})"/>{top}</g>'
    )


SYM_X0, SYM_X1, SYM_Y0 = CX - R, CX + R, CY - R


def svg(w, h, body, bg=None, title="MaListe237"):
    rect = f'<rect width="{w:.0f}" height="{h:.0f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" '
            f'width="{w:.0f}" height="{h:.0f}" role="img" aria-label="{title}">'
            f"<title>{title}</title>{rect}{body}</svg>\n")


def lockup_h(t, uid):
    # Le repère va du haut des capitales à sous la ligne de base (comme un jambage) :
    # le mot garde toute la hauteur, il reste lisible en petit.
    s = 124 / (TIP - SYM_Y0)
    pad = 4
    gap = 10
    sym_w = 2 * R * s
    body = symbol(t, uid, dx=pad - SYM_X0 * s, dy=pad - SYM_Y0 * s, s=s)
    body += wordmark(t, dx=pad + sym_w + gap, dy=pad)
    h = pad + 124 + pad
    return pad * 2 + sym_w + gap + WM_W, h, body


def lockup_v(t, uid):
    s = 2.2
    pad = 12
    sym_w = 2 * R * s
    w = max(WM_W, sym_w) + 2 * pad
    sym_h = (TIP - SYM_Y0) * s
    gap = 26
    body = symbol(t, uid, dx=(w - sym_w) / 2 - SYM_X0 * s, dy=pad - SYM_Y0 * s, s=s)
    body += wordmark(t, dx=(w - WM_W) / 2, dy=pad + sym_h + gap)
    return w, pad + sym_h + gap + 100 + 28 + pad, body


def wordmark_only(t):
    pad = 10
    return WM_W + 2 * pad, 100 + 28 + 2 * pad, wordmark(t, dx=pad, dy=pad)


def main():
    out = ROOT / "logo"
    out.mkdir(exist_ok=True)
    fav = ROOT / "favicon"
    fav.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        w, h, b = lockup_h(t, f"h{name}")
        (out / f"maliste237-horizontal-{name}.svg").write_text(svg(w, h, b), encoding="utf-8")
        w, h, b = lockup_v(t, f"v{name}")
        (out / f"maliste237-vertical-{name}.svg").write_text(svg(w, h, b), encoding="utf-8")
        (out / f"maliste237-symbole-{name}.svg").write_text(svg(100, 100, symbol(t, f"s{name}")), encoding="utf-8")
        w, h, b = wordmark_only(t)
        (out / f"maliste237-mot-{name}.svg").write_text(svg(w, h, b), encoding="utf-8")
    c = THEMES["couleur"]
    (fav / "favicon.svg").write_text(svg(100, 100, symbol(c, "fav", fav=True, dx=0, dy=1)), encoding="utf-8")
    (fav / "icone-appli.svg").write_text(svg(100, 100, symbol(c, "app", dx=17, dy=19, s=0.66), bg=WHITE), encoding="utf-8")
    d = dict(ink=WHITE, pin=WHITE, head=YELLOW)
    (fav / "icone-appli-sombre.svg").write_text(svg(100, 100, symbol(d, "appd", dx=17, dy=19, s=0.66), bg=GREEN), encoding="utf-8")
    print("ok, largeur du mot :", round(WM_W, 1))


if __name__ == "__main__":
    sys.exit(main())
