# Périmètre et traçabilité

L’étude reprend les états consolidés de BIOPHARM. Une ligne de [facts.csv](../data/processed/facts.csv) correspond à un indicateur financier, une période et une valeur en millions de dinars (M DA). La clé `source` renvoie au [registre documentaire](../data/source_register.csv). Ajouter `#page=` et le numéro de page à l’URL du document pour atteindre la table. Les dates de dépôt sont distinctes des dates de publication. Une date absente du document reste indiquée comme non vérifiée.

| Périodes | Référence et pages PDF | Détail |
|---|---|---|
| 2015, 2016, 2017 | Rapports correspondants p. 30, 55, 40 | Compte de résultat en dinars, conversion au million le plus proche |
| 2018 | Rapport 2018 p. 48 | Compte de résultat en M DA |
| 2019 et 2020 | Rapport 2020 p. 61 | Colonnes comparative et courante |
| 2021 | COSOB, états consolidés p. 2 | Résultat net de l’exercice, avant attribution |
| 2022 et 2023 | Rapport 2023 p. 37–40 et 50 | Résultat, actif, passif, flux, note 17 |
| 2024 et 2025 | Rapport 2025 p. 36–39 et 49 | Même séquence de tableaux |
| 2023 à 2025 | Rapports annuels, pages dans [volumes.csv](../data/raw/volumes.csv) | Production, distribution et répartition en millions de boîtes |
| S1 2025 et 2026 | Rapport semestriel 2026 p. 15 | Janvier à juin |
| T3 2025 et 2026 | Communiqué trimestriel 2026 p. 1 | Juillet à septembre, valeurs explicitement chiffrées uniquement |

Les pages correspondent à l’index du PDF en commençant à 1. Lorsqu’une année figure dans deux rapports, les comparatifs du rapport suivant servent à construire les paires 2019–2020, 2022–2023 et 2024–2025. La publication du groupe reste la référence pour le total. Une unité présentée sous forme de tiret reste vide. Dans le pont de consolidation, sa contribution au total est nulle pour la période concernée. Les données restent annuelles, semestrielles ou trimestrielles selon la publication.

## Extraction reproductible

Les tableaux des PDF récents combinent texte sélectionnable et chiffres dessinés. La commande `python src/extract.py --ocr` vérifie les empreintes des onze PDF, extrait le texte et les pages de contrôle, puis produit un journal local sous `.cache/`. Elle exige Tesseract avec le modèle anglais par défaut. Sans `--ocr`, la recherche se limite au texte incorporé. Certains sites peuvent être temporairement indisponibles. Dans ce cas, placer le PDF officiel dans `.cache/` sous le nom de sa clé source suivi de `.pdf`.

Les montants financiers proviennent d’une transcription contrôlée des colonnes, conservée dans [observations.csv](../data/raw/observations.csv). Chaque bloc suit l’ordre explicite de `BLOCKS` dans [pipeline.py](../src/pipeline.py). Les cellules sont séparées par une barre verticale. Le contrôle OCR compare les suites de chiffres et prépare la vérification visuelle. Une correspondance ne garantit ni le signe ni la colonne. Les neuf volumes physiques sont également extraits par expression régulière et rapprochés du relevé. Les fichiers générés dans `.cache/` restent locaux.

Le calcul courant part de ces relevés versionnés et de la [série IPC](../data/raw/cpi.csv), ce qui permet de relancer l’analyse sans accès réseau. Pour actualiser les comptes, vérifier la version du rapport, les unités et le périmètre, mettre à jour la transcription et les tests, puis reconstruire les vues et le modèle. La note de gestion est une édition commentée de 2025. Ses textes et certaines tables sont rédigés pour cette clôture et doivent être révisés lors d’un changement de millésime.

## Modèle relationnel

![Sources, dimensions, faits et vues](model.png)

La table des faits distingue les indicateurs du groupe des ventes par entité. Les valeurs des filiales incluent les opérations internes. Le calcul de la contribution intègre donc une ligne d’éliminations négative. Ne jamais sommer les ventes des entités avec le chiffre d’affaires consolidé. Le modèle Power BI embarque les résultats des mêmes transformations pour une lecture sans serveur. Le schéma PostgreSQL sert à reproduire et vérifier indépendamment les calculs.
