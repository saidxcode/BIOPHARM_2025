# Contrôle des résultats

| Vérification | Résultat |
|---|---|
| Périmètre | 11 exercices, 4 périodes intermédiaires, 204 valeurs financières, 9 volumes physiques et 11 indices de prix |
| Recherche de chiffres dans les PDF | 160 correspondances candidates sur 204 avec OCR. Vérification visuelle des tableaux pour les cas non reconnus, notamment les chiffres blancs sur fond bleu |
| Rapprochements 2022–2025 | 24 écarts recalculés, tous compris entre −1 et +1 M DA. [Résultats par année](../data/processed/checks.csv) |
| PostgreSQL 16 | Deux chargements successifs, six scripts, 88 comparaisons numériques avec Python par chargement et contrôle des valeurs manquantes |
| Streamlit | Cinq vues × trois exercices et test du scénario à zéro jour via AppTest |
| Power BI | 50 fichiers de structure validés par schéma JSON. Contrôle des champs des 40 visuels et de la série de CA embarquée. Le moteur DAX et le rendu Desktop restent à vérifier sur Windows |

## Points ayant un effet sur l’analyse

- La note 17 de 2025 donne des éliminations de −30 907 puis −27 504 M DA. L’écart recalculé est de +3 403 M DA. La colonne de variation indique +3 402. Le commentaire mentionne une baisse de 1,26 Md DA des ventes internes. Ce dernier montant correspond à la baisse du CA consolidé. Le pont utilise les colonnes annuelles qui se rapprochent exactement du CA publié en 2024 et 2025.
- Le résultat opérationnel passe de 11 398 à 11 407 M DA. Les niveaux arrondis donnent +9 M DA et la colonne de variation +8. Le pont conserve une ligne d’arrondi de −1 M DA pour rapprocher les variations des postes avec les totaux.
- Les comptes 2025 indiquent 9 469 M DA de résultat consolidé, dont 9 413 M DA pour la part du groupe. Les marges utilisent le premier montant.
- La note 17 et les pages commerciales de 2024 ne donnent pas toujours les mêmes montants par entité. Les ponts utilisent uniquement la note consolidée. Les volumes de Distribution proviennent des pages métier. Leur arrondi limite la précision de la décomposition.
- Le T3 2025 ne comporte pas de CA absolu dans le communiqué T3 2026. Il reste vide. Les taux publiés ne sont pas inversés pour fabriquer un montant.
- L’IPC général sert à une analyse de sensibilité du CA. Aucune hypothèse sur les prix unitaires d’un médicament, les ventes par wilaya, les clients individuels ou les factures ne découle des comptes.
