CREATE SCHEMA IF NOT EXISTS biopharm;
SET search_path = biopharm, public;
CREATE TABLE IF NOT EXISTS sources (
  source text PRIMARY KEY, document text NOT NULL, date_ref text,
  unit text NOT NULL, url text NOT NULL, sha256 text
);
CREATE TABLE IF NOT EXISTS periods (
  period text PRIMARY KEY, yr int NOT NULL, frequency text NOT NULL
  CHECK (frequency IN ('FY','S1','T3')), UNIQUE(yr, frequency)
);
CREATE TABLE IF NOT EXISTS metrics (
  metric text PRIMARY KEY, family text NOT NULL
);
CREATE TABLE IF NOT EXISTS facts (
  period text REFERENCES periods, source text REFERENCES sources,
  page integer CHECK(page>0), block text NOT NULL,
  metric text REFERENCES metrics, mdzd numeric(18,2) NOT NULL,
  PRIMARY KEY (period,metric)
);
CREATE TABLE IF NOT EXISTS inflation (yr int PRIMARY KEY, cpi numeric NOT NULL CHECK(cpi>0));
CREATE INDEX IF NOT EXISTS fact_by_metric ON facts(metric,period);
CREATE TABLE IF NOT EXISTS volumes (
 yr int PRIMARY KEY, source text REFERENCES sources,
 production_page int, production_m numeric CHECK(production_m>0),
 distribution_page int, distribution_m numeric CHECK(distribution_m>0),
 repartition_page int, repartition_m numeric CHECK(repartition_m>0)
);
