"""Met à jour les chiffres et la date écrits en dur dans index.html et README.md.

Le site calcule lui-même ses chiffres à partir des données ; seuls les textes lus sans
JavaScript (descriptions, données structurées, <noscript>, README) les portent en dur.
À lancer après outils/appliquer_recours.py :

    python outils/maj_chiffres.py 2027-01-15   # date de la mise à jour (aujourd'hui par défaut)
"""
import datetime
import json
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOIS_FR = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août',
           'septembre', 'octobre', 'novembre', 'décembre']
MOIS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
           'September', 'October', 'November', 'December']
NB = r'\d{1,3}(?:[ \u00a0\u202f]\d{3})*'  # 26 047, avec n'importe quel espace


def milliers(n, esp):
    return f'{n:,}'.replace(',', esp)


def remplacer(texte, motif, rempl, fichier, erreurs):
    nouveau, n = re.subn(motif, rempl, texte)
    if not n:
        erreurs.append(f'{fichier} : motif introuvable {motif!r}')
    return nouveau


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    jour = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()
    fr = f'{jour.day}{"er" if jour.day == 1 else ""} {MOIS_FR[jour.month - 1]} {jour.year}'
    en = f'{jour.day} {MOIS_EN[jour.month - 1]} {jour.year}'
    m = json.load(open(os.path.join(RACINE, 'data', 'municipales-2027.json'), encoding='utf-8'))
    l = json.load(open(os.path.join(RACINE, 'data', 'legislatives-2027.json'), encoding='utf-8'))
    nm, nl = len(m), len(l)
    cands = sum(len(x['candidats']) for x in m)
    communes = len({(x['region'], x['commune']) for x in m})
    circs = {(x['departement'], x['circonscription']): x['sieges'] for x in l}
    print(f'{nm} listes municipales, {cands} candidats, {communes} communes ; '
          f'{nl} listes législatives, {len(circs)} circonscriptions, {sum(circs.values())} sièges')
    if (communes, len(circs), sum(circs.values())) != (359, 85, 180):
        print('Attention : le nombre de communes, de circonscriptions ou de sièges a changé ; '
              'ces chiffres-là sont à corriger à la main dans index.html et README.md.')

    erreurs = []
    chemin = os.path.join(RACINE, 'index.html')
    s = open(chemin, encoding='utf-8', newline='').read()
    avant = s
    s = remplacer(s, r'\d+ listes municipales', f'{nm} listes municipales', 'index.html', erreurs)
    s = remplacer(s, r'\d+ listes législatives', f'{nl} listes législatives', 'index.html', erreurs)
    s = remplacer(s, r'the \d+ municipal and \d+ legislative lists', f'the {nm} municipal and {nl} legislative lists', 'index.html', erreurs)
    s = remplacer(s, r'Les \d+ listes et candidats', f'Les {nl} listes et candidats', 'index.html', erreurs)
    s = remplacer(s, r'The \d+ lists for', f'The {nl} lists for', 'index.html', erreurs)
    s = remplacer(s, NB + r'(?=( candidats))', lambda x: milliers(cands, x.group(0)[-4] if len(x.group(0)) > 3 else ' '), 'index.html', erreurs)
    s = remplacer(s, r'"dateModified": "[\d-]+"', f'"dateModified": "{jour.isoformat()}"', 'index.html', erreurs)
    s = remplacer(s, r'\(mise à jour du [^)]+\)', f'(mise à jour du {fr})', 'index.html', erreurs)
    s = remplacer(s, r'recours connues au [^"]+"', f'recours connues au {fr}"', 'index.html', erreurs)
    s = remplacer(s, r"mises à jour après les recours le [^']+'", f"mises à jour après les recours le {fr}'", 'index.html', erreurs)
    s = remplacer(s, r"updated after the appeals on [^']+'", f"updated after the appeals on {en}'", 'index.html', erreurs)

    chemin_r = os.path.join(RACINE, 'README.md')
    r = open(chemin_r, encoding='utf-8', newline='').read()
    avant_r = r
    r = remplacer(r, r'- \d+ listes municipales, (\d+) communes, ' + NB + ' candidats',
                  lambda x: f'- {nm} listes municipales, {x.group(1)} communes, {milliers(cands, " ")} candidats', 'README.md', erreurs)
    r = remplacer(r, r'- \d+ listes législatives', f'- {nl} listes législatives', 'README.md', erreurs)

    if erreurs:
        print('Rien n\'a été écrit :', *erreurs, sep='\n  ')
        sys.exit(1)
    for c, t, a in ((chemin, s, avant), (chemin_r, r, avant_r)):
        if t != a:
            open(c, 'w', encoding='utf-8', newline='').write(t)
        print(os.path.basename(c), 'modifié' if t != a else 'inchangé')


if __name__ == '__main__':
    main()
