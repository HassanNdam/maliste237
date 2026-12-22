"""Retire des données les listes écartées ou retirées après la publication d'ELECAM.

Lit data/sources/recours-2027.json (une entrée par liste, avec la décision, sa date et
ses sources) et supprime chaque liste concernée de data/legislatives-2027.json ou de
data/municipales-2027.json. Une liste est reconnue par sa circonscription (ou sa
commune), son parti et sa tête de liste : il faut une correspondance exacte et unique,
sinon le script s'arrête sans rien écrire.

Le script peut être relancé sans risque : une liste déjà retirée est signalée et
ignorée. À relancer après toute reconstruction des données (merge_leg.py, parse_muni.py).

    python outils/appliquer_recours.py             # applique
    python outils/appliquer_recours.py --verifier  # affiche sans écrire
"""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RACINE, 'data')
DECISIONS = os.path.join(DATA, 'sources', 'recours-2027.json')

# Même mise en forme que les fichiers d'origine, pour que le diff ne montre que les retraits.
FICHIERS = {
    'legislatives': ('legislatives-2027.json', 'circonscription', dict(ensure_ascii=False, separators=(',', ':'))),
    'municipales': ('municipales-2027.json', 'commune', dict(ensure_ascii=False)),
}


def tete(liste):
    c = liste['candidats'][0]
    return c['t'] if isinstance(c, dict) else c


def main():
    verifier = '--verifier' in sys.argv
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    decisions = json.load(open(DECISIONS, encoding='utf-8'))['listes']
    erreurs, ecritures = [], []
    for election, (nom, champ, fmt) in FICHIERS.items():
        chemin = os.path.join(DATA, nom)
        listes = json.load(open(chemin, encoding='utf-8'))
        a_retirer = set()
        for d in (d for d in decisions if d['election'] == election):
            lieu = d[champ]
            trouvees = [i for i, x in enumerate(listes)
                        if x[champ] == lieu and x['parti'] == d['parti'] and tete(x) == d['tete']]
            if len(trouvees) == 1:
                a_retirer.add(trouvees[0])
                print(f"  retirée : {lieu} · {d['parti']} ({d['tete']}), {d['decision']}")
            elif not trouvees:
                print(f"  absente : {lieu} · {d['parti']} ({d['tete']}), déjà retirée ?")
            else:
                erreurs.append(f"{election} {lieu} {d['parti']} : {len(trouvees)} listes correspondent")
        restantes = [x for i, x in enumerate(listes) if i not in a_retirer]
        print(f"{nom} : {len(listes)} -> {len(restantes)} listes")
        if a_retirer:
            ecritures.append((chemin, json.dumps(restantes, **fmt)))
    if erreurs:
        print("Rien n'a été écrit :", *erreurs, sep='\n  ')
        sys.exit(1)
    if not verifier:
        for chemin, texte in ecritures:
            with open(chemin, 'w', encoding='utf-8', newline='') as f:
                f.write(texte)


if __name__ == '__main__':
    main()
