# BIOPHARM Algérie | Performance commerciale 2025

**Pourquoi le résultat opérationnel reste-t-il stable alors que les ventes et la trésorerie reculent ?** Le groupe publie 84,197 milliards de DA de chiffre d’affaires, en baisse de 1,47 %. L’excédent brut d’exploitation recule de 8,82 %. La hausse de 1,379 milliard de DA des reprises sur pertes de valeur et provisions compense le recul de l’EBE et contribue à maintenir le résultat opérationnel à 11,407 milliards.

[Revue de gestion · 5 pages](reports/business_analysis.pdf) · [Synthèse · 1 page](reports/executive_summary.pdf) · [Projet Power BI](powerbi/) · [Application Streamlit](dashboard/app.py) · [Indicateurs annuels](data/processed/annual.csv)

[![Synthèse du rapport de gestion indépendant, exercice 2025](reports/overview.png)](reports/business_analysis.pdf)

## Trois décisions à préparer

| Question | Ce que montrent les comptes | Prochaine vérification |
|---|---|---|
| Pourquoi analyser la gamme vendue ? | Distribution livre 105 millions de boîtes contre 101 millions en 2024. Son CA moyen par boîte baisse de 498,18 à 462,74 DA. L’effet volume de +1 993 M DA ne couvre pas l’effet unitaire de −3 721 M DA. | Ventiler les ventes par référence, canal et remise avant de conclure à une baisse de prix. |
| Quelle marge retenir pour le budget ? | La marge d’EBE revient de 16,68 % à 15,44 %. La marge opérationnelle passe de 13,34 % à 13,55 %, soutenue par les reprises. | Distinguer les reprises ponctuelles des postes récurrents et suivre la marge d’EBE chaque mois. |
| D’où vient la pression sur les liquidités ? | Les dettes fournisseurs diminuent de 2 614 M DA. Le BFR commercial augmente de 2 032 M DA. Le flux opérationnel après acquisitions d’immobilisations tombe à 6 499 M DA. | Rapprocher les échéances clients et fournisseurs sur treize semaines. Cinq jours de ventes représentent environ 1 153 M DA, sous l’hypothèse d’un rythme uniforme. |

Le chiffre d’affaires corrigé de l’IPC général algérien baisse de **2,85 %** en 2025. Au premier semestre 2026, le CA nominal progresse de 7,73 % sur un an et l’EBE de 4,60 %. Les données du troisième trimestre sont présentées séparément.

## De la publication financière aux indicateurs

- [Sources et pages](docs/methodology.md) · 2015–2025 pour les quatre agrégats principaux, 2022–2025 pour les bilans, flux et filiales, 2023–2025 pour les volumes. Les périodes intermédiaires de 2026 sont comparées aux périodes homologues.
- [Registre des documents](data/source_register.csv) · [BIOPHARM](https://biopharmdz.com/investisseurs), [COSOB](https://cosob.dz/wp-content/uploads/2024/05/Biopharm-spa-etats-financiers-exercice-2021.pdf) et [Banque mondiale](https://data.worldbank.org/indicator/FP.CPI.TOTL?locations=DZ). Les montants sont issus des colonnes publiées et contrôlées manuellement. Le texte des PDF, les pages rendues et l’OCR facilitent la vérification.
- [Dictionnaire et formules](docs/kpi_definitions.md) · [Contrôle des écarts](reports/data_quality_report.md) · [Schéma de la base](docs/model.png). Chaque valeur financière conserve sa référence documentaire.
- [Requêtes SQL](sql/) · Le modèle sépare comptes de groupe et montants avant éliminations. Les variations calculées à partir de montants arrondis peuvent différer de la variation imprimée de 1 M DA.

### Exemple SQL · expliquer la baisse des ventes de Distribution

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

Créer un fichier local `.env` sur le modèle de [.env.example](.env.example). Remplacer les deux occurrences de la valeur d’exemple par le même mot de passe local compatible avec une URL. Le chargement remplace les données des tables du schéma dédié `biopharm` dans une transaction. Utiliser une base de travail dédiée.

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

Télécharger [le dépôt complet](https://github.com/saidxcode/BIOPHARM_2025/archive/refs/heads/main.zip), extraire le dossier et ouvrir [Biopharm.pbip](powerbi/Biopharm.pbip) sous Windows. Actualiser le modèle importé. Les requêtes Power Query embarquent les trois tables du millésime. Aucun identifiant de connexion n’est requis pour ce modèle.

Le projet contient cinq pages, 40 visuels et [31 mesures DAX](powerbi/measures.dax). La vue des périodes intermédiaires reste indépendante du filtre annuel. Les contrôles portent sur les schémas JSON et les références de champs. Le rendu et l’exécution DAX n’ont pas été vérifiés dans Desktop. L’illustration en haut de cette page est la première page du PDF.

```bash
python src/powerbi.py
python src/validate_pbir.py
python src/report.py
```

La validation des schémas accède à Microsoft au premier lancement. La [procédure de contrôle des PDF](docs/methodology.md) décrit l’étape facultative de vérification des originaux. Les textes de la revue de gestion sont propres à 2025.

## Executive summary

BIOPHARM’s FY2025 revenue fell 1.47% to DZD 84.197 billion. Gross operating surplus declined 8.82%, while higher impairment and provision reversals helped keep operating profit almost flat. Distribution handled more boxes but earned 7.11% less revenue per box. Product mix and discounts need further investigation. The analysis reconciles subsidiary sales to consolidated revenue and separates interim results from full years.

Étude indépendante réalisée à partir de publications publiques, sans affiliation avec BIOPHARM. Les états consolidés ne permettent pas de reconstituer les factures, la marge par produit ou les ventes par wilaya.
