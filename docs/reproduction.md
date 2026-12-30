# Reproduire l’analyse de BIOPHARM

## Tableau de bord web

Le dépôt contient les données du millésime et les deux rapports. Node.js 24 suffit pour démarrer le tableau de bord sans base de données.

```bash
cd web
npm ci
npm test
npm run build
npm run dev
```

Le site utilise React, TypeScript, ECharts et Motion. Les données restent dans le navigateur. Les animations suivent la préférence de mouvement réduit du système. Pour un hébergement statique, choisir `web` comme racine, lancer `npm run build` et publier le contenu de `dist`. Les polices et les graphiques sont intégrés au site.

Pour actualiser les fichiers, exécuter depuis la racine `python src/pipeline.py`, `python src/report.py` puis `python src/web_data.py`. Le dernier script régénère `web/snapshot.json` et les exports dans `web/public`. Refaire les tests et la compilation avant publication. Les commentaires d’analyse du tableau de bord et des PDF sont propres aux exercices présentés.

## Exemple SQL · expliquer la baisse des ventes de Distribution

Après chargement, cette requête distingue le volume du revenu moyen par boîte. La composition de la gamme et les remises peuvent toutes deux modifier ce revenu.

```sql
SELECT yr, q AS millions_boites, round(unit_value, 2) AS da_par_boite,
       round(volume_effect) AS effet_volume,
       round(unit_effect) AS effet_unitaire,
       round(volume_effect + unit_effect) AS variation_mdzd
FROM biopharm.distribution_mix
WHERE yr = 2025;
```

## Exécuter le projet

Depuis la racine avec Python 3.12 dans un environnement virtuel actif, lancer les commandes suivantes. Les relevés versionnés permettent un premier démarrage sans base de données.

```bash
python -m pip install -r requirements.txt
python src/pipeline.py
python -m pytest -q
python -m streamlit run dashboard/app.py
```

L’application propose cinq vues. Choisir un exercice de 2023 à 2025. Dans **Décisions**, déplacer le curseur des délais clients. Le panneau de détail relie les montants aux pages des rapports et permet l’export des indicateurs.

### Reproduire les calculs dans PostgreSQL

Créer un fichier local `.env` sur le modèle de [.env.example](../.env.example). Remplacer les deux occurrences de la valeur d’exemple par le même mot de passe local compatible avec une URL. Le chargement remplace les données des tables du schéma dédié `biopharm` dans une transaction. Utiliser une base de travail dédiée.

```bash
docker compose up -d --wait
# Bash, après vérification du fichier local
set -a
source .env
set +a
python src/load.py
```

Une base PostgreSQL existante convient aussi avec la variable d’environnement `DATABASE_URL`. Les six scripts ont été exécutés deux fois sous PostgreSQL 16. Le chargeur rapproche 88 valeurs numériques avec Python. Le lancement par Docker Compose reste à vérifier.

### Power BI Desktop

Télécharger [le dépôt complet](https://github.com/saidxcode/BIOPHARM_2025/archive/refs/heads/main.zip), extraire le dossier et ouvrir [Biopharm.pbip](../powerbi/Biopharm.pbip) sous Windows. Actualiser le modèle importé. Les requêtes Power Query embarquent les trois tables du millésime. Aucun identifiant de connexion n’est requis pour ce modèle.

Le projet contient cinq pages, 40 visuels et [31 mesures DAX](../powerbi/measures.dax). La vue des périodes intermédiaires reste indépendante du filtre annuel. Les contrôles portent sur les schémas JSON et les références de champs. Le rendu et l’exécution DAX n’ont pas été vérifiés dans Desktop. L’illustration du README montre la vue d’ensemble de l’application React pour 2025.

```bash
python src/powerbi.py
python src/validate_pbir.py
python src/report.py
python src/web_data.py
```

La validation des schémas accède à Microsoft au premier lancement. La [procédure de contrôle des PDF](../docs/methodology.md) décrit l’étape facultative de vérification des originaux. Les textes de la revue de gestion sont propres à 2025.
