import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { delta, scenario } from "./finance.ts";
import data from "./snapshot.json" with { type: "json" };
const { annual, entities, interim, facts } = data;
const latest = annual.at(-1);
test("Annual history and FY 2025 headline figures", () => {
  assert.deepEqual(
    annual.map((row) => row.year),
    Array.from({ length: 11 }, (_, i) => 2015 + i),
  );
  assert.deepEqual(
    ["ca", "ebe", "ro", "net"].map((k) => latest[k]),
    [84197, 13000, 11407, 9469],
  );
  assert.equal(delta(latest.ca, annual.at(-2).ca).toFixed(2), "-1.47");
  assert.equal(delta(-20, -25), 20);
  assert.ok(Number.isNaN(delta(7, 0)));
});
test("Gross entity sales reconcile after eliminations, within published rounding", () => {
  for (const { year, Eliminations, ...values } of entities) {
    const row = annual.find((r) => r.year === year);
    assert.ok(Eliminations < 0);
    assert.ok(
      Math.abs(
        Object.values(values).reduce((x, y) => x + (y ?? 0), 0) +
          Eliminations -
          row.ca,
      ) <= 1,
    );
  }
});
test("Distribution volume and unit effects sum to the change in sales", () => {
  for (const year of [2024, 2025]) {
    const row = annual.find((r) => r.year === year);
    const change =
      entities.find((r) => r.year === year).Distribution -
      entities.find((r) => r.year === year - 1).Distribution;
    assert.ok(Math.abs(row.effet_volume + row.effet_unitaire - change) < 0.001);
  }
});
test("Liquidity scenarios use sales for customer days, purchases for stock and suppliers", () => {
  for (const row of annual.slice(-3)) {
    assert.equal(scenario(row, 0, 0, 0).impact, 0);
    assert.ok(
      Math.abs(
        scenario(row, 3, 2, 5).impact - (3 * row.ca - 7 * row.achats) / 365,
      ) < 1e-8,
    );
    assert.equal(
      row.stocks + row.clients - row.fournisseurs,
      row.bfr_commercial,
    );
  }
  assert.equal(scenario(latest, 5, 0, 0).impact.toFixed(1), "1153.4");
});
test("Interim gaps remain unpublished and exports exist", () => {
  assert.equal(interim.find((r) => r.period === "2025-T3").ca, null);
  assert.equal(facts.length, 204);
  for (const dataset of ["facts", "annual", "entities", "interim"]) {
    const csv = readFileSync("public/" + dataset + ".csv", "utf8")
      .trim()
      .split(/\r?\n/);
    assert.equal(csv.length, data[dataset].length + 1);
  }
  for (const name of ["business_analysis", "executive_summary"])
    assert.equal(
      readFileSync("public/" + name + ".pdf")
        .subarray(0, 5)
        .toString(),
      "%PDF-",
    );
});
