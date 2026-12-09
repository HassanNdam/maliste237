"""Image de partage (Open Graph) 1200 x 630, dans le style des visuels de lancement :
fond vert, la vraie carte des communes teintée par nombre de listes, une seule phrase, l'adresse en jaune.

Usage : python branding/src/og_image.py
  -> branding/og/og-image.svg, puis branding/og/og-image.png (rendu par Playwright + Chrome si disponible,
     sinon : node branding/src/og_render.js <node_modules contenant @resvg/resvg-js>)."""
import json, os, base64, pathlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
g = json.load(open(os.path.join(ROOT, 'assets/carte/cameroun.json'), encoding='utf-8'))

# Plus une commune a de listes, plus son vert est foncé ; une seule commune en rouge, « chez toi ».
TEINTES = {0: '#3AA184', 1: '#2B9477', 2: '#1C8569', 3: '#10765C', 4: '#086650', 5: '#086650',
           6: '#035443', 7: '#035443', 8: '#035443'}
ROUGE = 'Mbalmayo'
def teinte(c):
    if c['n'] == ROUGE:
        return '#CE1126'
    return TEINTES.get(c.get('l', 0), '#004434')

H = 668; s = H / g["h"]; W = g["w"] * s          # le sud déborde un peu en bas
mx, my = 1200 - W - 70, 6
paths = ''.join(f'<path d="{c["path"]}" fill="{teinte(c)}"/>' for c in g['communes'])
F = 'Parkinsans'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<rect width="1200" height="630" fill="#007A5E"/>
<g transform="translate({mx:.1f} {my}) scale({s:.5f})">
<g stroke="#007A5E" stroke-width="1.1" stroke-linejoin="round">{paths}</g>
<path d="{g['outline']}" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/></g>
<g font-family="{F}" font-weight="700" fill="#fff" font-size="92" letter-spacing="-3.2">
<text x="72" y="168">Qui se présente</text>
<text x="72" y="258">chez toi ?</text></g>
<text x="74" y="330" font-family="{F}" font-weight="700" font-size="28" fill="#CDEBE0" letter-spacing="-.3">Municipales et législatives du 7 février 2027</text>
<text x="72" y="556" font-family="{F}" font-weight="700" font-size="54" fill="#FCD116" letter-spacing="-1.2">maliste237.fr</text>
</svg>'''
out = pathlib.Path(ROOT, 'branding/og')
out.mkdir(parents=True, exist_ok=True)
(out / 'og-image.svg').write_text(svg, encoding='utf-8')
print('og-image.svg')

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    raise SystemExit('Playwright absent : rasteriser avec node branding/src/og_render.js')
font = base64.b64encode(pathlib.Path(ROOT, 'branding/src/Parkinsans-Bold.ttf').read_bytes()).decode()
html = (f"<!DOCTYPE html><html><head><style>@font-face{{font-family:Parkinsans;font-weight:700;"
        f"src:url(data:font/ttf;base64,{font})}}*{{margin:0}}</style></head><body>{svg}</body></html>")
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1200, 'height': 630})
    pg.set_content(html)
    pg.evaluate('document.fonts.ready')
    pg.wait_for_timeout(200)
    pg.screenshot(path=str(out / 'og-image.png'))
    b.close()
print('og-image.png')
