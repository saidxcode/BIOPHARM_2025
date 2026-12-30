CREATE OR REPLACE VIEW profit AS
SELECT yr, 100*ebe/ca AS marge_ebe,100*ro/ca AS marge_ro,100*net/ca AS marge_net,
 100*net/((actif+lag(actif) OVER w)/2) AS roa,
 100*net/((capitaux+lag(capitaux) OVER w)/2) AS roe,
 100*(-achats-services-personnel-taxes)/ca AS charges_ca,
 ebe-lag(ebe) OVER w AS delta_ebe,
 reprises-lag(reprises) OVER w AS delta_reprises,
 ro-lag(ro) OVER w AS delta_ro
FROM annual WINDOW w AS (ORDER BY yr);
SELECT * FROM profit ORDER BY yr;
