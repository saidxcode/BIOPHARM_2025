"""Generate the FY2025 management review and its GitHub cover."""

import pandas as pd
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from pipeline import OUT, ROOT

a = pd.read_csv(OUT / "annual.csv", index_col=0)
e = pd.read_csv(OUT / "entities.csv", index_col=0)
r = ROOT / "reports"
r.mkdir(exist_ok=True)
c = canvas.Canvas(str(r / "business_analysis.pdf"), pagesize=(1024, 640), invariant=1)
c.setTitle("BIOPHARM | Revue de performance 2025")
c.setAuthor("saidxcode")
N, B, T, R, G, L, W, F = (
    "#182E29",
    "#406883",
    "#087456",
    "#AD4839",
    "#536A64",
    "#D6E2DA",
    "#FFFFFF",
    "#EFF5F0",
)


def txt(x, y, s, z=13, col=N, bold=False, end=False):
    font = "Helvetica-Bold" if bold else "Helvetica"
    c.setFont(font, z)
    c.setFillColor(HexColor(col))
    length = stringWidth(str(s), font, z)
    assert 0 <= (x - length if end else x) and (x if end else x + length) <= 1024, s
    (c.drawRightString if end else c.drawString)(x, 640 - y, str(s))


def box(x, y, w, h, col, radius=4):
    c.setFillColor(HexColor(col))
    c.roundRect(x, 640 - y - h, w, h, min(w / 2, h / 2, radius), stroke=0, fill=1)


def line(x, y, X, Y, col=L, w=1):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(w)
    c.line(x, 640 - y, X, 640 - Y)


def num(v, d=0):
    return f"{v:,.{d}f}".replace(",", " ").replace(".", ",")


def start(i, section, title, subtitle, ref):
    box(0, 0, 1024, 640, "#FCFDFB", 0)
    box(35, 17, 29, 29, "#104D3B", 9)
    for j, height in enumerate([7, 12, 17]):
        box(41 + j * 6, 40 - height, 4, height, W if j < 2 else "#ABDFAB")
    txt(75, 38, "Biopharm", 19, N, True)
    txt(182, 36, "ALGÉRIE     /     COMPTES CONSOLIDÉS", 10, G, True)
    tag = section.upper() + ("    ·    2025" if i != 5 else "")
    width = stringWidth(tag, "Helvetica-Bold", 10) + 30
    box(989 - width, 18, width, 26, "#E1F0E4", 13)
    txt(974, 35, tag, 10, T, True, True)
    txt(35, 88, title, 26, N, True)
    txt(35, 113, subtitle, 14, G)
    if i > 1:
        line(35, 134, 989, 134)
    line(35, 603, 989, 603)
    txt(35, 624, ref, 10, G)
    txt(989, 624, f"ÉTUDE INDÉPENDANTE      /      {i}   SUR   5", 10, G, True, True)


def note(title, s1, s2):
    box(35, 506, 954, 81, "#E6F2E9", 15)
    txt(53, 528, title, 13, T, True)
    txt(53, 551, s1, 13)
    txt(53, 571, s2, 13)


def table(x, y, w, head, rows, h=35):
    box(x, y, w, 30, "#17483B", 9)
    for j, title in enumerate(head):
        txt(
            x + 11
            if not j
            else x + w - 12 - (len(head) - 1 - j) * (w * 0.60 / (len(head) - 1)),
            y + 20,
            title,
            11,
            W,
            True,
            j > 0,
        )
    for i, row in enumerate(rows):
        yy = y + 30 + h * i
        if i % 2 == 0:
            box(x, yy, w, h, F)
        for j, v in enumerate(row):
            txt(
                x + 11
                if not j
                else x + w - 12 - (len(row) - 1 - j) * (w * 0.60 / (len(row) - 1)),
                yy + h * 0.65,
                v,
                12,
                N,
                i == len(rows) - 1,
                j > 0,
            )


def change(v):
    return ("+" if v > 0 else "") + num(v)


def lineplot(x, y, w, h, values, lim, labels):
    lo, hi = lim
    for t in range(lo, hi + 1, 10):
        yy = y + h - h * (t - lo) / (hi - lo)
        line(x, yy, x + w, yy)
        txt(x - 9, yy + 4, t, 10, G, end=True)
    for k, (series, color) in enumerate(values):
        pts = [
            (x + w * i / 10, y + h - h * (v - lo) / (hi - lo))
            for i, v in enumerate(series)
        ]
        for p, q in zip(pts, pts[1:]):
            line(*p, *q, color, 2.4)
        for i, (xx, yy) in enumerate(pts):
            c.setFillColor(HexColor(color))
            c.circle(xx, 640 - yy, 3, fill=1, stroke=0)
            if not k and i % 2 == 0:
                txt(xx - 12, y + h + 21, 2015 + i, 10, G)
        line(x + 190 * k, y - 24, x + 190 * k + 17, y - 24, color, 3)
        txt(x + 190 * k + 25, y - 20, labels[k], 11, G)


start(
    1,
    "Synthèse",
    "Le résultat opérationnel résiste malgré la baisse des ventes",
    "Les reprises de provisions et de pertes de valeur progressent de 1 379 M DA. Elles compensent le recul de l’EBE.",
    "Sources : BIOPHARM, exercices 2015–2025, rapport 2025 p. 36 et 39. Banque mondiale, IPC Algérie. 1 Md DA = 1 000 M DA.",
)
for i, (label, key) in enumerate(
    [
        ("CHIFFRE D’AFFAIRES", "ca"),
        ("EBE", "ebe"),
        ("RÉSULTAT OPÉRATIONNEL", "ro"),
        ("RÉSULTAT NET", "net"),
    ]
):
    x = 35 + i * 242
    box(x, 134, 228, 101, "#104D3B" if i == 0 else F, 16)
    ink, secondary = (N, G) if i else (W, "#D4EDDD")
    v = a[key].loc[2025]
    d = (v / a[key].loc[2024] - 1) * 100
    txt(x + 15, 157, label, 10, secondary, True)
    txt(x + 15, 192, num(v), 29, ink, True)
    txt(x + 113, 191, "M DA", 11, secondary)
    txt(
        x + 15,
        218,
        ("+" if d > 0 else "") + num(d, 2) + " %",
        12,
        (T if d > 0 else R) if i else "#FFCEB6",
        True,
    )
    txt(x + 78, 218, "sur un an", 11, secondary)
    spark = (a[key] - a[key].min()) / (a[key].max() - a[key].min())
    pts = [(x + 150 + j * 6, 213 - val * 29) for j, val in enumerate(spark)]
    for p, q in zip(pts, pts[1:]):
        line(*p, *q, T if i else "#AEE5B3", 1.7)
txt(35, 268, "Chiffre d’affaires sur onze exercices", 16, N, True)
lineplot(
    66,
    318,
    507,
    145,
    [(a.ca / 1000, B), (a.ca_constant / 1000, T)],
    (50, 110),
    ["Courant · Md DA", "En dinars de 2025 · Md DA"],
)
line(616, 256, 616, 486)
txt(642, 268, "Marges et trésorerie", 16, N, True)
table(
    642,
    290,
    347,
    ["Indicateur", "2024", "2025"],
    [
        ["Marge d’EBE", "16,68 %", "15,44 %"],
        ["Marge opérationnelle", "13,34 %", "13,55 %"],
        ["Marge nette", "11,23 %", "11,25 %"],
        ["Flux d’exploitation", "11 760", "9 723"],
        ["Flux après CAPEX", "9 154", "6 499"],
    ],
    32,
)
note(
    "Point de vigilance",
    "Les flux disponibles après acquisitions d’immobilisations reculent de 2 655 M DA. Le recul des flux opérationnels",
    "explique 2 037 M DA de cette baisse et la hausse des investissements les 618 M DA restants.",
)
c.showPage()
start(
    2,
    "Ventes",
    "Les ventes de Distribution et Biopure reculent de 3 844 M DA",
    "Les ventes brutes des entités reculent de 4 663 M DA. La baisse des éliminations internes atténue cet effet de 3 403 M DA.",
    "Source : BIOPHARM, rapports 2024 p. 25 et 2025 p. 24 et 49. Les écarts sont recalculés sur les deux colonnes annuelles arrondies.",
)
rows = []
for key in [
    "Distribution",
    "Biopure",
    "Biopharm_SPA",
    "IMPSA",
    "Logistics",
    "Profam",
    "HHI",
    "Biormone",
    "Eliminations",
]:
    v = e[key]
    rows.append(
        [key.replace("_", " "), num(v[2024]), num(v[2025]), change(v[2025] - v[2024])]
    )
table(
    35,
    151,
    516,
    ["Entité · M DA", "2024", "2025", "Écart"],
    rows + [["Groupe", "85 457", "84 197", "-1 260"]],
    30,
)
txt(587, 176, "Contribution à la variation · M DA", 15, N, True)
for i, k in enumerate(
    [
        "Biopure",
        "Distribution",
        "Profam",
        "IMPSA",
        "HHI",
        "Biormone",
        "Logistics",
        "Biopharm_SPA",
        "Eliminations",
    ]
):
    y = 208 + i * 31
    v = e[k][2025] - e[k][2024]
    w = v * 0.041
    txt(587, y + 3, k.replace("_", " "), 11, G)
    box(795 + min(0, w), y - 8, abs(w), 11, T if v > 0 else R)
    txt(984, y + 2, change(v), 11, N, True, True)
line(795, 190, 795, 471, G)
note(
    "Distribution livre 105 millions de boîtes, contre 101 millions en 2024",
    "La hausse du volume apporte environ 1 993 M DA, mais la baisse du CA moyen par boîte retranche 3 721 M DA.",
    "Vérifier la gamme vendue et les remises par canal avant toute décision de prix. Les volumes publiés sont arrondis.",
)
c.showPage()
start(
    3,
    "Rentabilité",
    "La marge d’EBE perd 1,24 point en un an",
    "La valeur ajoutée baisse de 789 M DA. Les charges de personnel augmentent de 448 M DA et les taxes de 21 M DA.",
    "Source : BIOPHARM, rapport 2025 p. 36. Les écarts sur montants arrondis peuvent différer des variations publiées de 1 M DA.",
)
txt(35, 173, "Variation du résultat opérationnel · M DA", 16, N, True)
txt(989, 173, "Échelle à partir de 9 500 M DA", 11, G, end=True)
Y = lambda n: 440 - (n - 9500) * 0.115
for t in [9500, 10000, 10500, 11000, 11500]:
    line(90, Y(t), 986, Y(t))
    txt(79, Y(t) + 4, num(t), 10, G, end=True)
v = 11398
for i, (lab, d) in enumerate(
    [
        ("2024", 11398),
        ("EBE", -1257),
        ("Produits divers", 126),
        ("Charges diverses", -68),
        ("Dotations", -170),
        ("Reprises", 1379),
        ("Arrondi", -1),
        ("2025", 11407),
    ]
):
    x = 104 + 111 * i
    startv, endv = (9500, d) if i in [0, 7] else (v, v + d)
    box(
        x,
        Y(max(startv, endv)),
        80,
        max(1, abs(Y(startv) - Y(endv))),
        B if i in [0, 7] else T if d > 0 else R,
    )
    txt(x + 40 - stringWidth(lab, "Helvetica", 11) / 2, 465, lab, 11, G)
    val = num(d) if i in [0, 7] else change(d)
    txt(
        x + 40 - stringWidth(val, "Helvetica-Bold", 12) / 2,
        Y(max(startv, endv)) - 9,
        val,
        12,
        N,
        True,
    )
    v = endv
    if i < 7:
        line(x + 80, Y(v), x + 111, Y(v), G)
note(
    "Qualité du résultat",
    "Le résultat opérationnel augmente de 9 M DA sur les valeurs affichées. Pour le budget, isoler les reprises selon leur",
    "origine et leur fréquence. Suivre séparément la marge d’EBE et les reprises validées par la direction financière.",
)
c.showPage()
start(
    4,
    "Exploitation",
    "La baisse des dettes fournisseurs accroît le besoin de financement",
    "Le besoin en fonds de roulement commercial augmente de 2 032 M DA malgré la diminution des créances clients.",
    "Source : BIOPHARM, rapport 2025 p. 37–39. Le BFR commercial couvre uniquement les stocks, les clients et les fournisseurs.",
)
table(
    35,
    160,
    535,
    ["Poste · M DA", "2024", "2025", "Écart"],
    [
        ["Stocks nets", "24 001", "24 286", "+285"],
        ["Créances clients", "27 120", "26 253", "-867"],
        ["Dettes fournisseurs", "20 281", "17 667", "-2 614"],
        ["BFR commercial", "30 840", "32 872", "+2 032"],
        ["Fonds de roulement net", "33 240", "28 735", "-4 505"],
        ["Flux opérationnel", "11 760", "9 723", "-2 037"],
        ["Investissements", "2 606", "3 224", "+618"],
        ["Flux après CAPEX", "9 154", "6 499", "-2 655"],
    ],
    36,
)
txt(603, 182, "Effet sur le besoin de financement", 16, N, True)
for i, (lab, v) in enumerate(
    [
        ("Baisse des dettes fournisseurs", 2614),
        ("Hausse des stocks", 285),
        ("Baisse des créances clients", -867),
    ]
):
    y = 223 + 73 * i
    txt(603, y, lab, 13, G)
    txt(987, y, change(v), 14, N, True, True)
    box(689 + min(0, v * 0.095), y + 12, abs(v * 0.095), 15, R if v > 0 else T)
for i in range(3):
    line(689, 232 + 73 * i, 689, 254 + 73 * i, G)
txt(602, 436, "+2 032 M DA", 23, N, True)
txt(603, 462, "de financement commercial supplémentaire", 12, G)
note(
    "Décision de trésorerie",
    "Comparer le calendrier de règlement des fournisseurs aux encaissements attendus sur treize semaines. La baisse d’un",
    "solde à la clôture peut tenir au calendrier des achats. Les comptes annuels seuls ne permettent pas de trancher.",
)
c.showPage()
start(
    5,
    "Suivi 2026",
    "Au premier semestre 2026, les ventes reprennent plus vite que l’EBE",
    "Le chiffre d’affaires progresse de 7,73 % sur un an, contre 4,60 % pour l’EBE. La marge d’EBE passe de 14,94 % à 14,50 %.",
    "Sources : rapport semestriel de juin 2026 p. 15 et information financière T3 2026 p. 1. Comparaisons à période identique.",
)
table(
    35,
    162,
    540,
    ["Indicateur · M DA", "S1 2025", "S1 2026", "Écart"],
    [
        ["Chiffre d’affaires", "40 881", "44 042", "+3 161"],
        ["EBE", "6 107", "6 388", "+281"],
        ["Résultat opérationnel", "4 916", "4 999", "+83"],
        ["Résultat net", "3 970", "4 267", "+297"],
    ],
    32,
)
table(
    35,
    346,
    540,
    ["Indicateur · M DA", "T3 2025", "T3 2026", "Écart"],
    [
        ["Chiffre d’affaires", "n.d.", "23 348", "n.d."],
        ["EBE", "3 044", "3 205", "+161"],
        ["Résultat net", "2 740", "2 930", "+190"],
    ],
    31,
)
txt(612, 182, "Scénario de recouvrement", 16, N, True)
txt(612, 210, "À ventes 2025 constantes, un jour représente", 13, G)
txt(612, 233, "230,7 M DA de chiffre d’affaires.", 13, G)
for i, days in enumerate([1, 3, 5, 10]):
    y = 278 + i * 46
    txt(612, y, f"{days} j", 12, N, True)
    box(660, y - 12, days * 22, 14, T)
    txt(983, y, num(84197 * days / 365, 1) + " M DA", 12, N, True, True)
txt(612, 471, "Hypothèse de liquidité, sans effet direct sur le bénéfice.", 11, G)
note(
    "Suivi de gestion",
    "Ventiler les retards par ancienneté et par client avant de fixer un objectif de recouvrement. Comparer les marges à période",
    "identique. Le communiqué du T3 ne chiffre pas le CA du T3 2025 en valeur absolue. Aucune extrapolation annuelle.",
)
c.showPage()
c.save()
with pymupdf.open(r / "business_analysis.pdf") as doc:
    cover = pymupdf.open()
    cover.insert_pdf(doc, from_page=0, to_page=0)
    cover.save(r / "executive_summary.pdf", garbage=4, deflate=True, no_new_id=True)
    doc[0].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5)).save(r / "overview.png")
