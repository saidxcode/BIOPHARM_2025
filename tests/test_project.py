import sys
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from pipeline import OUT, amount, build


def test_transform():
    assert amount("(1 234,50)", "MDZD") == -1235
    assert amount("-", "MDZD") is None
    assert amount("51 042 777 621", "DZD") == 51043


def test_accounts():
    a = build()
    assert a.loc[2025, ["ca", "ebe", "ro", "net", "part_groupe"]].tolist() == [
        84197,
        13000,
        11407,
        9469,
        9413,
    ]
    assert a.loc[2025, "bfr_commercial"] - a.loc[2024, "bfr_commercial"] == 2032
    assert a.loc[2025, "flux_apres_capex"] == 6499
    assert round(a.loc[2025, "croissance_reelle"], 2) == -2.85
    assert pd.read_csv(OUT / "checks.csv", index_col=0).abs().max().max() <= 1
    e = pd.read_csv(OUT / "entities.csv", index_col=0)
    assert e.diff().loc[2025].sum() == -1260
    assert e.diff().loc[2025, "Eliminations"] == 3403
    assert pd.isna(pd.read_csv(OUT / "interim.csv", index_col=0).loc["2025-T3", "ca"])


def test_ui():
    app = AppTest.from_file(str(root / "dashboard/app.py"), default_timeout=25).run()
    assert not app.exception
    for year in [2025, 2024, 2023]:
        for page in app.radio[0].options:
            app.selectbox[0].select(year)
            app.radio[0].set_value(page).run()
            assert not app.exception
    app.slider[0].set_value(0).run()
    assert app.metric[-1].value == "0,0 M DA"


def test_bi():
    import base64
    import json
    import re

    p = root / "powerbi"
    model = json.loads((p / "Biopharm.SemanticModel/model.bim").read_text())["model"]
    tabs = {t["name"]: t for t in model["tables"]}
    for tab in tabs.values():
        cols = {c["name"].lower() for c in tab["columns"]}
        assert not cols.intersection(m["name"].lower() for m in tab["measures"])
        text = " ".join(tab["partitions"][0]["source"]["expression"])
        records = json.loads(
            base64.b64decode(re.search('FromText\\("([^"]+)"', text)[1])
        )
        assert all({k.lower() for k in row} == cols for row in records)
        if tab["name"] == "Annuel":
            assert [x["val_ca"] for x in records] == pd.read_csv(
                OUT / "annual.csv"
            ).ca.tolist()
    files = list(p.rglob("visual.json"))
    assert len(files) == 40
    for f in files:
        v = json.loads(f.read_text())["visual"]
        for role in v["query"]["queryState"].values():
            for projection in role["projections"]:
                kind, field = next(iter(projection["field"].items()))
                source = tabs[field["Expression"]["SourceRef"]["Entity"]]
                assert field["Property"] in [
                    c["name"] for c in source[kind.lower() + "s"]
                ]
