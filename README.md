# Mes prochains jeux

Page statique pour parcourir les recommandations de jeux tirées de ma bibliothèque Steam.

- `index.html` : la page (filtres par statut, jeu similaire, prix, durée, genres ; tri ; onglets « À découvrir », « Favoris », « Déjà joués » et « Pas pour moi » ; ces choix restent dans le navigateur, et « Copier mes retours » permet de les transmettre).
- `recommendations.json` : les données. Champs par jeu : `title`, `appid`, `genres[]`, `why`, `similar[]`, `hours`, `price`, `match`, et pour un jeu déjà possédé `owned: true`, `played`.

Ouvrir via un serveur web (`python3 -m http.server`), pas en `file://`, car la page charge le JSON avec fetch.

## Mise à jour automatique (GitHub Actions)

Le workflow `.github/workflows/steam.yml` lance `scripts/maj_steam.py` à chaque modification de `recommendations.json`, chaque lundi matin, ou à la main (onglet Actions > « Données Steam » > Run workflow). Il :
- télécharge dans `img/<appid>.jpg` la jaquette de chaque nouveau jeu ;
- réécrit `reviews.json` avec l'avis positif et l'avis négatif les plus utiles de l'année (en français, sinon en anglais).

Pour ajouter un jeu, il suffit donc de l'ajouter à `recommendations.json` avec son `appid`.
