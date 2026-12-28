import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import ts from "typescript";

// Transpile the dependency-free policy with the project's existing TypeScript compiler.
const source = await readFile(new URL("../src/lib/indexing.ts", import.meta.url), "utf8");
const { outputText } = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.ESNext } });
const { getIndexingConfiguration: configure } = await import(`data:text/javascript;base64,${Buffer.from(outputText).toString("base64")}`);
const launch = { SITE_INDEXABLE: "true", SITE_URL: "https://torenovate.ca", CMS_API_URL: "http://127.0.0.1:8000/api/v1" };

test("previews remain noindex even when a public canonical domain is configured", () => {
  assert.deepEqual(configure({}), { siteOrigin: "http://localhost:3000", searchIndexingEnabled: false });
  assert.equal(configure({ SITE_URL: launch.SITE_URL }).searchIndexingEnabled, false);
  assert.equal(configure({ ...launch, SITE_INDEXABLE: "false" }).searchIndexingEnabled, false);
});

test("explicit CMS-backed HTTPS launch enables indexing", () => {
  assert.deepEqual(configure(launch), { siteOrigin: "https://torenovate.ca", searchIndexingEnabled: true });
  assert.equal(configure({ ...launch, SITE_URL: "https://torenovate.ca/", CMS_API_URL: `${launch.CMS_API_URL}/` }).siteOrigin, launch.SITE_URL);
});

test("invalid launch domains fail instead of silently publishing blocked or local canonicals", () => {
  for (const SITE_URL of [undefined, "", "bad url", "http://torenovate.ca", "https://localhost", "https://localhost.", "https://127.0.0.1", "https://[::1]", "https://preview.localhost", "https://preview.test", "https://torenovate.ca/path", "https://torenovate.ca/?x=1", "https://torenovate.ca/#x", "https://user:password@torenovate.ca"]) {
    assert.throws(() => configure({ ...launch, SITE_URL }), /public HTTPS domain/, String(SITE_URL));
  }
});

test("fixture mode and malformed CMS endpoints cannot be indexed", () => {
  for (const CMS_API_URL of [undefined, "", "invalid", "ftp://cms.example/api/v1", "http://cms.example", "http://cms.example/api/v1?x=1", "http://user:password@cms.example/api/v1"]) {
    assert.throws(() => configure({ ...launch, CMS_API_URL }), /CMS_API_URL/, String(CMS_API_URL));
  }
  assert.throws(() => configure({ ...launch, SITE_INDEXABLE: "yes" }), /true or false/);
});
