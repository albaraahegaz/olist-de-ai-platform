import assert from "node:assert/strict";
import { test } from "node:test";
import {
  formatCompact,
  formatCurrency,
  formatDelta,
  formatKpi,
  formatNumber,
  formatPercent,
  formatValue,
  monthLabel,
} from "./format.ts";

test("formats Brazilian reais without cents by default", () => {
  assert.equal(formatCurrency(15835954.12), "R$ 15.835.954");
});

test("formats compact millions for chart axes", () => {
  assert.equal(formatCompact(1_250_000), "1.3M");
});

test("formats signed percentage deltas", () => {
  assert.equal(formatDelta(0.142), "+14.2%");
  assert.equal(formatDelta(-0.08), "-8.0%");
  assert.equal(formatDelta(null), "Baseline period");
});

test("maps KPI format tokens", () => {
  assert.equal(formatKpi(0.9704, "percent"), "97.0%");
  assert.equal(formatKpi(4.09, "score"), "4.09");
  assert.equal(formatKpi(99441, "number"), "99,441");
});

test("formats month keys for chart ticks", () => {
  assert.equal(monthLabel("2017-11"), "Nov 17");
});

test("formats whole numbers with grouping", () => {
  assert.equal(formatNumber(96096), "96,096");
  assert.equal(formatPercent(0.417, 1), "41.7%");
});

test("maps display format tokens used by charts and tables", () => {
  assert.equal(formatValue(null, "score"), "—");
  assert.equal(formatValue(4.09, "score"), "4.09");
  assert.equal(formatValue(0.97, "percent"), "97.0%");
});
