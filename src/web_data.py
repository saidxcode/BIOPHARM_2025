"""Publish a self-contained snapshot for the static dashboard."""

import json
import shutil
from pipeline import ROOT, DATA, OUT
import pandas as pd

web = ROOT / "web"
public = web / "public"
public.mkdir(exist_ok=True)
bundle = {}
for name in ("annual", "entities", "interim", "facts"):
    df = pd.read_csv(OUT / f"{name}.csv")
    bundle[name] = json.loads(df.to_json(orient="records", double_precision=10))
    shutil.copyfile(OUT / f"{name}.csv", public / f"{name}.csv")
bundle["sources"] = (
    pd.read_csv(DATA / "source_register.csv").set_index("source").url.to_dict()
)
(web / "snapshot.json").write_text(
    json.dumps(bundle, ensure_ascii=False, indent=2) + "\n"
)
for name in ("business_analysis", "executive_summary"):
    shutil.copyfile(ROOT / "reports" / (name + ".pdf"), public / (name + ".pdf"))
