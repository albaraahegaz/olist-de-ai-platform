import assert from "node:assert/strict";
import { test } from "node:test";
import { resolveDataSource } from "./source.ts";
import { normalizePath } from "../components/layout/nav.ts";

test("public snapshot wins so GitHub Pages never calls FastAPI", () => {
  assert.equal(resolveDataSource("http://127.0.0.1:8001", true), "snapshot");
});

test("uses baked snapshot JSON when the public flag is set", () => {
  assert.equal(resolveDataSource("", true), "snapshot");
});

test("falls back to mock JSON with no API and no snapshot flag", () => {
  assert.equal(resolveDataSource("", false), "mock");
});

test("strips a trailing slash so GitHub Pages routes match nav", () => {
  assert.equal(normalizePath("/sales/"), "/sales");
  assert.equal(normalizePath("/"), "/");
});
