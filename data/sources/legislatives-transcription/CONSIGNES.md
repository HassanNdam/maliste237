# Transcription — résolution ELECAM des listes législatives (7 février 2027)

Images : C:/Users/hndam/AppData/Local/Temp/claude/s/490797154261/scratchpad/leg/pNN.png (pages déjà redressées, NN = numéro de page sur 2 chiffres).
Chaque page est un tableau : REGION | DEPARTEMENT (avec « (N sièges) ») | CIRCONSCRIPTION (parfois avec « (N siège(s)) ») | PARTI(S) POLITIQUE(S) | N° | TITULAIRE(S) | SUPPLEANT(S).

Règles :
1. Une ligne de sortie par ligne N° du tableau (un titulaire + son suppléant).
2. Recopie EXACTEMENT les noms, en MAJUSCULES comme dans le document, sans corriger l'orthographe. Garde EPSE, VVE, DIT, etc. Une cellule sur deux lignes = un seul nom avec un espace.
3. Les cellules fusionnées s'appliquent à toutes les lignes qu'elles couvrent : répète la valeur sur chaque ligne.
4. Si en haut d'une page une cellule fusionnée (région, département…) continue la page précédente et n'est pas écrite, mets null : je compléterai.
5. "departement_sieges" = nombre écrit sous le département ; "circ_sieges" = nombre écrit sous la circonscription (null s'il n'y en a pas).
6. Région et département/circonscription : recopie l'écriture du document (accents compris : « Djérem », « Faro-et-Déo »).
7. Si un mot est vraiment illisible, mets ta meilleure lecture et ajoute la ligne dans "doutes".
8. Pour mieux lire, tu peux recadrer/agrandir une image avec Python (PIL est installé) et enregistrer la découpe dans ton dossier de sortie, puis la lire. Ne modifie jamais les images d'origine.

Sortie : un fichier JSON `C:/Users/hndam/AppData/Local/Temp/claude/s/490797154261/scratchpad/legout/lot-XX.json` :
{"pages":[2,3,...],
 "lignes":[{"page":2,"region":"ADAMAOUA","departement":"Djérem","departement_sieges":1,"circonscription":"Djérem","circ_sieges":null,"parti":"MRC","rang":1,"titulaire":"IDRISSOU","suppleant":"ADAMA MARIE CHRISTELLE"}, ...],
 "doutes":[{"page":5,"texte":"..."}]}
Vérifie à la fin que le JSON se charge (python -c "import json;json.load(open(...,encoding='utf-8'))"), et qu'il y a bien une ligne par N° visible sur chaque page.
