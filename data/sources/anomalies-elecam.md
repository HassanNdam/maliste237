# Anomalies de la résolution législative d'ELECAM (n° 2026/018, 8 décembre 2026)

Vérifiées le 22 décembre 2026 sur `Resolution_legislative_Acceptes.pdf`, avec le relevé de vox237.org (carte des candidats, « Anomalies dans les documents d'ELECAM »), qui fait les mêmes constats.

## Corrigées dans les données

- **Mayo-Danay-Est, ANDP** (p. 21 et 22) : la liste ASSAMOU AYOBA, SEPEL JOSUE, AISSATOU HOUREY est imprimée deux fois, en bas de la page 21 et en haut de la page 22, avec les mêmes noms et les mêmes suppléants. Elle compte pour **une** liste, qui renvoie aux pages 21 et 22. `outils/merge_leg.py` fusionne désormais toute liste réimprimée telle quelle d'une page à l'autre (330 → 329 listes dans le tableau).
- **Binôme YONGA / DAGUEBA VIVIANE** : c'est le seul candidat de la liste MDR de Mayo-Danay-Est (3 sièges, p. 21), et aussi la première des deux listes MDC de Mayo-Danay-Sud (1 siège, p. 23). Un même binôme ne peut pas figurer sur deux listes, et un parti ne peut pas présenter deux listes dans une même circonscription. La ligne MDC de YONGA dans Mayo-Danay-Sud est retirée (choix de l'éditeur, le 22 décembre 2026, comme vox237) : la liste MDC de Mayo-Danay-Sud est celle de NGUEDAM ALBERT, maintenue par le Conseil constitutionnel le 21 décembre après le recours de l'UHFIC. La liste MDR de Mayo-Danay-Est reste affichée telle qu'imprimée. Le retrait est appliqué par `outils/appliquer_recours.py` (entrée dans `recours-2027.json`).

## Laissées telles qu'ELECAM les imprime

- **Mayo-Danay-Sud, UHFIC et UHFPC** (p. 23) : même binôme KAIDOUANG ALEXANDRE / HADJARATOU DJIBRILLA sous deux sigles presque identiques. Seule l'UHFIC apparaît ailleurs, comme requérante devant le Conseil constitutionnel.
- **Wouri-Centre, RDPC** (p. 38 imprimée, page 42 du PDF) : pas de suppléant pour le 3e titulaire, NTONE THEODORE ; la case est vide dans le document. Le site affiche « — ».
- **Mfoundi, MP3** (p. 10 et 11) : selon vox237, la liste est imprimée dans l'ordre inverse de son dépôt (accusé de réception n° 211/CC/SG/G du Conseil constitutionnel et fiche de candidature du MP3 : NGONGANG YETMOU BENJAMIN MELCHIOR SIMPLICE en n° 1). Le site garde l'ordre imprimé par ELECAM, AMINATOU DONA ALI en tête.

## Autres constats

- L'article 1er de la résolution annonce 419 listes acceptées ; le tableau en contient 328 une fois retirés les doublons ANDP et MDC (c'est aussi le compte de vox237) ; la conférence de presse d'ELECAM en annonçait 330.
- Municipales : aucune liste pour la commune de Kombo-Itindi (Ndian) ; 858 listes dans 359 des 360 communes.
