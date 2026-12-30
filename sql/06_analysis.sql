-- Vérifier la contribution des entités et isoler les écarts d'arrondi.
SELECT yr, variation, sum(delta) AS somme_contributions, variation-sum(delta) AS ecart
FROM bridge JOIN growth USING(yr) GROUP BY yr,variation ORDER BY yr;
-- Comparer chaque période intermédiaire à sa seule homologue.
WITH comparisons AS (
 SELECT yr, frequency,metric,mdzd,lag(mdzd) OVER (PARTITION BY frequency,metric ORDER BY yr) AS prior
 FROM facts JOIN periods USING(period) WHERE frequency<>'FY'
)
SELECT *,100*(mdzd/nullif(prior,0)-1) AS yoy FROM comparisons WHERE yr=2026;
-- Sensibilité du besoin de trésorerie à cinq jours de ventes.
SELECT yr, round(ca*5/365,1) AS cinq_jours_mdzd FROM annual ORDER BY yr;
-- Décomposition exacte à partir des volumes arrondis de Distribution.
CREATE OR REPLACE VIEW distribution_mix AS
WITH vals AS (
 SELECT yr,distribution_m AS q,mdzd AS revenue,mdzd/distribution_m AS unit_value
 FROM volumes JOIN facts ON period=yr::text AND metric='Distribution'
), d AS (
 SELECT *, lag(q) OVER w AS q0,lag(unit_value) OVER w AS u0
 FROM vals WINDOW w AS (ORDER BY yr)
)
SELECT yr,q,unit_value,(q-q0)*u0 AS volume_effect,
       (unit_value-u0)*q AS unit_effect FROM d;
SELECT * FROM distribution_mix ORDER BY yr;
