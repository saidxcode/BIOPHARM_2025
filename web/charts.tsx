import { useRef, useEffect, useState } from "react";
import { useReducedMotion } from "motion/react";
import * as ec from "echarts/core";
import { LineChart, PieChart, BarChart } from "echarts/charts";
import { TooltipComponent, GridComponent } from "echarts/components";
import { SVGRenderer } from "echarts/renderers";
ec.use([
  LineChart,
  PieChart,
  BarChart,
  TooltipComponent,
  GridComponent,
  SVGRenderer,
]);

export const fmt = (v: number, d = 0) =>
  v == null || !Number.isFinite(v)
    ? "—"
    : v.toLocaleString("fr-FR", {
        minimumFractionDigits: d,
        maximumFractionDigits: d,
      });
export const signed = (v: number, d = 0) => (v > 0 ? "+" : "") + fmt(v, d);
export type Row = Record<string, number>;
const forest = "#117959",
  gold = "#d19a48",
  purple = "#7b77bb",
  ink = "#243b34";
export const colors = ["#13674e", "#64bb91", "#eabd74", "#9b9ccf"];
function Chart({
  config,
  label,
  click,
}: {
  config: any;
  label: string;
  click?: (i: number) => void;
}) {
  const el = useRef<HTMLDivElement>(null),
    chart = useRef<ec.ECharts | null>(null);
  const reduced = useReducedMotion();
  useEffect(() => {
    const ch = ec.init(el.current!, undefined, { renderer: "svg" });
    chart.current = ch;
    const resize = new ResizeObserver(() => ch.resize());
    resize.observe(el.current!);
    return () => {
      resize.disconnect();
      ch.dispose();
    };
  }, []);
  useEffect(() => {
    const c = chart.current!;
    c.off("click");
    if (click) c.on("click", (p) => click(p.dataIndex));
    c.setOption(
      {
        animation: !reduced,
        animationDuration: 660,
        animationDurationUpdate: 400,
        animationEasing: "cubicOut",
        textStyle: { fontFamily: "Inter Variable, sans-serif", color: ink },
        ...config,
      },
      { replaceMerge: ["series"] },
    );
  }, [config, reduced, click]);
  return <div className="chart" ref={el} role="img" aria-label={label} />;
}
const tip = {
  trigger: "axis",
  confine: true,
  borderWidth: 0,
  backgroundColor: "#133e34",
  textStyle: { color: "#fff", fontSize: 13 },
  padding: [10, 13],
  extraCssText: "border-radius:12px;box-shadow:0 5px 15px #12463118",
  axisPointer: { lineStyle: { type: "dashed", color: "#74a797" } },
};
export function Trend({
  rows,
  keys,
  unit = "Md DA",
  scale = 1000,
  digits = 2,
}: {
  rows: Row[];
  keys: string[][];
  unit?: string;
  scale?: number;
  digits?: number;
}) {
  const [hide, setHide] = useState<string[]>([]);
  const values = keys.filter(([k]) => !hide.includes(k));
  const sel = values.length ? values : keys;
  const palette = [forest, "#8396b9", gold, purple];
  const small = useSmall();
  return (
    <>
      <div className="legend">
        {keys.map(([k, name], i) => (
          <button
            key={k}
            aria-pressed={!hide.includes(k)}
            onClick={() =>
              setHide((h) =>
                h.includes(k)
                  ? h.filter((t) => t !== k)
                  : h.length === keys.length - 1
                    ? []
                    : [...h, k],
              )
            }
          >
            <i
              style={{
                borderColor: palette[i],
                borderTopStyle: i === 1 ? "dashed" : "solid",
              }}
            />
            {name}
          </button>
        ))}
      </div>
      <Chart
        label={
          sel.map((x) => x[1]).join(", ") +
          " de " +
          rows[0].year +
          " à " +
          rows.at(-1)?.year +
          " en " +
          unit
        }
        config={{
          grid: {
            left: 40,
            right: 20,
            top: 18,
            bottom: 34,
            outerBoundsMode: "none",
          },
          tooltip: {
            ...tip,
            valueFormatter: (v: number) => fmt(v, digits) + " " + unit,
          },
          xAxis: {
            type: "category",
            data: rows.map((r) => String(r.year)),
            boundaryGap: false,
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: {
              fontSize: 12,
              color: "#66776e",
              margin: 14,
              interval: rows.length > (small ? 5 : 8) ? 1 : 0,
              hideOverlap: true,
              showMaxLabel: true,
            },
          },
          yAxis: {
            type: "value",
            scale: true,
            splitNumber: 4,
            splitLine: { lineStyle: { color: "#e4ebe7", type: "dashed" } },
            axisLabel: {
              fontSize: 12,
              color: "#65776f",
              formatter: (v: number) => fmt(v, Number.isInteger(v) ? 0 : 1),
            },
          },
          series: sel.map(([k, name]) => {
            const i = keys.findIndex((v) => v[0] === k),
              color = palette[i];
            return {
              id: k,
              name,
              type: "line",
              smooth: 0.18,
              smoothMonotone: "x",
              z: 8 - i,
              symbol: "circle",
              symbolSize: 7,
              lineStyle: {
                width: i === 0 ? 3 : 2.4,
                color,
                type: i === 1 ? "dashed" : "solid",
              },
              color,
              itemStyle: { borderColor: "white", borderWidth: 1.5 },
              areaStyle:
                i === 0
                  ? {
                      color: new ec.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: "#36b47e55" },
                        { offset: 1, color: "#36b47e03" },
                      ]),
                    }
                  : undefined,
              data: rows.map((r) => (r[k] == null ? null : r[k] / scale)),
            };
          }),
        }}
      />
    </>
  );
}
export function useSmall() {
  const [small, set] = useState(() => window.innerWidth < 700);
  useEffect(() => {
    const on = () => set(window.innerWidth < 700);
    window.addEventListener("resize", on);
    return () => window.removeEventListener("resize", on);
  }, []);
  return small;
}
export function Ring({
  data,
  select,
}: {
  data: { name: string; value: number }[];
  select: (i: number) => void;
}) {
  const sum = data.reduce((p, v) => p + v.value, 0);
  return (
    <div className="mixPlot">
      <Chart
        label="Répartition des ventes brutes par entité"
        click={select}
        config={{
          tooltip: {
            ...tip,
            trigger: "item",
            formatter: (p: any) => p.name + " · " + fmt(p.percent, 1) + " %",
          },
          series: [
            {
              type: "pie",
              radius: ["71%", "94%"],
              color: colors,
              label: { show: false },
              padAngle: 2,
              itemStyle: { borderRadius: 5 },
              emphasis: { scaleSize: 3 },
              data,
            },
          ],
        }}
      />
      <div>
        <b>{fmt(sum / 1000, 2)}</b>Md DA
      </div>
    </div>
  );
}
export function Bridge({
  start,
  end,
  steps,
  year,
}: {
  start: number;
  end: number;
  steps: [string, number][];
  year: number;
}) {
  const small = useSmall();
  const arr = steps.slice();
  const gap = end - start - steps.reduce((s, [, v]) => s + v, 0);
  if (Math.abs(gap) > 0.01) arr.push(["Arrondi", gap]);
  let prev = start;
  const bases = [0],
    vals = [start];
  for (const [, val] of arr) {
    bases.push(Math.min(prev, prev + val));
    vals.push(val);
    prev += val;
  }
  bases.push(0);
  vals.push(end);
  const lo = Math.min(start, end, ...bases.slice(1, -1)),
    hi = Math.max(...bases.map((b, i) => b + Math.abs(vals[i]))),
    padding = (hi - lo) * 0.25;
  const names = [String(year - 1), ...arr.map((x) => x[0]), String(year)];
  return (
    <div className="water">
      <Chart
        label={
          "Pont de variation en M DA. " +
          names.map((n, i) => n + " " + fmt(vals[i])).join(", ")
        }
        config={{
          grid: {
            top: 35,
            left: small ? 5 : 55,
            right: 10,
            bottom: small ? 98 : 45,
            outerBoundsMode: "none",
          },
          tooltip: {
            ...tip,
            formatter: (p: any[]) =>
              p[0].axisValue + " · " + fmt(vals[p[0].dataIndex]) + " M DA",
          },
          xAxis: {
            type: "category",
            data: names,
            axisTick: { show: false },
            axisLine: { show: false },
            axisLabel: {
              interval: 0,
              rotate: small ? 60 : 0,
              fontSize: 12,
              margin: 15,
            },
          },
          yAxis: {
            type: "value",
            min: Math.floor((lo - padding) / 100) * 100,
            max: Math.ceil((hi + padding) / 100) * 100,
            axisLabel: { show: !small, formatter: (n: number) => fmt(n) },
            splitLine: { lineStyle: { color: "#e3ebe6" } },
          },
          series: [
            {
              type: "bar",
              stack: "bridge",
              silent: true,
              data: bases,
              itemStyle: { color: "transparent" },
            },
            {
              type: "bar",
              stack: "bridge",
              barWidth: "66%",
              animationDelay: (i: number) => i * 40,
              animationDuration: 400,
              data: vals.map((v, i) => ({
                value: Math.abs(v),
                itemStyle: {
                  color:
                    i === 0 || i === vals.length - 1
                      ? "#214c42"
                      : v > 0
                        ? "#37a478"
                        : "#c55e58",
                  borderRadius: 5,
                },
                label: {
                  show: !small,
                  position: "top",
                  formatter:
                    i === 0 || i === vals.length - 1 ? fmt(v) : signed(v),
                  fontWeight: 600,
                },
              })),
            },
          ],
        }}
      />
      {small && (
        <p>{names.map((k, i) => k + " " + fmt(vals[i])).join(" · ")}</p>
      )}
      <small>Axe vertical tronqué · montants en M DA</small>
    </div>
  );
}
