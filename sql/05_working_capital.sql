-- Indicateurs parallèles en jours de ventes et d'achats consommés.
CREATE OR REPLACE VIEW liquidity AS
SELECT yr, stocks+clients-fournisseurs AS bfr_commercial,
 actif_courant-passif_courant AS fonds_roulement,
 flux_op+capex_signe AS flux_apres_capex,
 365*(clients+lag(clients) OVER w)/(2*ca) AS dso,
 -365*(stocks+lag(stocks) OVER w)/(2*achats) AS couverture_achats,
 -365*(fournisseurs+lag(fournisseurs) OVER w)/(2*achats) AS delai_fournisseurs_proxy
FROM annual WINDOW w AS (ORDER BY yr);
SELECT *, dso+couverture_achats-delai_fournisseurs_proxy AS cycle_proxy
FROM liquidity WHERE bfr_commercial IS NOT NULL ORDER BY yr;
