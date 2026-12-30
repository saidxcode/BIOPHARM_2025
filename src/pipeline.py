"""Build the analytical snapshot from reviewed cells, preserving scope and signs."""

import csv
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = DATA / "processed"
BLOCKS = {
    "history": "ca ebe ro net",
    "income": "ca production_stockee achats services va personnel taxes ebe autres_produits autres_charges dotations reprises ro financier net part_groupe",
    "assets": "stocks clients liquidites actif_courant actif",
    "liabilities": "capitaux passif_long fournisseurs tresorerie_passive passif_courant",
    "flows": "flux_op capex_signe flux_inv flux_fin delta_cash",
    "sales": "Biopharm_SPA Distribution Biopure HHI Logistics Profam IMPSA Biormone Interwave Eliminations",
    "quarter": "ca ebe net capex",
}


def amount(s, unit):
    s = "".join(s.split()).replace(",", ".")
    if s in ("", "-"):
        return None
    n = Decimal(s.replace("(", "-").replace(")", ""))
    if unit == "DZD":
        n /= 1_000_000
    return int(n.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def build():
    sources = pd.read_csv(DATA / "source_register.csv").set_index("source")
    rows = []
    with open(DATA / "raw/observations.csv") as f:
        for r in csv.DictReader(f):
            unit = sources.loc[r["source"], "unit"]
            for metric, raw in zip(
                BLOCKS[r["block"]].split(), r["values"].split("|"), strict=True
            ):
                v = amount(raw, unit)
                if v is not None:
                    rows.append(
                        [r["period"], r["source"], r["page"], r["block"], metric, v]
                    )
    facts = pd.DataFrame(
        rows, columns=["period", "source", "page", "block", "metric", "mdzd"]
    )
    if facts.duplicated(["period", "metric"]).any():
        raise ValueError("Duplicate cell")
    sales = facts.query("block=='sales'").pivot(
        index="period", columns="metric", values="mdzd"
    )
    wide = facts.query("block!='sales'").pivot(
        index="period", columns="metric", values="mdzd"
    )
    a = wide.loc[wide.index.str.len() == 4].drop(columns="capex").copy()
    a.index = a.index.astype(int)
    a.index.name = "year"
    sales.index = sales.index.astype(int)
    sales.index.name = "year"
    a = a.join(pd.read_csv(DATA / "raw/cpi.csv").set_index("year"), validate="1:1")
    a["ca_constant"] = a.ca * a.cpi.loc[2025] / a.cpi
    a["croissance"] = 100 * a.ca.pct_change(fill_method=None)
    a["croissance_reelle"] = 100 * a.ca_constant.pct_change(fill_method=None)
    for m in ["ebe", "net", "ro"]:
        a["marge_" + m] = 100 * a[m] / a.ca
    a["bfr_commercial"] = a.stocks + a.clients - a.fournisseurs
    a["fonds_roulement"] = a.actif_courant - a.passif_courant
    a["capex"] = -a.pop("capex_signe")
    a["flux_apres_capex"] = a.flux_op - a.capex
    a["intensite_capex"] = 100 * a.capex / a.ca
    avg = a.rolling(2).mean()
    a["roa"] = 100 * a.net / avg.actif
    a["roe"] = 100 * a.net / avg.capitaux
    a["rotation_actif"] = a.ca / avg.actif
    a["dso"] = 365 * avg.clients / a.ca
    a["couverture_achats"] = 365 * avg.stocks / (-a.achats)
    a["delai_fournisseurs_proxy"] = 365 * avg.fournisseurs / (-a.achats)
    a["cycle_proxy"] = a.dso + a.couverture_achats - a.delai_fournisseurs_proxy
    a["charges_ca"] = -100 * (a.achats + a.services + a.personnel + a.taxes) / a.ca
    checks = pd.DataFrame(
        {
            "sales": a.ca - sales.sum(axis=1),
            "balance": a.actif - a.capitaux - a.passif_long - a.passif_courant,
            "va": a.va - a.ca - a.production_stockee - a.achats - a.services,
            "ebe": a.ebe - a.va - a.personnel - a.taxes,
            "ro": a.ro
            - a.ebe
            - a.autres_produits
            - a.autres_charges
            - a.dotations
            - a.reprises,
            "cash": a.delta_cash - a.flux_op - a.flux_fin - a.flux_inv,
        }
    ).loc[2022:]
    if checks.isna().any().any() or checks.abs().max().max() > 2:
        raise ValueError(checks)
    if (
        list(a.index) != list(range(2015, 2026))
        or a[["ca", "ebe", "net", "ro", "cpi"]].isna().any().any()
    ):
        raise ValueError("Incomplete history")
    volumes = pd.read_csv(DATA / "raw/volumes.csv").set_index("year")
    v = volumes[["production_m", "distribution_m", "repartition_m"]].copy()
    v["da_boite"] = sales.Distribution.reindex(v.index) / v.distribution_m
    v["effet_volume"] = v.distribution_m.diff() * v.da_boite.shift(1)
    v["effet_unitaire"] = v.da_boite.diff() * v.distribution_m
    a = a.join(v, validate="1:1")
    OUT.mkdir(exist_ok=True)
    interim = wide.loc[wide.index.str.len() > 4, ["ca", "ebe", "ro", "net", "capex"]]
    for name, frame in [
        ("annual", a),
        ("entities", sales),
        ("interim", interim),
        ("checks", checks),
    ]:
        frame.to_csv(OUT / (name + ".csv"), float_format="%.10g")
    facts.to_csv(OUT / "facts.csv", index=False)
    print(f"{len(facts)} observations en MDZD. Écarts de rapprochement :\n{checks}")
    return a


if __name__ == "__main__":
    build()
