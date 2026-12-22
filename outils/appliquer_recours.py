"""Applique aux données les changements intervenus après la publication d'ELECAM.

Lit data/sources/recours-2027.json (une entrée par liste, avec la décision, sa date et
ses sources) et met à jour data/legislatives-2027.json et data/municipales-2027.json :

- "action": "retirer" (par défaut) : supprime la liste écartée, retirée ou imprimée en
  double. Elle est reconnue par sa circonscription (ou sa commune), son parti et sa tête
  de liste : il faut une correspondance exacte et unique.
- "action": "ajouter" : ajoute la liste rétablie décrite dans "liste", au même format que
  les fichiers de données. Une liste absente de la résolution a "pages": [] et une
  "source" {"fr": ..., "en": ...} que le site affiche à la place du numéro de page ; ses
  noms doivent venir d'une source publiée (ELECAM, Conseil constitutionnel, Journal
  officiel). Une liste de la résolution retirée puis rétablie (en appel, par exemple)
  garde ses "pages" d'origine : reprendre l'enregistrement dans l'historique Git et
  changer son entrée "retirer" en "ajouter" (une même liste ne peut pas avoir les deux).
  Une liste rétablie dont les noms ne sont pas encore publiés s'ajoute avec
  "candidats": [] : le site affiche « Noms bientôt publiés ». Quand les noms paraissent,
  les mettre dans la même entrée : le script remplace alors la liste déjà ajoutée.

Le script peut être relancé sans risque : un changement déjà fait est signalé et ignoré.
Au moindre problème, il s'arrête sans rien écrire. À relancer après toute reconstruction
des données (merge_leg.py, parse_muni.py), puis lancer outils/maj_chiffres.py.

    python outils/appliquer_recours.py             # applique
    python outils/appliquer_recours.py --verifier  # affiche sans écrire
"""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RACINE, 'data')
DECISIONS = os.path.join(DATA, 'sources', 'recours-2027.json')

# Même mise en forme que les fichiers d'origine, pour que le diff ne montre que les changements.
FICHIERS = {
    'legislatives': ('legislatives-2027.json', 'circonscription', dict(ensure_ascii=False, separators=(',', ':'))),
    'municipales': ('municipales-2027.json', 'commune', dict(ensure_ascii=False)),
}
CHAMPS = {
    'legislatives': ['region', 'departement', 'circonscription', 'sieges', 'parti', 'candidats', 'pages'],
    'municipales': ['region', 'departement', 'commune', 'sieges', 'parti', 'candidats', 'pages'],
}


def tete(liste):
    if not liste['candidats']:
        return ''
    c = liste['candidats'][0]
    return c['t'] if isinstance(c, dict) else c


def verifier_ajout(election, champ, x, listes):
    """Renvoie la liste des problèmes d'une liste à ajouter."""
    pbs = [f"champ manquant : {k}" for k in CHAMPS[election] if k not in x]
    if pbs:
        return pbs
    src = x.get('source') or {}
    if not x['pages'] and not (src.get('fr') and src.get('en')):
        pbs.append('sans "pages" de la résolution, il faut une "source" avec "fr" et "en"')
    cands = x['candidats']
    if election == 'legislatives' and not all(isinstance(c, dict) and c.get('t') for c in cands):
        pbs.append('candidats attendus sous la forme {"t": titulaire, "s": suppléant}')
    if election == 'municipales' and not all(isinstance(c, str) and c for c in cands):
        pbs.append('candidats attendus sous la forme d\'une liste de noms')
    if not cands and (x['pages'] or not (src.get('fr') and src.get('en'))):
        pbs.append('une liste sans noms doit avoir "pages": [] et une "source" avec "fr" et "en"')
    if cands and len(cands) != x['sieges']:
        pbs.append(f"{len(cands)} candidats pour {x['sieges']} sièges")
    voisines = [y for y in listes if y[champ] == x[champ]]
    if not voisines:
        pbs.append(f"{champ} inconnue : {x[champ]} (écrire le nom comme dans le fichier de données)")
    elif any(y['region'] != x['region'] or y['departement'] != x['departement'] or y['sieges'] != x['sieges'] for y in voisines):
        pbs.append('région, département ou sièges différents des autres listes du même lieu')
    return pbs


def main():
    verifier = '--verifier' in sys.argv
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    decisions = json.load(open(DECISIONS, encoding='utf-8'))['listes']
    erreurs, ecritures = [], []
    vues = {}
    for d in decisions:
        x = d.get('liste', d)
        lieu = x.get('circonscription') or x.get('commune')
        cle = (d['election'], lieu, x['parti'], d['tete'] if 'tete' in d else tete(x))
        if cle in vues and vues[cle] != d.get('action', 'retirer'):
            erreurs.append(f"{cle[0]} {lieu} {x['parti']} : à la fois « retirer » et « ajouter »")
        vues[cle] = d.get('action', 'retirer')
    for election, (nom, champ, fmt) in FICHIERS.items():
        chemin = os.path.join(DATA, nom)
        listes = json.load(open(chemin, encoding='utf-8'))
        a_retirer, a_ajouter, a_remplacer = set(), [], {}
        for d in (d for d in decisions if d['election'] == election):
            action = d.get('action', 'retirer')
            if action == 'ajouter':
                x = d['liste']
                lieu, parti = x[champ], x['parti']
                pbs = verifier_ajout(election, champ, x, listes)
                if pbs:
                    erreurs += [f"{election} {lieu} {parti} : {p}" for p in pbs]
                    continue
                rec = {k: x[k] for k in CHAMPS[election] + ['source'] if k in x}
                deja = [i for i, y in enumerate(listes) if y[champ] == lieu and y['parti'] == parti]
                if deja:
                    y = listes[deja[0]]
                    # seule une liste ajoutée par ce fichier (sans noms ou avec une source) se met à jour
                    if y == rec:
                        print(f"  présente : {lieu} · {parti}, déjà ajoutée")
                    elif not y['candidats'] or 'source' in y:
                        a_remplacer[deja[0]] = rec
                        print(f"  mise à jour : {lieu} · {parti} ({tete(x) or 'noms à venir'})")
                    else:
                        erreurs.append(f"{election} {lieu} {parti} : une liste de ce parti existe déjà (celle de la résolution)")
                    continue
                a_ajouter.append(rec)
                print(f"  ajoutée : {lieu} · {parti} ({tete(x) or 'noms à venir'}), {d['decision']}")
                continue
            if action != 'retirer':
                erreurs.append(f"{election} : action inconnue « {action} »")
                continue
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
        resultat = [a_remplacer.get(i, x) for i, x in enumerate(listes) if i not in a_retirer]
        for x in a_ajouter:  # rangée après la dernière liste du même lieu
            pos = max(i for i, y in enumerate(resultat) if y[champ] == x[champ]) + 1
            resultat.insert(pos, x)
        print(f"{nom} : {len(listes)} -> {len(resultat)} listes")
        if a_retirer or a_ajouter or a_remplacer:
            ecritures.append((chemin, json.dumps(resultat, **fmt)))
    if erreurs:
        print("Rien n'a été écrit :", *erreurs, sep='\n  ')
        sys.exit(1)
    if not verifier:
        for chemin, texte in ecritures:
            with open(chemin, 'w', encoding='utf-8', newline='') as f:
                f.write(texte)


if __name__ == '__main__':
    main()
