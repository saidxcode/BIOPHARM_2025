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
