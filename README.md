# MaListe237

En ligne : **https://maliste237.fr**

Carte et annuaire **indépendants et bilingues (FR / EN)** des listes candidates aux élections **municipales et législatives du 7 février 2027 au Cameroun**.

- 860 listes municipales, 359 communes, 26 022 candidats
- 327 listes législatives, 85 circonscriptions, 180 sièges
- Carte des 360 communes, recherche par commune, parti ou candidat, page par parti

Site **non affilié à ELECAM ni à aucun parti**. Partis et listes toujours par ordre alphabétique, chaque liste renvoie à sa page dans la résolution officielle.

## Lancer en local

```bash
python -m http.server 8765
# puis http://127.0.0.1:8765/
```

Site statique (HTML, CSS, JavaScript sans framework, JSON), pensé pour la 3G et un hébergement mutualisé.

## Mise en ligne

Envoyer par FTP à la racine du domaine : `index.html`, `.htaccess`, `robots.txt`, `sitemap.xml`, `site.webmanifest`, `assets/`, `branding/`, `data/` (sauf `data/sources/`). Le `.htaccess` force HTTPS sans www, compresse et met en cache.

## Mise à jour après les recours

1. Noter la décision dans `data/sources/recours-2027.json` : retrait (liste écartée, retirée ou imprimée en double) ou ajout (liste rétablie, avec les noms publiés par une source officielle), toujours avec sa date et ses sources.
2. `python outils/appliquer_recours.py` : applique les retraits et les ajouts (`--verifier` pour voir sans écrire).
3. `python outils/maj_chiffres.py AAAA-MM-JJ` : met à jour les chiffres et la date de mise à jour dans les textes.
4. Vérifier en local, puis préparer le paquet de mise en ligne.

Les anomalies du document d'ELECAM sont décrites dans `data/sources/anomalies-elecam.md`.

## Arborescence

| Dossier | Contenu |
|---|---|
| `index.html` | L'application (carte, communes, départements, partis, à propos) |
| `proposition.html` | Proposition et vitrine des maquettes |
| `data/` | `municipales-2027.json`, `legislatives-2027.json`, `partis.json`, sources de transcription |
| `assets/carte/` | Carte SVG des communes (geoBoundaries) |
| `assets/partis/` | Logos des partis (160 × 160) |
| `branding/` | Logo, favicons, image de partage, `tokens.css`, générateurs |
| `outils/` | Scripts de construction des données et de la carte |

## Git Flow

| Branche | Rôle |
|---|---|
| `main` | Production : ce qui est en ligne. Uniquement par fusion de `release/*` ou `hotfix/*`, avec une étiquette `vX.Y.Z` |
| `develop` | Intégration : base de tout nouveau travail |
| `feature/<sujet>` | Une fonctionnalité, partie de `develop`, fusionnée dans `develop` |
| `release/<X.Y.Z>` | Préparation d'une mise en ligne, fusionnée dans `main` et `develop` |
| `hotfix/<X.Y.Z>` | Correction urgente en production, partie de `main`, fusionnée dans `main` et `develop` |

Messages de commit : `feat:`, `fix:`, `data:`, `docs:`, `style:`, `chore:`.

## Sources et licences

- Listes : résolutions ELECAM du 8 décembre 2026 (municipales, et n° 018 pour les législatives), mises à jour après les recours (listes écartées retirées, listes rétablies ajoutées, avec « Noms bientôt publiés » tant que leurs candidats ne sont pas connus) : voir `data/sources/recours-2027.json`, appliqué par `outils/appliquer_recours.py`
- Contours : [geoBoundaries](https://www.geoboundaries.org/) CMR (ADM1 CC BY 3.0, ADM2 CC BY 4.0, ADM3 ODbL 1.0)
- Polices : Parkinsans et Onest (SIL OFL)

## Auteur

Hassan Ndam Njoya, ingénieur développeur d'applications · [LinkedIn](https://www.linkedin.com/in/hassanndam/)
