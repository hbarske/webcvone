# Site portfolio — Harald Barske

Pages : `index.html` (FR), `en/index.html` (EN), `de/index.html` (DE).
CV : `cv/Harald-Barske-CV-FR.pdf` (présent) et `cv/Harald-Barske-CV-EN.pdf` (à ajouter, même nom exact).

## Mettre en ligne (GitHub + Vercel)
Copier tout le contenu de ce dossier (sauf `source/` si on veut) à la racine du dépôt `hbarske/WebCVPlus`,
puis importer le dépôt dans Vercel (aucun build nécessaire : site statique).

## Modifier les textes
Éditer `source/content.py` (les 3 langues côte à côte), puis lancer `python3 build.py` depuis `source/`
(nécessite `photo.b64` et `site.src.html` dans le même dossier ; le build recrée `dist/`).
Une fois le domaine connu, renseigner `SITE_URL` dans `build.py` pour activer canonical + hreflang.
