"""Assemble la maquette des résultats : gabarit + carte réelle des communes + logo.

python maquettes/src/construire.py  ->  maquettes/maliste237-resultats-prototype.html
"""
import json, re, urllib.parse
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
SRC = Path(__file__).resolve().parent

carte = json.loads((RACINE / 'assets/carte/cameroun.json').read_text(encoding='utf-8'))
muni = json.loads((RACINE / 'data/municipales-2027.json').read_text(encoding='utf-8'))
sieges = {(x['region'], x['commune'].upper()): x['sieges'] for x in muni}

def bbox(paths):
    xs, ys = [], []
    for p in paths:
        n = list(map(float, re.findall(r'-?\d+(?:\.\d+)?', p)))
        xs += n[0::2]; ys += n[1::2]
    return [min(xs), min(ys), max(xs), max(ys)]

communes = []
for c in carte['communes']:
    s = sieges.get((c['r'], c['n'].upper()), 25)
    communes.append([c['n'], c['r'], c['d'], int(c['l']), s, int(float(c['x'])), int(float(c['y'])), c['path']])

par_region = {}
for c in carte['communes']:
    par_region.setdefault(c['r'], []).append(c['path'])

data = {
    'communes': communes,
    'regions': [[r['id'], r['path']] for r in carte['regions']],
    'depts': [[d['id'], d['r'], d['path']] for d in carte['depts']],
    'bbox': {r: bbox(p) for r, p in par_region.items()},
    'outline': carte['outline'],
}

logo = (RACINE / 'branding/logo/maliste237-horizontal-couleur.svg').read_text(encoding='utf-8')
logo = logo.replace('#121614', 'currentColor').replace('width="902" height="132" ', '')
fav = (RACINE / 'branding/favicon/favicon.svg').read_text(encoding='utf-8')
fav_uri = 'data:image/svg+xml,' + urllib.parse.quote(fav)

html = (SRC / 'resultats.gabarit.html').read_text(encoding='utf-8')
html = (html.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
            .replace('__LOGO__', logo.replace('`', ''))
            .replace('__FAVICON__', fav_uri))
sortie = RACINE / 'maquettes/maliste237-resultats-prototype.html'
sortie.write_text(html, encoding='utf-8')
print(sortie, round(len(html.encode('utf-8')) / 1024), 'Ko')
