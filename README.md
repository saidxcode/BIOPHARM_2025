# Biopharm Algérie · Ventes, rentabilité et trésorerie en 2025

Ce tableau de bord interactif retrace onze ans de performance financière de Biopharm. Comparez les ventes des filiales, identifiez les postes qui expliquent la variation du résultat et simulez l’effet des délais de paiement sur la trésorerie.

[**Explorer le tableau de bord**](https://biopharm-2025.glazedhake256.chatgpt.site) · [Synthèse PDF](reports/executive_summary.pdf) · [Rapport complet](reports/business_analysis.pdf) · [Power BI](powerbi/) · [Reproduire l’analyse](docs/reproduction.md)

[![Tableau de bord Biopharm 2025 · Indicateurs du groupe, évolution du chiffre d’affaires et répartition des ventes par entité](reports/dashboard.png)](https://biopharm-2025.glazedhake256.chatgpt.site)

**Pourquoi le résultat opérationnel tient-il alors que les ventes baissent ?**

En 2025, le chiffre d’affaires recule de **1,47 %** et l’excédent brut d’exploitation de **8,82 %**. Les reprises de provisions et de pertes de valeur augmentent de 1 379 M DA. Elles compensent le recul de l’EBE et permettent au résultat opérationnel de rester proche de son niveau de 2024.

## Trois points à examiner

| Sujet | Constat | Vérification proposée |
|---|---|---|
| Ventes | Distribution livre 4 millions de boîtes supplémentaires. L’effet volume de +1 993 M DA ne couvre pas la baisse de revenu par boîte, qui représente −3 721 M DA. | Décomposer les ventes par produit, canal et remise pour distinguer prix et composition de la gamme. |
| Rentabilité | La marge d’EBE passe de 16,68 % à 15,44 %. La marge opérationnelle atteint 13,55 % grâce aux reprises. | Isoler les reprises ponctuelles avant de fixer le budget. |
| Trésorerie | Le besoin en fonds de roulement commercial augmente de 2 032 M DA. Les dettes fournisseurs baissent de 2 614 M DA. | Comparer les encaissements et les échéances fournisseurs sur treize semaines. Tester cinq jours de recouvrement gagnés dans la vue Scénarios. |

## Données et méthode

Les séries principales couvrent 2015 à 2025. Les bilans et les ventes par entité commencent en 2022, les volumes en 2023. Le suivi 2026 distingue le premier semestre et le troisième trimestre. Les montants sont exprimés en millions de dinars algériens (M DA) ou en milliards (Md DA).

- [Registre des publications](data/source_register.csv) et [méthode](docs/methodology.md) · BIOPHARM, COSOB et indice des prix de la Banque mondiale.
- [Indicateurs annuels](data/processed/annual.csv), [formules](docs/kpi_definitions.md) et [contrôles](reports/data_quality_report.md) · 204 observations documentées.
- [PostgreSQL](sql/), [schéma relationnel](docs/model.png) et [Python](src/) · rapprochement des ventes et contrôle des arrondis.
- [Application React](web/), [mesures DAX](powerbi/measures.dax) et [version Streamlit](dashboard/app.py) · trois interfaces pour les mêmes données.

## Executive summary

BIOPHARM’s FY2025 revenue fell 1.47% to DZD 84.197 billion. Gross operating surplus declined 8.82%, while higher impairment and provision reversals helped keep operating profit almost flat. Distribution handled more boxes but earned 7.11% less revenue per box. Product mix and discounts need further investigation. The analysis reconciles subsidiary sales to consolidated revenue and separates interim results from full years.

Étude indépendante réalisée à partir de publications publiques, sans affiliation avec BIOPHARM. Les états consolidés ne permettent pas de reconstituer les factures, la marge par produit ou les ventes par wilaya.
