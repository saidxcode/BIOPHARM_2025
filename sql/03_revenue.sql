-- Les montants des filiales incluent des opérations internes.
CREATE OR REPLACE VIEW bridge AS
WITH src AS (
 SELECT yr,metric,mdzd FROM facts JOIN periods USING(period)
 WHERE block='sales' AND frequency='FY'
), pairs AS (
 SELECT coalesce(a.yr,b.yr+1) AS yr,coalesce(a.metric,b.metric) AS entity,
        b.mdzd AS previous,a.mdzd AS current_amount,
        coalesce(a.mdzd,0)-coalesce(b.mdzd,0) AS delta
 FROM src a FULL JOIN src b ON a.metric=b.metric AND a.yr=b.yr+1
)
SELECT p.*, 100*p.delta/nullif(g.ca-g.variation,0) AS contribution_pp,
       dense_rank() OVER(PARTITION BY p.yr ORDER BY abs(p.delta) DESC) AS impact_rank
FROM pairs p JOIN growth g USING(yr) WHERE p.yr BETWEEN 2023 AND 2025;
SELECT * FROM bridge ORDER BY yr DESC,impact_rank;
