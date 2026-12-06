# Mes prochains jeux

Page statique pour parcourir les recommandations de jeux tirées de ma bibliothèque Steam.

- `index.html` : la page (filtres par statut, jeu similaire, prix, durée, genres ; tri ; onglets « À découvrir », « Favoris » et « Déjà joués » ; favoris et jeux cachés gardés dans le navigateur).
- `recommendations.json` : les données. Champs par jeu : `title`, `appid`, `genres[]`, `why`, `similar[]`, `hours`, `price`, `match`, et pour un jeu déjà possédé `owned: true`, `played`.

Ouvrir via un serveur web (`python3 -m http.server`), pas en `file://`, car la page charge le JSON avec fetch.
