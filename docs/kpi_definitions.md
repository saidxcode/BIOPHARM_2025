# Dictionnaire des données et indicateurs

Les montants monétaires sont en millions de dinars algériens. Les ratios des CSV sont en pourcentage, sauf la rotation exprimée en fois. Les mesures DAX de marge et de croissance renvoient des fractions formatées en pourcentage. Un champ vide désigne une observation absente ou non calculable. Les charges et décaissements du relevé comptable sont signés.

| Champ ou groupe | Définition |
|---|---|
| ca, ebe, ro, net, part_groupe | Ventes et produits annexes, excédent brut d’exploitation, résultat opérationnel, résultat net consolidé, part revenant au groupe |
| production_stockee, achats, services, va | Variation de stocks de produits finis et en cours, achats consommés, services extérieurs et autres consommations, valeur ajoutée |
| personnel, taxes | Charges de personnel et impôts, taxes et versements assimilés |
| autres_produits, autres_charges, dotations, reprises, financier | Autres produits et charges d’exploitation, dotations aux amortissements, provisions et pertes de valeur, reprises de pertes de valeur et provisions, résultat financier |
| stocks, clients, liquidites, actif_courant, actif | Stocks et encours nets, clients nets, trésorerie active, actif courant et total de l’actif |
| capitaux, passif_long, fournisseurs, tresorerie_passive, passif_courant | Capitaux propres totaux, passif non courant, fournisseurs et comptes rattachés, trésorerie passive, passif courant |
| flux_op, flux_inv, flux_fin, delta_cash | Flux opérationnel, d’investissement et de financement, variation publiée de trésorerie |
| capex, flux_apres_capex | Valeur absolue des acquisitions d’immobilisations, puis flux opérationnel moins CAPEX. Les placements et dividendes en sont exclus |
| croissance, cagr | Variation relative sur un an. Taux composé SQL de 2015 à N égal à (CA N / CA 2015) puissance 1/(N−2015), moins un |
| ca_constant, croissance_reelle | CA multiplié par IPC 2025 / IPC de l’exercice, puis variation annuelle. IPC général algérien, série Banque mondiale FP.CPI.TOTL, base 2010. Approximation du pouvoir d’achat, sans mesure du prix des médicaments |
| marge_ebe, marge_ro, marge_net | EBE, résultat opérationnel ou résultat net divisés par le CA |
| charges_ca | Opposé de la somme signée achats, services, personnel et taxes, divisé par le CA. Cette sélection exclut les dotations |
| roa, roe, rotation_actif | Net / actif moyen, net / capitaux propres moyens incluant les minoritaires, CA / actif moyen |
| bfr_commercial, fonds_roulement | Stocks + clients − fournisseurs à la clôture. Le fonds de roulement net vaut actif courant − passif courant |
| intensite_capex | Acquisitions d’immobilisations / CA |
| dso | Créances clients moyennes × 365 / CA, faute de ventes à crédit ventilées |
| couverture_achats, delai_fournisseurs_proxy | Stocks moyens ou dettes fournisseurs moyennes × 365 / valeur absolue des achats consommés |
| cycle_proxy | DSO + couverture des achats − délai fournisseur approximatif. Les achats consommés diffèrent du coût des ventes et des achats à crédit. Aucun délai contractuel ni rotation exacte du stock ne peut être déduit |
| production_m, distribution_m, repartition_m | Millions de boîtes par activité. Une même boîte peut passer par plusieurs activités, donc les volumes ne sont pas additionnés |
| da_boite | CA de Biopharm Distribution avant éliminations / millions de boîtes distribuées, en DA par boîte |
| effet_volume, effet_unitaire | Pour q boîtes et u DA par boîte, (q N − q N−1) × u N−1 puis q N × (u N − u N−1). L’effet unitaire inclut la composition de la gamme et les conditions commerciales |
| contribution_pp | Variation des ventes d’une entité / CA consolidé précédent × 100. L’effet des éliminations complète la somme |
| scénario client | CA annuel × jours / 365. Encaissement anticipé hypothétique à rythme constant, sans incidence directe sur le résultat |

Les soldes moyens correspondent à la demi-somme des deux clôtures consécutives. Les comparaisons de marges sont en points de pourcentage. Le seuil de contrôle des écarts comptables est fixé à 2 M DA pour des tableaux à plusieurs postes arrondis. Les tests du jeu livré exigent au plus 1 M DA.
