from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Biopharm | Revue de performance", layout="wide")
root = Path(__file__).resolve().parents[1] / "data"
data = root / "processed"
annual = pd.read_csv(data / "annual.csv", index_col="year")
entities = pd.read_csv(data / "entities.csv", index_col="year")
interim = pd.read_csv(data / "interim.csv", index_col="period")
navy, blue, teal, red, grey = "#182E29", "#406883", "#087456", "#AD4839", "#586E69"


def fr(x, d=0):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def show(fig, title):
    st.subheader(title)
    fig.update_layout(
        height=335,
        margin=dict(t=38, r=18, l=8, b=14),
        font=dict(color=navy, size=13),
        separators=", ",
        plot_bgcolor="white",
        legend=dict(orientation="h", y=1.14),
        hovermode="x unified",
    )
    fig.update_yaxes(gridcolor="#DDE7E1", zerolinecolor=grey)
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def lines(frame, title, divisor=1):
    chart = go.Figure()
    for (name, series), color in zip(frame.items(), [blue, teal, red, grey]):
        chart.add_scatter(
            x=frame.index,
            y=series / divisor,
            name=name,
            mode="lines+markers",
            line=dict(color=color, width=3),
            hovertemplate="%{y:,.2f}",
        )
    chart.update_xaxes(dtick=1)
    show(chart, title)


def bars(s, title):
    s = s.sort_values()
    fig = go.Figure(
        go.Bar(
            x=s.values,
            y=s.index,
            orientation="h",
            marker_color=[teal if v >= 0 else red for v in s],
            text=[fr(v) for v in s],
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig.update_xaxes(
        range=[min(0, s.min()) * 1.35, max(0, s.max()) * 1.35], gridcolor="#DDE7E1"
    )
    show(fig, title)


st.markdown("**BIOPHARM**　 /　 ANALYSE INDÉPENDANTE　 ·　 ALGÉRIE")
pages = ["Synthèse", "Ventes", "Rentabilité", "Exploitation", "Décisions"]
left, right = st.columns([5, 1])
page = left.radio("Vue", pages, horizontal=True, label_visibility="collapsed")
year = right.selectbox("Exercice", [2025, 2024, 2023], label_visibility="collapsed")
a, b = annual.loc[year], annual.loc[year - 1]
hist = annual.loc[:year]
st.caption(
    f"Comptes consolidés · Exercice {year} comparé à {year - 1} · Montants en millions de dinars algériens (M DA)"
)
metrics = [
    ("Chiffre d’affaires", "ca"),
    ("EBE", "ebe"),
    ("Résultat opérationnel", "ro"),
    ("Résultat net", "net"),
]
for col, (label, key) in zip(st.columns(4), metrics):
    col.metric(label, fr(a[key]), fr((a[key] / b[key] - 1) * 100, 2) + " %")
st.divider()
if page == "Synthèse":
    st.header(
        {
            2025: "Les reprises de provisions compensent le recul de l’EBE",
            2024: "L’EBE progresse plus vite que les ventes",
            2023: "Le résultat opérationnel augmente malgré la baisse des ventes",
        }[year]
    )
    l, r = st.columns(2)
    with l:
        lines(
            hist[["ca", "ca_constant"]].rename(
                columns={"ca": "Courant", "ca_constant": "Constant 2025"}
            ),
            "Chiffre d’affaires · Md DA",
            1000,
        )
    with r:
        lines(
            hist[["marge_ebe", "marge_ro", "marge_net"]].rename(
                columns={
                    "marge_ebe": "EBE",
                    "marge_ro": "Opérationnelle",
                    "marge_net": "Nette",
                }
            ),
            "Marges du groupe · %",
        )
    st.info(
        f"Variation du CA à prix courants de {fr(a.croissance, 2)} %, contre {fr(a.croissance_reelle, 2)} % après correction par l’IPC général algérien. Cet indice ne mesure pas les volumes de médicaments."
    )
elif page == "Ventes":
    st.header("Des ventes des filiales au chiffre d’affaires du groupe")
    x = entities.loc[[year - 1, year]].T.dropna(how="all")
    x["Écart"] = x[year].fillna(0) - x[year - 1].fillna(0)
    x["Effet (points)"] = 100 * x["Écart"] / b.ca
    l, r = st.columns(2)
    with l:
        bars(x["Écart"], "Variation par entité · M DA")
    with r:
        st.subheader("Rapprochement de la note 17")
        st.dataframe(x.round(2).rename(columns=str), width="stretch")
    st.caption(
        "Les éliminations annulent les ventes internes. Un tiret pour Interwave ne contribue pas au total. Les écarts calculés sur les montants publiés peuvent différer de 1 M DA."
    )
    st.write(
        f"Variation consolidée de {fr(a.ca - b.ca)} M DA, dont {fr(x.loc['Eliminations', 'Écart'])} M DA liés aux éliminations. Les ventes par entité incluent des flux internes."
    )
    st.subheader("Distribution · volumes et chiffre d’affaires par boîte")
    st.dataframe(
        hist.loc[
            2023:, ["distribution_m", "da_boite", "effet_volume", "effet_unitaire"]
        ]
        .rename(
            columns={
                "distribution_m": "Millions de boîtes",
                "da_boite": "DA / boîte",
                "effet_volume": "Effet volume (M DA)",
                "effet_unitaire": "Effet unitaire (M DA)",
            }
        )
        .round(2),
        width="stretch",
    )
    st.caption(
        "Le CA par boîte dépend de la gamme, des prix et des remises. Les volumes sont arrondis. Aucun effet de prix pur ne peut être isolé."
    )
elif page == "Rentabilité":
    st.header("Comment évolue le résultat opérationnel ?")
    steps = ["ebe", "autres_produits", "autres_charges", "dotations", "reprises"]
    delta = (a - b)[steps].tolist()
    residual = a.ro - b.ro - sum(delta)
    fig = go.Figure(
        go.Waterfall(
            x=[
                str(year - 1),
                "EBE",
                "Autres produits",
                "Autres charges",
                "Dotations",
                "Reprises",
                "Arrondi",
                str(year),
            ],
            measure=["absolute"] + ["relative"] * 6 + ["total"],
            y=[b.ro] + delta + [residual, 0],
            text=[fr(v) for v in [b.ro] + delta + [residual, a.ro]],
            textposition="outside",
            increasing={"marker": {"color": teal}},
            decreasing={"marker": {"color": red}},
            totals={"marker": {"color": blue}},
        )
    )
    fig.update_yaxes(
        range=[
            min([b.ro] + list(b.ro + pd.Series(delta).cumsum())) - 500,
            max(a.ro, b.ro) + 800,
        ]
    )
    show(fig, "Passage du résultat opérationnel N−1 à N · M DA · axe tronqué")
    st.dataframe(
        hist.loc[
            2022:,
            ["achats", "services", "personnel", "taxes", "charges_ca", "roa", "roe"],
        ]
        .rename(
            columns={
                "charges_ca": "Charges / CA (%)",
                "roa": "ROA (%)",
                "roe": "ROE (%)",
            }
        )
        .round(2),
        width="stretch",
    )
    st.caption(
        "Les reprises sont des écritures comptables. Vérifier leur caractère récurrent avant de construire un budget."
    )
elif page == "Exploitation":
    st.header("Stocks, délais et financement du cycle commercial")
    l, r = st.columns(2)
    with l:
        bars(
            pd.Series(
                {
                    "Stocks": a.stocks - b.stocks,
                    "Clients": a.clients - b.clients,
                    "Fournisseurs (effet inverse)": b.fournisseurs - a.fournisseurs,
                }
            ),
            "Contributions au BFR commercial · M DA",
        )
    with r:
        lines(
            hist.loc[2022:, ["flux_op", "capex", "flux_apres_capex"]].rename(
                columns={
                    "flux_op": "Flux opérationnel",
                    "capex": "Investissement",
                    "flux_apres_capex": "Solde",
                }
            ),
            "Trésorerie et investissement · M DA",
        )
    st.write(
        f"Le BFR commercial passe de {fr(b.bfr_commercial)} à {fr(a.bfr_commercial)} M DA. Le fonds de roulement net atteint {fr(a.fonds_roulement)} M DA."
    )
    st.dataframe(
        hist.loc[
            2023:,
            ["dso", "couverture_achats", "delai_fournisseurs_proxy", "cycle_proxy"],
        ].round(1),
        width="stretch",
    )
    st.caption(
        "Jours calculés sur soldes moyens. Les achats consommés servent de référence pour les stocks et les fournisseurs. Ces estimations ne représentent pas les délais contractuels."
    )
else:
    st.header("Quelle trésorerie représente un jour de ventes ?")
    days = st.slider("Hypothèse de réduction du délai client (jours)", 0, 15, 5)
    st.metric("Trésorerie potentiellement libérée", fr(a.ca * days / 365, 1) + " M DA")
    st.caption(
        "Hypothèse à ventes constantes, avant taxes et frais de recouvrement. Aucun gain de résultat n’est supposé."
    )
    st.markdown("""**Suivi proposé**
- Examiner les volumes et remises par canal chez Distribution et Biopure avant de modifier les prix.
- Séparer les reprises récurrentes des ajustements ponctuels dans la revue mensuelle de marge.
- Rapprocher l’échéancier fournisseurs des encaissements prévus sur treize semaines.""")
    if year == 2025:
        st.subheader("Point de suivi 2026 · périodes distinctes")
        st.dataframe(
            interim.rename(
                columns={
                    "ca": "CA",
                    "ebe": "EBE",
                    "ro": "Résultat opérationnel",
                    "net": "Résultat net",
                    "capex": "Investissements",
                }
            ),
            width="stretch",
        )
        st.caption(
            "S1 couvre janvier à juin. T3 couvre juillet à septembre. Une cellule vide indique une donnée non retenue ou non publiée."
        )
with st.expander("Détail des chiffres et documents d’origine"):
    facts = pd.read_csv(data / "facts.csv")
    view = facts[facts.period.str.startswith(str(year))].merge(
        pd.read_csv(root / "source_register.csv"), on="source"
    )
    view["PDF"] = view.url + "#page=" + view.page.astype(str)
    st.dataframe(
        view[["period", "metric", "mdzd", "page", "PDF"]],
        column_config={"PDF": st.column_config.LinkColumn(display_text="Ouvrir")},
        hide_index=True,
    )
    st.download_button(
        "Télécharger les indicateurs annuels",
        hist.to_csv().encode("utf-8-sig"),
        "indicateurs.csv",
        "text/csv",
    )
st.caption(
    "Sources · BIOPHARM, COSOB et Banque mondiale (IPC, Algérie). Étude indépendante sans affiliation avec l’entreprise."
)
