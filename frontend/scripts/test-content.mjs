import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import ts from "typescript";

async function load(path) {
  const source = await readFile(new URL(path, import.meta.url), "utf8");
  const { outputText } = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.ESNext } });
  return import(`data:text/javascript;base64,${Buffer.from(outputText).toString("base64")}`);
}
const { resolveProcessSteps, projectProcess } = await load("../src/lib/process.ts");
const { normalizeProject } = await load("../src/lib/projects.ts");

test("managed stages accept any supported length, deletion, and safe legacy input", () => {
  assert.equal(resolveProcessSteps(undefined), projectProcess);
  assert.deepEqual(resolveProcessSteps([]), []);
  assert.deepEqual(resolveProcessSteps([{ title: "First" }, { title: "Second", summary: "Summary", detail: "Details" }]).map((step) => step.title), ["First", "Second"]);
  assert.deepEqual(resolveProcessSteps("invalid"), []);
  assert.deepEqual(resolveProcessSteps([null, {}, { title: "Valid" }]), [{ title: "Valid", summary: "", detail: "" }]);
});

test("cleared unified photography never restores stale legacy images", () => {
  const project = normalizeProject({ slug: "qa", serviceSlug: "kitchen-renovation", serviceTitle: "Renamed kitchen", images: [], beforeImages: [{ label: "Old photo", url: "/old.webp" }] });
  assert.deepEqual(project.images, []);
  assert.equal(project.category, "Renamed kitchen");
  assert.equal(project.categorySlug, "kitchen-renovation");
});

test("sample-image boilerplate is removed while owner captions are preserved", () => {
  const project = normalizeProject({ slug: "qa", images: [
    { label: "Illustrative kitchen", alt: "Illustrative kitchen interior", url: "/a.webp", caption: "Illustrative gallery preview - actual TORENOVATE project photography required (Client confirmation required)." },
    { label: "Owner photo", url: "/b.webp", caption: "Owner's custom caption." },
  ] });
  assert.equal(project.images[0].alt, "kitchen interior");
  assert.equal(project.images[0].caption, "");
  assert.equal(project.images[1].caption, "Owner's custom caption.");
});
