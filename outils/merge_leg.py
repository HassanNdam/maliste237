import json, glob, collections, sys
import os
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'sources', 'legislatives-transcription') + os.sep
rows = []
for f in sorted(glob.glob(S + 'lot-*.json')):
    rows += json.load(open(f, encoding='utf-8'))['lignes']
# fichier -> page imprimée (feuillets mélangés dans le PDF)
printed = {36: 39, 37: 40, 38: 41, 39: 42, 40: 36, 41: 37, 42: 38}
for i, r in enumerate(rows):
    r['_o'] = i
    r['imprimee'] = printed.get(r['page'], r['page'])
rows.sort(key=lambda r: (r['imprimee'], r['_o']))
keys = ['region', 'departement', 'departement_sieges', 'circonscription', 'circ_sieges', 'parti']
prev = {}; page=None; top={}
for r in rows:
    if r['imprimee']!=page:
        page=r['imprimee']; top={k:True for k in keys}
    for k in keys:
        if r.get(k) not in (None,''):
            top[k]=False
    if top['circonscription'] or top['departement']:
        for k in keys:
            if r.get(k) in (None,''): r[k]=prev.get(k)
    else:
        if top['parti'] and r.get('parti') in (None,''): r['parti']=prev.get('parti')
        if r.get('region') in (None,''): r['region']=prev.get('region')
        if r.get('circonscription')==prev.get('circonscription') and r.get('circ_sieges') is None: r['circ_sieges']=prev.get('circ_sieges')
        if r.get('departement')==prev.get('departement') and r.get('departement_sieges') is None: r['departement_sieges']=prev.get('departement_sieges')
    prev={k:r.get(k) for k in keys}
    # circ change => nouvelles valeurs
norm = lambda s: (s or '').strip()
lists = []
for r in rows:
    r['region'] = norm(r['region']).upper().replace('EXTREME', 'EXTRÊME').replace(' ', '')
    r['parti'] = norm(r['parti'])
    last = lists[-1] if lists else None
    if last and last['circonscription'] == r['circonscription'] and last['parti'] == r['parti'] and r['rang'] != 1:
        last['candidats'].append({'t': r['titulaire'], 's': r['suppleant']})
        if r['page'] not in last['pages']: last['pages'].append(r['imprimee'])
    else:
        lists.append({'region': r['region'], 'departement': norm(r['departement']), 'circonscription': norm(r['circonscription']),
                      'sieges': r['circ_sieges'] or r['departement_sieges'], 'parti': r['parti'],
                      'candidats': [{'t': r['titulaire'], 's': r['suppleant']}], 'pages': [r['imprimee']]})
# Une liste réimprimée telle quelle en haut de la page suivante n'en fait qu'une
# (ANDP, Mayo-Danay-Est, pages 21 et 22 de la résolution).
uniques = []
for l in lists:
    p = uniques[-1] if uniques else None
    if p and (p['circonscription'], p['parti'], p['candidats']) == (l['circonscription'], l['parti'], l['candidats']):
        p['pages'] += [x for x in l['pages'] if x not in p['pages']]
    else:
        uniques.append(l)
lists = uniques
print('lignes', len(rows), 'listes', len(lists))
print('régions', collections.Counter(l['region'] for l in lists))
circ = {}
for l in lists:
    circ.setdefault((l['region'], l['circonscription']), set()).add(l['sieges'])
print('circonscriptions', len(circ), 'sièges', sum(max(s or 0 for s in v) for v in circ.values()))
bad = [(k, v) for k, v in circ.items() if len(v) > 1]
print('sièges incohérents', bad)
mism = [l for l in lists if len(l['candidats']) != l['sieges']]
print('listes taille != sièges', len(mism))
for l in mism[:40]:
    print('  ', l['region'], '|', l['circonscription'], '|', l['parti'], len(l['candidats']), '/', l['sieges'], l['pages'])
print('partis', len(set(l['parti'] for l in lists)))
print(sorted(collections.Counter(l['parti'] for l in lists).items(), key=lambda x: -x[1]))
json.dump(lists, open(S + 'legislatives.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
