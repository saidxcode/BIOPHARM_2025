import { useState, useEffect, useRef, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import {
  animate,
  AnimatePresence,
  motion,
  MotionConfig,
  useReducedMotion,
} from "motion/react";
import {
  LayoutDashboard,
  ChartColumn,
  ChartPie,
  Wallet,
  SlidersHorizontal,
  BookOpen,
  PanelLeftClose,
  PanelLeftOpen,
  Download,
  CalendarDays,
  ChevronDown,
  Menu,
  FileText,
  FileSpreadsheet,
  X,
  TrendingDown,
  TrendingUp,
  Layers,
  ChartNoAxesCombined,
  Scale,
  RotateCcw,
  Info,
  CodeXml,
  Maximize2,
  ChevronRight,
  Check,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "./style.css";
import { delta, scenario } from "./finance";
import raw from "./snapshot.json";
import { Bridge, Trend, fmt, signed, colors, Ring, type Row } from "./charts";
const years = raw.annual as unknown as Row[],
  entities = raw.entities as unknown as Row[];
const repo = "https://github.com/saidxcode/BIOPHARM_2025";
const pages = [
  "Vue d’ensemble",
  "Ventes",
  "Rentabilité",
  "Exploitation",
  "Scénarios",
];
const desc = [
  "Performance financière du groupe Biopharm",
  "Ventes par entité et passage au chiffre d’affaires consolidé",
  "Formation du résultat opérationnel et évolution des marges",
  "Financement du cycle commercial et flux de trésorerie",
  "Sensibilité de la trésorerie aux délais de règlement",
];
const icons = [
  LayoutDashboard,
  ChartColumn,
  ChartPie,
  Wallet,
  SlidersHorizontal,
];
const metrics = ["ca", "ebe", "ro", "net"];
const labels: Record<string, string> = {
  ca: "Chiffre d’affaires",
  ebe: "EBE",
  ro: "Résultat opérationnel",
  net: "Résultat net",
  Biopharm_SPA: "Biopharm SPA",
  Eliminations: "Éliminations",
  Logistics: "Biopharm Logistics",
  achats: "Achats consommés",
  services: "Services extérieurs",
  personnel: "Personnel",
  taxes: "Impôts et taxes",
  va: "Valeur ajoutée",
  autres_charges: "Autres charges",
  autres_produits: "Autres produits",
  dotations: "Dotations",
  reprises: "Reprises",
  financier: "Résultat financier",
  production_stockee: "Production stockée",
  part_groupe: "Dont part du groupe",
  stocks: "Stocks",
  clients: "Clients",
  fournisseurs: "Fournisseurs",
  bfr_commercial: "BFR commercial",
  fonds_roulement: "Fonds de roulement",
  flux_op: "Flux opérationnel",
  capex: "Investissements",
  flux_apres_capex: "Flux après CAPEX",
};
const title = (k: string) => labels[k] || k;
function Count({ value, d = 2 }: { value: number; d?: number }) {
  const el = useRef<HTMLSpanElement>(null),
    prev = useRef(0),
    reduce = useReducedMotion();
  useEffect(() => {
    const start = prev.current;
    prev.current = value;
    if (reduce) {
      el.current!.textContent = fmt(value, d);
      return;
    }
    const ctrl = animate(start, value, {
      duration: start ? 0.4 : 0.6,
      ease: "easeOut",
      onUpdate: (v) => {
        if (el.current) el.current.textContent = fmt(v, d);
      },
    });
    return () => ctrl.stop();
  }, [value, d, reduce]);
  return (
    <span ref={el} aria-label={fmt(value, d)}>
      {fmt(value, d)}
    </span>
  );
}
function Spark({ rows, k, col }: { rows: Row[]; k: string; col: string }) {
  const vs = rows.map((r) => r[k]),
    lo = Math.min(...vs),
    hi = Math.max(...vs);
  const pts = vs.map((n, i) => [
    (i * 102) / (vs.length - 1) + 2,
    33 - (28 * (n - lo)) / (hi - lo || 1),
  ]);
  let path = "M" + pts[0].join(" ");
  pts.slice(1).forEach(([x, y], i) => {
    const [px, py] = pts[i];
    path +=
      " C" + (px + 5) + " " + py + " " + (x - 5) + " " + y + " " + x + " " + y;
  });
  const reduce = useReducedMotion();
  return (
    <svg aria-hidden="true" viewBox="0 0 108 42" className="spark">
      <defs>
        <linearGradient id={"g" + k} x2="0" y2="1">
          <stop stopColor={col} stopOpacity=".28" />
          <stop offset="1" stopColor={col} stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={path + " V42 H2 Z"} fill={"url(#g" + k + ")"} />
      <motion.path
        d={path}
        fill="none"
        stroke={col}
        strokeWidth={2.25}
        strokeLinecap="round"
        initial={reduce ? false : { pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ duration: 0.68 }}
      />
    </svg>
  );
}
function Change({ v }: { v: number }) {
  const Icon = v < 0 ? TrendingDown : TrendingUp;
  return (
    <span className={"change " + (v < 0 ? "neg" : "pos")}>
      <Icon size={15} />
      {signed(v, 2)} %
    </span>
  );
}
function Panel({ children, cls = "" }: { children: ReactNode; cls?: string }) {
  return <section className={"panel " + cls}>{children}</section>;
}
function Switch({
  options,
  value,
  set,
}: {
  options: string[];
  value: number;
  set: (n: number) => void;
}) {
  return (
    <div className="switch">
      {options.map((opt, i) => (
        <button key={opt} aria-pressed={i === value} onClick={() => set(i)}>
          {opt}
        </button>
      ))}
    </div>
  );
}
function Detail({
  name,
  close,
  children,
}: {
  name: string;
  close: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current!;
    el.showModal();
    document.body.style.overflow = "hidden";
    return () => {
      el.close();
      document.body.style.overflow = "";
    };
  }, []);
  return (
    <dialog
      aria-label={name}
      ref={ref}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
    >
      <div className="tray">
        <div className="flex items-center justify-between gap-3">
          <h2>{name}</h2>
          <button className="mini" aria-label="Fermer" onClick={close}>
            <X />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  );
}
function App() {
  const [page, go] = useState(0),
    [year, select] = useState(2025),
    [period, setPeriod] = useState(2),
    [menu, toggle] = useState(false),
    [compact, collapse] = useState(false),
    [download, exportMenu] = useState(false),
    [drawer, open] = useState(""),
    [active, setActive] = useState("Distribution"),
    [relative, setRel] = useState(0),
    [expanded, expand] = useState(true),
    [days, adjust] = useState(5),
    [stock, setStock] = useState(0),
    [sup, setSup] = useState(0);
  const reduced = useReducedMotion();
  const history = years.filter((r) => r.year <= year),
    a = history.at(-1)!,
    b = history.at(-2)!,
    cur = entities.find((r) => r.year === year)!,
    old = entities.find((r) => r.year === year - 1)!;
  const ordered = Object.keys(cur)
    .filter((k) => !["year", "Eliminations"].includes(k) && cur[k] != null)
    .sort((k, l) => cur[l] - cur[k]);
  const gross = ordered.reduce((s, k) => s + cur[k], 0);
  const shares = [
    ...ordered.slice(0, 3).map((k) => ({ name: title(k), value: cur[k] })),
    {
      name: "Autres entités",
      value: ordered.slice(3).reduce((s, k) => s + cur[k], 0),
    },
  ];
  const travel = (n: number) => {
    go(n);
    toggle(false);
    open("");
    window.scrollTo(0, 0);
  };
  const choose = (k: string) => {
    setActive(k);
    travel(1);
  };
  const selected = cur[active] == null ? "Distribution" : active;
  const trendRows = history.slice(-[5, 10, 99][period]);
  const refSource = (raw.sources as Record<string, string>)[
    year === 2023 ? "2023" : "2025"
  ];
  const { eff, inv, pay, impact } = scenario(a, days, stock, sup);
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (e.key === "Escape") {
        exportMenu(false);
        toggle(false);
      }
    }
    function out(e: MouseEvent) {
      if (!(e.target as Element).closest(".export")) exportMenu(false);
    }
    document.addEventListener("keydown", key);
    document.addEventListener("click", out);
    return () => {
      document.removeEventListener("keydown", key);
      document.removeEventListener("click", out);
    };
  }, []);
  const trendControls = (
    <Switch
      options={["5 ans", "10 ans", "Tout"]}
      value={period}
      set={setPeriod}
    />
  );
  const mainChart = (
    <Trend
      rows={trendRows}
      keys={[
        ["ca", "CA courant"],
        ["ca_constant", "CA constant 2025"],
      ]}
    />
  );
  const sourceLink = (
    <a
      href={refSource + "#page=" + (year === 2023 ? 37 : 36)}
      target="_blank"
      rel="noreferrer"
      className="textlink"
    >
      Consulter le compte de résultat
    </a>
  );
  function table(keys: string[], ratio = false) {
    return (
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>{ratio ? "Part du CA" : "En M DA"}</th>
              <th>{year - 1}</th>
              <th>{year}</th>
              <th>{ratio ? "Écart en pts" : "Écart"}</th>
              <th>Variation</th>
            </tr>
          </thead>
          <tbody>
            {keys.map((k) => {
              const x = a[k] / (ratio ? a.ca / 100 : 1),
                y = b[k] / (ratio ? b.ca / 100 : 1);
              return (
                <tr
                  key={k}
                  className={
                    metrics.includes(k) || k === "bfr_commercial"
                      ? "strong"
                      : ""
                  }
                >
                  <td>{title(k)}</td>
                  <td>
                    {fmt(y, ratio ? 2 : 0)}
                    {ratio ? " %" : ""}
                  </td>
                  <td>
                    {fmt(x, ratio ? 2 : 0)}
                    {ratio ? " %" : ""}
                  </td>
                  <td>{signed(x - y, ratio ? 2 : 0)}</td>
                  <td>{signed(delta(a[k], b[k]), 1)} %</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    );
  }
  const tableSales = (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            <th>Entité</th>
            <th>{year - 1} · M DA</th>
            <th>{year} · M DA</th>
            <th>Variation</th>
            <th>Part brute</th>
          </tr>
        </thead>
        <tbody>
          {ordered.map((k) => (
            <tr
              key={k}
              className={page === 1 && selected === k ? "chosen" : ""}
            >
              <td>
                <button onClick={() => choose(k)}>
                  {title(k)} <ChevronRight size={15} />
                </button>
              </td>
              <td>{fmt(old[k])}</td>
              <td>{fmt(cur[k])}</td>
              <td>
                <Change v={delta(cur[k], old[k])} />
              </td>
              <td>
                <div className="share">
                  <span>
                    <motion.i
                      animate={{ width: (100 * cur[k]) / gross + "%" }}
                      transition={{ duration: reduced ? 0 : 0.45 }}
                      initial={reduced ? false : { width: 0 }}
                    />
                  </span>
                  {fmt((cur[k] / gross) * 100, 1)} %
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
  const slide = reduced ? 0 : 9;
  return (
    <div
      className={
        "layout " + (compact ? "compact " : "") + (menu ? "opened" : "")
      }
    >
      {menu && (
        <button
          className="veil"
          aria-label="Fermer le menu"
          onClick={() => toggle(false)}
        />
      )}
      <aside>
        <div className="brand">
          <div className="mark" aria-hidden>
            <i />
            <i />
            <i />
          </div>
          <b>Biopharm</b>
          <button
            aria-label="Fermer le menu"
            className="mobile"
            onClick={() => toggle(false)}
          >
            <X />
          </button>
        </div>
        <nav>
          {pages.map((n, i) => {
            const Icon = icons[i];
            return (
              <button
                key={i}
                title={n}
                aria-label={n}
                aria-current={page === i ? "page" : undefined}
                onClick={() => travel(i)}
              >
                {page === i && (
                  <motion.span
                    className="pill"
                    layoutId="nav"
                    transition={{ duration: reduced ? 0 : 0.24 }}
                  />
                )}
                <Icon size={20} />
                <span>{n}</span>
              </button>
            );
          })}
        </nav>
        <div className="grow" />
        <div className="sideFoot">
          <button
            title="Sources et méthode"
            onClick={() => {
              toggle(false);
              open("Sources et méthode");
            }}
          >
            <BookOpen />
            <span>Sources et méthode</span>
          </button>
          <a title="GitHub" href={repo} target="_blank" rel="noreferrer">
            <CodeXml />
            <span>Projet GitHub</span>
          </a>
        </div>
        <button
          className="shrinkNav"
          title={compact ? "Développer" : "Réduire le menu"}
          onClick={() => collapse(!compact)}
        >
          {compact ? <PanelLeftOpen /> : <PanelLeftClose />}
          <span>Réduire le menu</span>
        </button>
      </aside>
      <main>
        <div className="shell">
          <header>
            <div className="flex gap-3 items-center">
              <button
                aria-label="Menu"
                className="mobile mini"
                onClick={() => toggle(true)}
              >
                <Menu />
              </button>
              <div>
                <h1>{pages[page]}</h1>
                <p>{desc[page]}</p>
              </div>
            </div>
            <div className="tools">
              <label className="year">
                <CalendarDays size={17} />
                <select
                  value={year}
                  aria-label="Exercice"
                  onChange={(e) => select(+e.target.value)}
                >
                  {[2025, 2024, 2023].map((y) => (
                    <option key={y}>{y}</option>
                  ))}
                </select>
                <ChevronDown size={15} />
              </label>
              <div className="export">
                <button
                  className="btn"
                  aria-expanded={download}
                  onClick={() => exportMenu(!download)}
                >
                  <Download size={17} />
                  Exporter
                  <ChevronDown size={15} />
                </button>
                {download && (
                  <div className="pop" onClick={() => exportMenu(false)}>
                    {[
                      ["business_analysis.pdf", "Rapport 2025"],
                      ["executive_summary.pdf", "Synthèse 2025"],
                      ["annual.csv", "Indicateurs annuels"],
                      ["entities.csv", "Ventes par entité"],
                      ["interim.csv", "Suivi 2026"],
                    ].map(([url, t], i) => (
                      <a key={url} href={"./" + url} download>
                        {i < 2 ? <FileText /> : <FileSpreadsheet />}
                        {t}
                        <small>{url.split(".")[1].toUpperCase()}</small>
                      </a>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </header>
          <AnimatePresence mode="wait">
            <motion.div
              key={page}
              className="stack"
              initial={reduced ? false : { opacity: 0, y: slide }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: reduced ? 0 : 0.2 }}
            >
              {page === 0 && (
                <>
                  <div className="kpis">
                    {metrics.map((k, i) => {
                      const Icon = [Layers, ChartNoAxesCombined, Scale, Wallet][
                        i
                      ];
                      return (
                        <button
                          key={k}
                          className={"kpi k" + i}
                          onClick={() => open(k)}
                        >
                          <div className="klabel">
                            <div className="ico">
                              <Icon size={18} />
                            </div>
                            {title(k)}
                          </div>
                          <div className="amount">
                            <Count value={a[k] / 1000} /> <small>Md DA</small>
                          </div>
                          <div className="compare">
                            <Change v={delta(a[k], b[k])} />
                            <Spark
                              rows={history}
                              k={k}
                              col={
                                ["#9fefbd", "#188565", "#8876c2", "#4688bc"][i]
                              }
                            />
                          </div>
                        </button>
                      );
                    })}
                  </div>
                  <div className="overview">
                    <Panel cls="mainChart">
                      <div className="panelhead">
                        <h2>Évolution du chiffre d’affaires</h2>
                        {trendControls}
                      </div>
                      <div className="sub">Milliards de dinars algériens</div>
                      {mainChart}
                    </Panel>
                    <Panel cls="donut">
                      <div className="panelhead">
                        <h2>Répartition des ventes</h2>
                        <button
                          aria-label="Détail des ventes"
                          className="quiet"
                          onClick={() => travel(1)}
                        >
                          <Maximize2 size={17} />
                        </button>
                      </div>
                      <div className="sub">Avant éliminations intragroupe</div>
                      <div className="mix">
                        <Ring
                          data={shares}
                          select={(i) =>
                            i === 3 ? travel(1) : choose(ordered[i])
                          }
                        />
                        <div className="shareList">
                          {shares.map((r, i) => (
                            <button
                              key={r.name}
                              onClick={() =>
                                i === 3 ? travel(1) : choose(ordered[i])
                              }
                            >
                              <i style={{ background: colors[i] }} />
                              {r.name}
                              <b>{fmt((r.value / gross) * 100, 1)} %</b>
                            </button>
                          ))}
                        </div>
                      </div>
                    </Panel>
                  </div>
                  <Panel>
                    <div className="panelhead">
                      <h2>Performance par entité</h2>
                      <button className="textlink" onClick={() => travel(1)}>
                        Analyser les ventes
                      </button>
                    </div>
                    <p className="reading">
                      {year === 2025
                        ? "Distribution et Biopure perdent ensemble 3 844 M DA de ventes. La baisse des éliminations intragroupe atténue le recul du chiffre d’affaires consolidé."
                        : year === 2024
                          ? "Les ventes de Distribution progressent de 1 547 M DA malgré une baisse du volume livré. Le revenu moyen par boîte augmente."
                          : "La hausse des ventes de Distribution ne suffit pas à compenser la baisse des ventes de Biopure."}
                    </p>
                    {tableSales}
                  </Panel>
                </>
              )}
              {page === 1 && (
                <>
                  <div className="split">
                    <Panel>
                      <div className="panelhead">
                        <h2>Ventes par entité</h2>
                        <small>M DA</small>
                      </div>
                      <div className="bars">
                        {ordered.map((k) => (
                          <button
                            key={k}
                            onClick={() => setActive(k)}
                            aria-pressed={selected === k}
                          >
                            <span>{title(k)}</span>
                            <span>
                              <motion.i
                                initial={reduced ? false : { width: 0 }}
                                animate={{
                                  width: (cur[k] / cur[ordered[0]]) * 100 + "%",
                                }}
                                transition={{ duration: reduced ? 0 : 0.5 }}
                              />
                            </span>
                            <b>{fmt(cur[k])}</b>
                          </button>
                        ))}
                      </div>
                    </Panel>
                    <Panel>
                      <div className="panelhead">
                        <h2>{title(selected)}</h2>
                        <Change v={delta(cur[selected], old[selected])} />
                      </div>
                      <p className="big">
                        {fmt(cur[selected])} <small>M DA</small>
                      </p>
                      <p>
                        {signed(cur[selected] - old[selected])} M DA sur un an ·{" "}
                        {fmt((cur[selected] / gross) * 100, 1)} % du total brut
                      </p>
                      <Trend
                        rows={entities.filter((r) => r.year <= year)}
                        keys={[[selected, "Ventes · M DA"]]}
                        scale={1}
                        digits={0}
                        unit="M DA"
                      />
                    </Panel>
                  </div>
                  <Panel>
                    <h2>Des ventes brutes au chiffre d’affaires consolidé</h2>
                    <p>
                      {fmt(gross)} M DA de ventes brutes, dont{" "}
                      {fmt(-cur.Eliminations)} M DA de flux intragroupe à
                      retirer.
                    </p>
                    {tableSales}
                    <div className="summary">
                      <b>CA consolidé</b>
                      <b>{fmt(a.ca)} M DA</b>
                    </div>
                    <small>
                      Le rapprochement peut présenter un écart de 1 M DA lié aux
                      arrondis publiés. Les tirets de la note 17 sont exclus du
                      classement.
                    </small>
                  </Panel>
                  <Panel>
                    <h2>
                      Distribution · effet du volume et du revenu par boîte
                    </h2>
                    <p>
                      {fmt(a.distribution_m)} millions de boîtes distribuées à{" "}
                      {fmt(a.da_boite, 2)} DA de revenu moyen par boîte. La
                      gamme vendue et les remises influencent cette moyenne.
                    </p>
                    {year > 2023 ? (
                      <Bridge
                        start={old.Distribution}
                        end={cur.Distribution}
                        steps={[
                          ["Volume", a.effet_volume],
                          ["Valeur unitaire", a.effet_unitaire],
                        ]}
                        year={year}
                      />
                    ) : (
                      <p>
                        La décomposition débute en 2024, après le premier relevé
                        de volume en 2023.
                      </p>
                    )}
                  </Panel>
                </>
              )}
              {page === 2 && (
                <>
                  <Panel>
                    <h2>Passage au résultat opérationnel</h2>
                    <p>
                      {year === 2025
                        ? "Les reprises compensent le recul de l’EBE."
                        : year === 2024
                          ? "La progression de l’EBE soutient le résultat opérationnel."
                          : "Le résultat opérationnel progresse malgré la baisse de l’EBE."}
                    </p>
                    <Bridge
                      start={b.ro}
                      end={a.ro}
                      year={year}
                      steps={[
                        ["EBE", "ebe"],
                        ["Produits", "autres_produits"],
                        ["Charges", "autres_charges"],
                        ["Dotations", "dotations"],
                        ["Reprises", "reprises"],
                      ].map(([n, k]) => [n, a[k] - b[k]])}
                    />
                  </Panel>
                  <Panel>
                    <div className="panelhead">
                      <h2>Compte de résultat</h2>
                      <Switch
                        options={["M DA", "% du CA"]}
                        value={relative}
                        set={setRel}
                      />
                    </div>
                    {table(
                      expanded
                        ? [
                            "ca",
                            "production_stockee",
                            "achats",
                            "services",
                            "va",
                            "personnel",
                            "taxes",
                            "ebe",
                            "autres_produits",
                            "autres_charges",
                            "dotations",
                            "reprises",
                            "ro",
                            "financier",
                            "net",
                            "part_groupe",
                          ]
                        : metrics,
                      !!relative,
                    )}
                    <div className="summary">
                      <button
                        className="textlink"
                        onClick={() => expand(!expanded)}
                      >
                        {expanded
                          ? "Masquer les postes"
                          : "Afficher les postes"}
                      </button>
                      {sourceLink}
                    </div>
                    <small>
                      Postes sélectionnés · variation calculée sur les montants,
                      même en mode relatif. Le résultat net inclut les impôts.
                    </small>
                  </Panel>
                  <Panel>
                    <h2>Marges du groupe · %</h2>
                    <Trend
                      rows={history}
                      keys={[
                        ["marge_ebe", "EBE"],
                        ["marge_ro", "Opérationnelle"],
                        ["marge_net", "Nette"],
                      ]}
                      scale={1}
                      unit="%"
                    />
                  </Panel>
                </>
              )}
              {page === 3 && (
                <>
                  <Panel>
                    <h2>Besoin en fonds de roulement commercial</h2>
                    <div className="equation">
                      {[
                        "stocks",
                        "clients",
                        "fournisseurs",
                        "bfr_commercial",
                      ].map((k, i) => (
                        <div key={k}>
                          <span>{["", "+", "−", "="][i]}</span>
                          <p>
                            {title(k)}
                            <b>{fmt(a[k])}</b>
                          </p>
                        </div>
                      ))}
                    </div>
                    <p>
                      En M DA · {signed(a.bfr_commercial - b.bfr_commercial)}{" "}
                      sur un an. Une diminution des dettes fournisseurs accroît
                      le besoin de financement à situation inchangée.
                    </p>
                  </Panel>
                  <div className="split">
                    <Panel>
                      <h2>Flux et investissements · Md DA</h2>
                      <Trend
                        rows={history.slice(7)}
                        keys={[
                          ["flux_op", "Exploitation"],
                          ["capex", "CAPEX"],
                          ["flux_apres_capex", "Solde"],
                        ]}
                      />
                    </Panel>
                    <Panel>
                      <h2>Cycle commercial estimé</h2>
                      {[
                        ["dso", "Clients"],
                        ["couverture_achats", "Stocks"],
                        ["delai_fournisseurs_proxy", "Fournisseurs"],
                        ["cycle_proxy", "Cycle estimé"],
                      ].map(([k, t]) => (
                        <div className="duration" key={k}>
                          <div className="flex justify-between">
                            <span>{t}</span>
                            <b>{fmt(a[k], 1)} j</b>
                          </div>
                          <motion.div
                            initial={reduced ? false : { width: 0 }}
                            animate={{ width: a[k] / 1.65 + "%" }}
                            transition={{ duration: reduced ? 0 : 0.45 }}
                          />
                        </div>
                      ))}
                      <small>
                        Soldes moyens sur 365 jours. Les achats consommés
                        servent de référence pour les stocks et les
                        fournisseurs.
                      </small>
                    </Panel>
                  </div>
                  <Panel>
                    <h2>Évolution des postes</h2>
                    {table([
                      "stocks",
                      "clients",
                      "fournisseurs",
                      "bfr_commercial",
                      "fonds_roulement",
                      "flux_op",
                      "capex",
                      "flux_apres_capex",
                    ])}
                  </Panel>
                </>
              )}
              {page === 4 && (
                <>
                  <div className="split">
                    <Panel>
                      <div className="panelhead">
                        <h2>Délais de règlement</h2>
                        <button
                          className="quiet"
                          aria-label="Réinitialiser"
                          onClick={() => {
                            adjust(5);
                            setStock(0);
                            setSup(0);
                          }}
                        >
                          <RotateCcw size={18} />
                        </button>
                      </div>
                      {(
                        [
                          ["Recouvrement client accéléré", days, adjust, eff],
                          [
                            "Couverture des stocks réduite",
                            stock,
                            setStock,
                            inv,
                          ],
                          ["Délai fournisseur allongé", sup, setSup, pay],
                        ] as const
                      ).map(([name, v, set, amount]) => (
                        <label key={name} className="slider">
                          <span className="flex justify-between">
                            {name}
                            <b>{v} j</b>
                          </span>
                          <input
                            type="range"
                            value={v}
                            min={0}
                            max={15}
                            onChange={(e) => set(+e.target.value)}
                          />
                          <small>{fmt(amount, 1)} M DA</small>
                        </label>
                      ))}
                    </Panel>
                    <Panel cls="impact">
                      <h2>Trésorerie potentiellement libérée</h2>
                      <div className="big">
                        {fmt(impact, 1)} <small>M DA</small>
                      </div>
                      {["BFR observé", "BFR simulé"].map((t, i) => (
                        <div key={t} className="duration">
                          <div className="flex justify-between">
                            <span>{t}</span>
                            <b>{fmt(a.bfr_commercial - i * impact, 1)} M DA</b>
                          </div>
                          <div
                            style={{
                              width:
                                (1 - (i * impact) / a.bfr_commercial) * 100 +
                                "%",
                            }}
                          />
                        </div>
                      ))}
                      <p>
                        Hypothèse à activité constante. Les effets sont
                        additionnés sur la base du CA pour les clients et des
                        achats consommés pour les deux autres postes. Ce montant
                        ne constitue pas un bénéfice.
                      </p>
                    </Panel>
                  </div>
                  <Panel>
                    <h2>Suivi de gestion · {year}</h2>
                    <p>
                      Avant de fixer un objectif, rapprocher la balance âgée des
                      clients, la disponibilité des produits et les échéances
                      négociées avec les fournisseurs.
                    </p>
                  </Panel>
                  {year === 2025 && (
                    <Panel>
                      <h2>Point de suivi 2026</h2>
                      <p>
                        Périodes distinctes · janvier à juin pour le S1, juillet
                        à septembre pour le T3.
                      </p>
                      <div className="scroll">
                        <table>
                          <thead>
                            <tr>
                              <th>M DA</th>
                              <th>CA</th>
                              <th>EBE</th>
                              <th>Résultat opérationnel</th>
                              <th>Résultat net</th>
                            </tr>
                          </thead>
                          <tbody>
                            {raw.interim.map((r) => (
                              <tr key={r.period}>
                                <td>{r.period}</td>
                                {metrics.map((k) => (
                                  <td key={k}>{fmt((r as any)[k])}</td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                      <small>
                        Un tiret signale une donnée absente du relevé.
                      </small>
                    </Panel>
                  )}
                </>
              )}
            </motion.div>
          </AnimatePresence>
          <footer>
            <span>
              Étude indépendante · Comptes consolidés en dinars algériens
            </span>
            <button onClick={() => open("Sources et méthode")}>
              <Info size={15} />
              Sources et méthode
            </button>
          </footer>
        </div>
      </main>
      {drawer && (
        <Detail name={title(drawer)} close={() => open("")}>
          {metrics.includes(drawer) ? (
            <>
              <p>
                {drawer === "ebe"
                  ? "Excédent brut d’exploitation"
                  : drawer === "net"
                    ? "Résultat consolidé, y compris les intérêts minoritaires"
                    : drawer === "ro"
                      ? "Résultat après dotations et reprises, avant résultat financier et impôts"
                      : "Ventes du groupe après éliminations internes"}
              </p>
              <div className="big">
                {fmt(a[drawer])} <small>M DA</small>
              </div>
              <Change v={delta(a[drawer], b[drawer])} /> par rapport à{" "}
              {year - 1}
              <Trend rows={history} keys={[[drawer, "Historique · Md DA"]]} />
              {sourceLink}
              <div className="scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Exercice</th>
                      <th>M DA</th>
                      <th>Variation</th>
                    </tr>
                  </thead>
                  <tbody>
                    {history
                      .slice()
                      .reverse()
                      .map((r, i) => (
                        <tr key={i}>
                          <td>{r.year}</td>
                          <td>{fmt(r[drawer])}</td>
                          <td>
                            {r.year === 2015
                              ? "—"
                              : signed(
                                  delta(
                                    r[drawer],
                                    years[r.year - 2016][drawer],
                                  ),
                                  2,
                                ) + " %"}
                          </td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            </>
          ) : (
            <>
              <p>
                Étude indépendante, sans affiliation avec BIOPHARM. Les données
                viennent des publications du groupe et de la COSOB.
              </p>
              <h3>Lecture des chiffres</h3>
              <p>
                Un milliard de dinars (Md DA) représente 1 000 millions de
                dinars (M DA). Les variations annuelles comparent deux exercices
                successifs. Les graphiques miniatures couvrent la période depuis
                2015.
              </p>
              <p>
                Les montants constants utilisent l’indice général des prix
                algérien, base de comparaison 2025. Les ventes brutes par entité
                incluent les opérations internes.
              </p>
              {[
                [
                  refSource + "#page=" + (year === 2023 ? 50 : 49),
                  "Ventes des entités · note 17",
                ],
                [raw.sources.S2026 + "#page=15", "Premier semestre 2026"],
                [raw.sources.Q2026, "Troisième trimestre 2026"],
                [raw.sources.IPC, "IPC · Banque mondiale"],
                [
                  repo + "/blob/main/docs/methodology.md",
                  "Méthode et sources détaillées",
                ],
                [
                  repo + "/blob/main/docs/kpi_definitions.md",
                  "Formules et définitions",
                ],
                ["./facts.csv", "Relevé des 204 observations · CSV"],
              ].map(([url, t]) => (
                <a
                  className="doc"
                  target="_blank"
                  rel="noreferrer"
                  href={url}
                  key={t}
                >
                  <FileText size={17} />
                  {t}
                </a>
              ))}
            </>
          )}
        </Detail>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")!).render(
  <MotionConfig reducedMotion="user">
    <App />
  </MotionConfig>,
);
