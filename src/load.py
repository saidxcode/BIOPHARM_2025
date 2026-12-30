"""Transactional refresh of the dedicated biopharm schema."""

import os

import pandas as pd
import psycopg

from pipeline import DATA, OUT, ROOT, build


def load(dsn):
    a = build()
    with psycopg.connect(dsn) as conn:
        with conn.cursor() as c:
            files = sorted((ROOT / "sql").glob("*.sql"))
            c.execute(files[0].read_text())
            c.execute("TRUNCATE facts, periods, metrics, sources, inflation, volumes")
            for table, path in [
                ("sources", DATA / "source_register.csv"),
                ("volumes", DATA / "raw/volumes.csv"),
                ("inflation", DATA / "raw/cpi.csv"),
            ]:
                with c.copy(f"COPY {table} FROM STDIN WITH (FORMAT csv, HEADER)") as cp:
                    cp.write(path.read_bytes())
            c.execute("CREATE TEMP TABLE staging (LIKE facts) ON COMMIT DROP")
            with c.copy("COPY staging FROM STDIN WITH (FORMAT csv, HEADER)") as cp:
                cp.write((OUT / "facts.csv").read_bytes())
            c.execute("""INSERT INTO periods SELECT DISTINCT period,left(period,4)::int,
                         coalesce(nullif(split_part(period,'-',2),''),'FY') FROM staging""")
            c.execute("""INSERT INTO metrics SELECT DISTINCT metric,
                       CASE WHEN block='sales' THEN 'entites' ELSE 'groupe' END FROM staging""")
            c.execute("INSERT INTO facts SELECT * FROM staging")
            for path in files[1:]:
                c.execute(path.read_text())
                while True:
                    if c.description:
                        print(path.name, len(c.fetchall()), "rows")
                    if not c.nextset():
                        break
            c.execute("""SELECT yr,yoy,real_yoy,marge_ebe,marge_ro,marge_net,roa,roe,
                      charges_ca,bfr_commercial,fonds_roulement,flux_apres_capex,dso,
                      couverture_achats,delai_fournisseurs_proxy
                      FROM growth JOIN profit USING(yr) JOIN liquidity USING(yr)""")
            keys = ["croissance", "croissance_reelle"] + [
                d.name for d in c.description[3:]
            ]
            checked = 0
            for year, *vals in c.fetchall():
                for key, v in zip(keys, vals, strict=True):
                    expected = a.loc[year, key]
                    if (v is None) != pd.isna(expected) or (
                        v is not None and abs(float(v) - expected) > 1e-6
                    ):
                        raise ValueError((year, key, expected, v))
                    checked += v is not None
            c.execute("SELECT yr,sum(delta) FROM bridge GROUP BY yr")
            for y, delta in c.fetchall():
                if abs(float(delta) - a.ca.diff().loc[y]) > 1:
                    raise ValueError((y, delta))
            c.execute(
                "SELECT yr,volume_effect,unit_effect FROM distribution_mix WHERE yr>2023"
            )
            for y, v, u in c.fetchall():
                if (
                    abs(float(v) - a.loc[y, "effet_volume"]) > 1e-6
                    or abs(float(u) - a.loc[y, "effet_unitaire"]) > 1e-6
                ):
                    raise ValueError(y)
                checked += 2
            print("SQL/Python:", checked, "non-null comparisons OK")


if __name__ == "__main__":
    load(os.environ["DATABASE_URL"])
