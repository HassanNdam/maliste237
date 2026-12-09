"""Image de partage (Open Graph) 1200 x 630 : logo, accroche bilingue, chiffres, carte des communes.
Usage : python branding/src/og_image.py  -> branding/og/og-image.svg (à rasteriser en PNG avec resvg)."""
import json, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
g = json.load(open(os.path.join(ROOT, 'assets/carte/cameroun.json'), encoding='utf-8'))
m = json.load(open(os.path.join(ROOT, 'data/municipales-2027.json'), encoding='utf-8'))
lg = json.load(open(os.path.join(ROOT, 'data/legislatives-2027.json'), encoding='utf-8'))
logo = open(os.path.join(ROOT, 'branding/logo/maliste237-horizontal-couleur.svg'), encoding='utf-8').read()
logo = re.sub(r'<title>.*?</title>', '', logo)
logo = logo.replace('<svg ', '<svg x="72" y="70" width="420" height="61.5" ', 1)
logo = re.sub(r' width="902" height="132"', '', logo)

shades = ['#e4e9e6', '#d9cf9c', '#9fd0bd', '#5fb196', '#2a8c6e', '#006b52', '#003f30']
def lvl(l): return 0 if l == 0 else 1 if l == 1 else 2 if l == 2 else 3 if l == 3 else 4 if l <= 5 else 5 if l <= 8 else 6
H = 560; s = H / g['h']; W = g['w'] * s
mx, my = 1200 - W - 70, 35
paths = ''.join(f'<path d="{c["path"]}" fill="{shades[lvl(c["l"])]}"/>' for c in g['communes'])
regs = ''.join(f'<path d="{r["path"]}"/>' for r in g['regions'])
F = 'Parkinsans'
nm, nl = len(m), len(lg)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<rect width="1200" height="630" fill="#fff"/>
<rect x="0" y="0" width="1200" height="12" fill="#007A5E"/>
<rect x="400" y="0" width="400" height="12" fill="#CE1126"/>
<rect x="800" y="0" width="400" height="12" fill="#FCD116"/>
{logo}
<text x="72" y="222" font-family="{F}" font-weight="700" font-size="58" fill="#121614" letter-spacing="-1.5">Toutes les listes</text>
<text x="72" y="290" font-family="{F}" font-weight="700" font-size="58" fill="#121614" letter-spacing="-1.5">du 7 février 2027</text>
<text x="72" y="340" font-family="{F}" font-weight="700" font-size="25" fill="#56605B">Municipales et législatives · Cameroun</text>
<text x="72" y="374" font-family="{F}" font-weight="700" font-size="21" fill="#8A948F">Municipal &amp; legislative elections</text>
<g font-family="{F}" font-weight="700">
<rect x="72" y="420" width="190" height="96" rx="14" fill="#F4F7F5"/><text x="92" y="468" font-size="38" fill="#007A5E">{nm}</text><text x="92" y="497" font-size="16" fill="#56605B">listes municipales</text>
<rect x="276" y="420" width="190" height="96" rx="14" fill="#F4F7F5"/><text x="296" y="468" font-size="38" fill="#007A5E">{nl}</text><text x="296" y="497" font-size="16" fill="#56605B">listes législatives</text>
<rect x="480" y="420" width="150" height="96" rx="14" fill="#F4F7F5"/><text x="500" y="468" font-size="38" fill="#007A5E">360</text><text x="500" y="497" font-size="16" fill="#56605B">communes</text>
</g>
<text x="72" y="572" font-family="{F}" font-weight="700" font-size="17" fill="#8A948F">Site indépendant · Source : résolutions ELECAM du 8 décembre 2026</text>
<g transform="translate({mx:.1f} {my}) scale({s:.5f})"><g stroke="#fff" stroke-width="1.4">{paths}</g><g fill="none" stroke="#121614" stroke-width="3" stroke-linejoin="round">{regs}</g></g>
</svg>'''
os.makedirs(os.path.join(ROOT, 'branding/og'), exist_ok=True)
open(os.path.join(ROOT, 'branding/og/og-image.svg'), 'w', encoding='utf-8').write(svg)
print('ok', len(svg))
