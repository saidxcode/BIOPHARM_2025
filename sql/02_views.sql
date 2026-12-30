CREATE OR REPLACE VIEW annual AS
SELECT yr, cpi,
  max(mdzd) FILTER (WHERE metric='achats') AS achats,
  max(mdzd) FILTER (WHERE metric='actif') AS actif,
  max(mdzd) FILTER (WHERE metric='actif_courant') AS actif_courant,
  max(mdzd) FILTER (WHERE metric='autres_charges') AS autres_charges,
  max(mdzd) FILTER (WHERE metric='autres_produits') AS autres_produits,
  max(mdzd) FILTER (WHERE metric='ca') AS ca,
  max(mdzd) FILTER (WHERE metric='capex_signe') AS capex_signe,
  max(mdzd) FILTER (WHERE metric='capitaux') AS capitaux,
  max(mdzd) FILTER (WHERE metric='clients') AS clients,
  max(mdzd) FILTER (WHERE metric='delta_cash') AS delta_cash,
  max(mdzd) FILTER (WHERE metric='dotations') AS dotations,
  max(mdzd) FILTER (WHERE metric='ebe') AS ebe,
  max(mdzd) FILTER (WHERE metric='financier') AS financier,
  max(mdzd) FILTER (WHERE metric='flux_fin') AS flux_fin,
  max(mdzd) FILTER (WHERE metric='flux_inv') AS flux_inv,
  max(mdzd) FILTER (WHERE metric='flux_op') AS flux_op,
  max(mdzd) FILTER (WHERE metric='fournisseurs') AS fournisseurs,
  max(mdzd) FILTER (WHERE metric='liquidites') AS liquidites,
  max(mdzd) FILTER (WHERE metric='net') AS net,
  max(mdzd) FILTER (WHERE metric='part_groupe') AS part_groupe,
  max(mdzd) FILTER (WHERE metric='passif_courant') AS passif_courant,
  max(mdzd) FILTER (WHERE metric='passif_long') AS passif_long,
  max(mdzd) FILTER (WHERE metric='personnel') AS personnel,
  max(mdzd) FILTER (WHERE metric='production_stockee') AS production_stockee,
  max(mdzd) FILTER (WHERE metric='reprises') AS reprises,
  max(mdzd) FILTER (WHERE metric='ro') AS ro,
  max(mdzd) FILTER (WHERE metric='services') AS services,
  max(mdzd) FILTER (WHERE metric='stocks') AS stocks,
  max(mdzd) FILTER (WHERE metric='taxes') AS taxes,
  max(mdzd) FILTER (WHERE metric='tresorerie_passive') AS tresorerie_passive,
  max(mdzd) FILTER (WHERE metric='va') AS va
FROM facts JOIN periods USING(period) JOIN inflation USING(yr)
WHERE frequency='FY' GROUP BY yr,cpi;

-- Comparaison sur périodes homogènes, avec déflateur national.
CREATE OR REPLACE VIEW growth AS
WITH history AS (
 SELECT *,lag(ca) OVER w AS base, lag(cpi) OVER w AS base_ipc,
   first_value(ca) OVER w AS initial, min(yr) OVER () AS start_year
 FROM annual WINDOW w AS (ORDER BY yr)
)
SELECT yr,ca, ca-base AS variation, 100*(ca/nullif(base,0)-1) AS yoy,
 100*(ca*base_ipc/nullif(base*cpi,0)-1) AS real_yoy,
 100*(power(ca/initial,1.0/nullif(yr-start_year,0))-1) AS cagr
FROM history;
