# Mise en ligne

Chaque envoi sur https://maliste237.fr a son dossier daté ici : `AAAA-MM-JJ_HHhMM_<commit>/`.

Pour en préparer un nouveau :

```bash
python outils/preparer_mise_en_ligne.py
```

Dans le dossier créé :

- `site/` : à envoyer tel quel à la racine du domaine (FTP, fichiers cachés compris)
- `site.zip` : la même chose en une archive
- `LISEZMOI.md` : date, version Git, liste des fichiers, étapes d'envoi

Le script supprime les anciens paquets : il ne reste que le dernier. Les paquets ne sont pas versionnés dans Git (seul ce fichier l'est) : la version Git dans le nom du dossier permet de retrouver le code exact.
