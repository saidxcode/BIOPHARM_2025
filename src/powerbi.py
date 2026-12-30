"""Build a self-contained Power BI project from the validated CSV snapshot."""

import base64
import hashlib
import json

import pandas as pd

from pipeline import OUT, ROOT

P = ROOT / "powerbi"
R = P / "Biopharm.Report"
S = P / "Biopharm.SemanticModel"
D = R / "definition"
BASE = "https://developer.microsoft.com/json-schemas/fabric/item/"


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def schema(path, version):
    return BASE + path + "/" + version + "/schema.json"


def ident(s):
    return hashlib.sha256(s.encode()).hexdigest()[:20]


write(
    P / "Biopharm.pbip",
    {
        "version": "1.0",
        "artifacts": [{"report": {"path": "Biopharm.Report"}}],
        "settings": {"enableAutoRecovery": True},
    },
)
write(
    R / "definition.pbir",
    {
        "$schema": schema("report/definitionProperties", "2.0.0"),
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../Biopharm.SemanticModel"}},
    },
)
write(
    S / "definition.pbism",
    {
        "$schema": schema("semanticModel/definitionProperties", "1.0.0"),
        "version": "1.0",
        "settings": {},
    },
)
write(
    D / "version.json",
    {
        "$schema": schema("report/definition/versionMetadata", "1.0.0"),
        "version": "2.0.0",
    },
)
theme = {
    "name": "Revue Biopharm",
    "dataColors": ["#406883", "#087456", "#586E69", "#AD4839", "#182E29"],
    "background": "#FFFFFF",
    "foreground": "#182E29",
    "tableAccent": "#087456",
    "good": "#087456",
    "bad": "#AD4839",
    "neutral": "#586E69",
}
write(R / "StaticResources/RegisteredResources/Biopharm.json", theme)
write(
    D / "report.json",
    {
        "$schema": schema("report/definition/report", "2.0.0"),
        "themeCollection": {
            "customTheme": {
                "name": "Biopharm.json",
                "reportVersionAtImport": "5.59",
                "type": "RegisteredResources",
            }
        },
        "resourcePackages": [
            {
                "name": "RegisteredResources",
                "type": "RegisteredResources",
                "items": [
                    {
                        "name": "Biopharm.json",
                        "path": "Biopharm.json",
                        "type": "CustomTheme",
                    }
                ],
            }
        ],
    },
)

a = pd.read_csv(OUT / "annual.csv")
e = pd.read_csv(OUT / "entities.csv", index_col=0)
delta = e.fillna(0).diff()
entities = pd.DataFrame(
    [
        {
            "year": int(y),
            "entite": k,
            "montant": e.loc[y, k],
            "variation": delta.loc[y, k],
        }
        for y in e.index
        for k in e.columns
        if not pd.isna(e.loc[y, k]) or delta.loc[y, k] != 0
    ]
)
interim = pd.read_csv(OUT / "interim.csv")
formats = {"money": "#,0;(#,0);0", "ratio": "0.00%;(0.00%);0.00%", "days": "0.0"}
measures = {}


def measure(name, expr, fmt="money", table="Annuel"):
    measures[name] = (table, expr, formats[fmt])


for k, label in {
    "ca": "CA",
    "ebe": "EBE",
    "ro": "Résultat opérationnel",
    "net": "Résultat net",
    "ca_constant": "CA constant 2025",
    "flux_op": "Flux opérationnel",
    "capex": "Investissements",
    "flux_apres_capex": "Solde après CAPEX",
    "bfr_commercial": "BFR commercial",
    "fonds_roulement": "Fonds de roulement",
    "reprises": "Reprises",
    "effet_volume": "Effet volume",
    "effet_unitaire": "Effet unitaire",
    "stocks": "Stocks nets",
    "clients": "Clients nets",
    "fournisseurs": "Dettes fournisseurs",
    "personnel": "Personnel signé",
}.items():
    measure(
        label,
        f"VAR y = MAX(Annuel[year]) RETURN CALCULATE(MAX(Annuel[val_{k}]), Annuel[year] = y)",
    )
for label, k in [
    ("Marge EBE", "EBE"),
    ("Marge opérationnelle", "Résultat opérationnel"),
    ("Marge nette", "Résultat net"),
]:
    measure(label, f"DIVIDE([{k}], [CA])", "ratio")
measure(
    "CA précédent",
    "VAR y = MAX(Annuel[year]) RETURN CALCULATE([CA], FILTER(ALL(Annuel), Annuel[year] = y - 1))",
)
measure("Croissance du CA", "DIVIDE([CA] - [CA précédent], [CA précédent])", "ratio")
measure("Cinq jours de ventes", "DIVIDE(5 * [CA],365)")
measure("Ventes après éliminations", "SUM(Entites[montant])", table="Entites")
measure("Contribution", "SUM(Entites[variation])", table="Entites")
for c, name in [
    ("ca", "Ventes intermédiaires"),
    ("net", "Net intermédiaire"),
    ("ebe", "EBE intermédiaire"),
]:
    measure(name, f"SELECTEDVALUE(Periodes[{c}])", table="Periodes")
for k, label in [
    ("dso", "Jours clients"),
    ("couverture_achats", "Couverture des stocks"),
    ("delai_fournisseurs_proxy", "Jours fournisseurs estimés"),
]:
    measure(label, f"SELECTEDVALUE(Annuel[val_{k}])", "days")


def model_table(name, frame):
    cols = []
    types = []
    for key in frame.columns:
        typ = (
            "string"
            if key in ["entite", "period"]
            else "int64"
            if key == "year"
            else "double"
        )
        cols.append(
            {"name": key, "sourceColumn": key, "dataType": typ, "summarizeBy": "none"}
        )
        types.append(
            '{"'
            + key
            + '", '
            + {"string": "type text", "int64": "Int64.Type", "double": "type number"}[
                typ
            ]
            + "}"
        )
    payload = base64.b64encode(
        frame.to_json(orient="records", double_precision=12).encode()
    ).decode()
    m = (
        f'let\n    Source = Table.FromRecords(Json.Document(Binary.FromText("{payload}", BinaryEncoding.Base64))),\n    Typed = Table.TransformColumnTypes(Source, {{'
        + ", ".join(types)
        + '}, "en-US")\nin\n    Typed'
    )
    return {
        "name": name,
        "columns": cols,
        "measures": [
            {"name": k, "expression": ex, "formatString": fmt}
            for k, (tab, ex, fmt) in measures.items()
            if tab == name
        ],
        "partitions": [
            {
                "name": name,
                "mode": "import",
                "source": {"type": "m", "expression": m.splitlines()},
            }
        ],
    }


write(
    S / "model.bim",
    {
        "compatibilityLevel": 1567,
        "model": {
            "culture": "fr-FR",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": [
                model_table(
                    "Annuel",
                    a.rename(columns=lambda k: k if k == "year" else "val_" + k),
                ),
                model_table("Entites", entities),
                model_table("Periodes", interim),
            ],
            "relationships": [
                {
                    "name": "5a1bf602-14a4-418e-9b2d-94492d511607",
                    "fromTable": "Entites",
                    "fromColumn": "year",
                    "toTable": "Annuel",
                    "toColumn": "year",
                }
            ],
        },
    },
)
(P / "measures.dax").write_text(
    "DEFINE\n"
    + "\n".join(
        f"    MEASURE '{tab}'[{k}] = {expr}" for k, (tab, expr, fmt) in measures.items()
    )
    + '\nEVALUATE SUMMARIZECOLUMNS(Annuel[year], "CA annuel", [CA], "Marge", [Marge EBE])\n'
)


def field(key):
    if key in measures:
        tab = measures[key][0]
        kind = "Measure"
        col = key
    else:
        tab, col = key.split(".")
        kind = "Column"
    return {
        "field": {
            kind: {"Expression": {"SourceRef": {"Entity": tab}}, "Property": col}
        },
        "queryRef": tab + "." + col,
    }


def lit(val):
    return {"expr": {"Literal": {"Value": val}}}


def plot(page, num, kind, title, fields, x, y, w, h):
    uid = ident(page + str(num))
    query = {
        role: {"projections": [field(k) for k in keys]} for role, keys in fields.items()
    }
    v = {
        "visualType": kind,
        "query": {"queryState": query},
        "visualContainerObjects": {
            "background": [
                {
                    "properties": {
                        "show": lit("true"),
                        "color": {
                            "solid": {
                                "color": lit("'#F0F7F2'" if num < 4 else "'#FFFFFF'")
                            }
                        },
                        "transparency": lit("0D"),
                    }
                }
            ],
            "border": [
                {
                    "properties": {
                        "show": lit("true"),
                        "radius": lit("16D"),
                        "color": {"solid": {"color": lit("'#DBE6DE'")}},
                    }
                }
            ],
            "title": [
                {
                    "properties": {
                        "show": lit("true"),
                        "text": lit("'" + title.replace("'", "''") + "'"),
                        "fontSize": lit("12D" if num < 5 else "13D"),
                        "fontColor": {"solid": {"color": lit("'#184C3A'")}},
                        "bold": lit("true"),
                        "titleWrap": lit("true"),
                    }
                }
            ],
        },
    }
    write(
        D / "pages" / page / "visuals" / uid / "visual.json",
        {
            "$schema": schema("report/definition/visualContainer", "2.1.0"),
            "name": uid,
            "position": {
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "z": num,
                "tabOrder": num,
            },
            "visual": v,
        },
    )


pages = [
    (
        "Synthèse",
        ("Ventes à prix courants et constants · M DA", ["CA", "CA constant 2025"]),
        ("Marges du groupe", ["Marge EBE", "Marge opérationnelle", "Marge nette"]),
        ["CA", "Croissance du CA", "EBE", "Résultat opérationnel", "Résultat net"],
    ),
    (
        "Ventes",
        ("Distribution · effets en M DA", ["Effet volume", "Effet unitaire"]),
        ("Variation par entité, éliminations incluses · M DA", ["Contribution"]),
        ["Ventes après éliminations", "Contribution"],
    ),
    (
        "Rentabilité",
        (
            "Du surplus au résultat · M DA",
            ["EBE", "Résultat opérationnel", "Résultat net"],
        ),
        ("Reprises et personnel signé · M DA", ["Reprises", "Personnel signé"]),
        ["Marge EBE", "Marge opérationnelle", "Marge nette", "Reprises"],
    ),
    (
        "Exploitation",
        (
            "Besoin commercial et fonds de roulement · M DA",
            ["BFR commercial", "Fonds de roulement"],
        ),
        (
            "Délais estimés · jours",
            ["Jours clients", "Jours fournisseurs estimés", "Couverture des stocks"],
        ),
        ["Stocks nets", "Clients nets", "Dettes fournisseurs", "BFR commercial"],
    ),
    (
        "Trésorerie et suivi 2026",
        (
            "Investissement et flux · M DA",
            ["Flux opérationnel", "Investissements", "Solde après CAPEX"],
        ),
        ("Sensibilité à cinq jours de ventes · M DA", ["Cinq jours de ventes"]),
        ["Ventes intermédiaires", "EBE intermédiaire", "Net intermédiaire"],
    ),
]
cards = [
    ["CA", "Croissance du CA", "EBE", "Résultat net"],
    ["CA", "Croissance du CA", "Effet volume", "Effet unitaire"],
    ["Marge EBE", "Marge opérationnelle", "Marge nette", "Reprises"],
    ["BFR commercial", "Fonds de roulement", "Flux opérationnel", "Investissements"],
    [
        "Flux opérationnel",
        "Investissements",
        "Solde après CAPEX",
        "Cinq jours de ventes",
    ],
]
order = []
for i, (title, left, right, table) in enumerate(pages):
    page = ident(title)
    order.append(page)
    write(
        D / "pages" / page / "page.json",
        {
            "$schema": schema("report/definition/page", "2.0.0"),
            "name": page,
            "displayName": title,
            "displayOption": "FitToPage",
            "width": 1280,
            "height": 720,
        },
    )
    for j, k in enumerate(cards[i]):
        plot(
            page,
            j,
            "card",
            k + ("" if k.startswith(("Croissance", "Marge")) else " · M DA"),
            {"Values": [k]},
            24 + 249 * j,
            10,
            236,
            115,
        )
    plot(page, 4, "slicer", "Exercice", {"Values": ["Annuel.year"]}, 1020, 10, 235, 116)
    left_width = [723, 476, 683, 624, 695][i]
    chart_height = [319, 305, 335, 315, 327][i]
    for j, (caption, ys) in enumerate([left, right]):
        by_entity = i == 1 and j == 1
        plot(
            page,
            5 + j,
            "clusteredBarChart"
            if by_entity
            else "clusteredColumnChart"
            if (i, j) in {(1, 0), (2, 1), (3, 0), (4, 1)}
            else "lineChart",
            caption,
            {"Category": ["Entites.entite" if by_entity else "Annuel.year"], "Y": ys},
            22 + (left_width + 18) * j,
            144,
            1216 - left_width if j else left_width,
            chart_height,
        )
    keys = (
        ["Annuel.year", "Entites.entite"]
        if i == 1
        else ["Periodes.period"]
        if i == 4
        else ["Annuel.year"]
    )
    plot(
        page,
        7,
        "tableEx",
        "Actualité intermédiaire · indépendante du filtre annuel"
        if i == 4
        else title + " · montants en M DA",
        {"Values": keys + table},
        22,
        161 + chart_height,
        1234,
        541 - chart_height,
    )
write(
    D / "pages/pages.json",
    {
        "$schema": schema("report/definition/pagesMetadata", "1.0.0"),
        "pageOrder": order,
        "activePageName": order[0],
    },
)
