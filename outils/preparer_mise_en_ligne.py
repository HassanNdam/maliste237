"""Prépare un paquet daté à envoyer en FTP à la racine de maliste237.fr.

Usage : python outils/preparer_mise_en_ligne.py
Crée mise-en-ligne/AAAA-MM-JJ_HHhMM_<commit>/ avec :
  site/        les fichiers à envoyer tels quels à la racine du domaine
  site.zip     le même contenu en une archive (à décompresser dans le gestionnaire de fichiers de l'hébergeur)
  LISEZMOI.md  date, version Git, liste des fichiers, étapes d'envoi
"""
import os, re, json, shutil, subprocess, zipfile, datetime, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAINE = 'https://maliste237.fr'

# Ce qui part en ligne (chemins relatifs à la racine du projet)
FICHIERS = ['index.html', '.htaccess', 'robots.txt', 'sitemap.xml', 'site.webmanifest']
DOSSIERS = {
    'assets/carte': None,
    'assets/auteur': None,
    'assets/partis': lambda n: n.endswith('.png'),          # sans assets/partis/raw
    'branding/favicon': None,
    'branding/og': lambda n: n.endswith('.png'),
}
UNITAIRES = ['branding/logo/maliste237-horizontal-couleur.svg']
DONNEES = ['data/municipales-2027.json', 'data/legislatives-2027.json', 'data/partis.json']  # JSON compacté


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ''


def taille(n):
    return f'{n / 1024:.0f} Ko' if n < 1024 * 1024 else f'{n / 1024 / 1024:.1f} Mo'


def supprimer(chemin):
    """Supprime un dossier, en réessayant (OneDrive ou l'Explorateur peuvent le verrouiller un instant)."""
    import stat, time
    def forcer(fn, p, _):
        os.chmod(p, stat.S_IWRITE)
        fn(p)
    for _ in range(5):
        try:
            shutil.rmtree(chemin, onerror=forcer)
            return True
        except OSError:
            time.sleep(1)
    return not os.path.exists(chemin)


def main():
    now = datetime.datetime.now()
    commit = git('rev-parse', '--short', 'HEAD') or 'sans-git'
    branche = git('rev-parse', '--abbrev-ref', 'HEAD')
    sale = git('status', '--porcelain')
    nom = f"{now:%Y-%m-%d_%Hh%M}_{commit}"
    base = os.path.join(ROOT, 'mise-en-ligne')
    # Un seul paquet à la fois : on supprime les anciens (le code reste retrouvable dans Git)
    for ancien in os.listdir(base) if os.path.isdir(base) else []:
        p = os.path.join(base, ancien)
        if os.path.isdir(p) and re.match(r'\d{4}-\d{2}-\d{2}_\d{2}h\d{2}_', ancien):
            if supprimer(p):
                print(f'Ancien paquet supprimé : {ancien}')
            else:
                print(f'Impossible de supprimer {ancien} (fichier ouvert ou synchro OneDrive) : à effacer à la main.')
    dest = os.path.join(base, nom)
    site = os.path.join(dest, 'site')
    os.makedirs(site)

    def copier(rel):
        d = os.path.join(site, rel)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, rel), d)

    for f in FICHIERS + UNITAIRES:
        copier(f)
    for dos, filtre in DOSSIERS.items():
        for n in sorted(os.listdir(os.path.join(ROOT, dos))):
            p = os.path.join(ROOT, dos, n)
            if os.path.isfile(p) and (filtre is None or filtre(n)):
                copier(f'{dos}/{n}')
    for rel in DONNEES:
        d = os.path.join(site, rel)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        data = json.load(open(os.path.join(ROOT, rel), encoding='utf-8'))
        with open(d, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, separators=(',', ':'))

    # Contrôle : tout fichier local appelé par index.html et les logos de partis existent dans le paquet
    html = open(os.path.join(site, 'index.html'), encoding='utf-8').read()
    refs = set(re.findall(r'''(?:src|href)=["']((?:assets|branding|data)/[^"'#?]+|site\.webmanifest)["']''', html))
    refs |= {r for r in re.findall(r"fetch\('([^']+)'\)", html)}
    partis = json.load(open(os.path.join(site, 'data/partis.json'), encoding='utf-8'))
    refs |= {f"assets/partis/{v['logo']}" for v in partis.values() if v.get('logo')}
    manquants = sorted(r for r in refs if "${" not in r and not os.path.isfile(os.path.join(site, r)))

    liste, total = [], 0
    for base, _, fs in os.walk(site):
        for f in fs:
            p = os.path.join(base, f)
            rel = os.path.relpath(p, site).replace(os.sep, '/')
            n = os.path.getsize(p)
            total += n
            liste.append((rel, n))
    liste.sort()

    with zipfile.ZipFile(os.path.join(dest, 'site.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for rel, _ in liste:
            z.write(os.path.join(site, rel), rel)
    zsize = os.path.getsize(os.path.join(dest, 'site.zip'))
    h = hashlib.sha256(open(os.path.join(dest, 'site.zip'), 'rb').read()).hexdigest()[:16]

    lignes = [
        f'# Mise en ligne MaListe237 du {now:%d/%m/%Y à %Hh%M}',
        '',
        f'- Domaine : {DOMAINE}',
        f'- Version Git : `{commit}` (branche `{branche}`)' + ('  \n  ⚠️ Des modifications locales n\'étaient pas commitées au moment de la préparation.' if sale else ''),
        f'- {len(liste)} fichiers, {taille(total)} (archive : {taille(zsize)}, empreinte {h})',
        '- Contrôle des fichiers appelés par la page : ' + ('tout est présent.' if not manquants else 'MANQUANTS : ' + ', '.join(manquants)),
        '',
        '## Envoi',
        '',
        '1. Vérifier que le certificat SSL (HTTPS) de maliste237.fr est actif chez l\'hébergeur.',
        '2. Envoyer **le contenu** du dossier `site/` à la racine du domaine (souvent `www/` ou `public_html/`), en FTP/SFTP, fichiers cachés compris (`.htaccess`).',
        '   Ou envoyer `site.zip` et le décompresser à la racine avec le gestionnaire de fichiers de l\'hébergeur.',
        '3. Ouvrir https://maliste237.fr, puis vider le cache du navigateur si l\'ancienne version s\'affiche.',
        '4. Tester le partage : https://developers.facebook.com/tools/debug/ avec l\'adresse du site.',
        '5. Première fois seulement : déclarer le site et `sitemap.xml` dans Google Search Console.',
        '',
        '## Fichiers',
        '',
        '| Fichier | Taille |',
        '|---|---|',
    ] + [f'| `{r}` | {taille(n)} |' for r, n in liste]
    open(os.path.join(dest, 'LISEZMOI.md'), 'w', encoding='utf-8').write('\n'.join(lignes) + '\n')

    print(f'Paquet : mise-en-ligne/{nom}')
    print(f'{len(liste)} fichiers, {taille(total)}, archive {taille(zsize)}')
    if sale:
        print('Attention : modifications non commitées.')
    if manquants:
        print('MANQUANTS :', manquants)
        raise SystemExit(1)


if __name__ == '__main__':
    main()
