// Read-only HTTP checks for a local build or the deployed site. Never submits forms.
import assert from "node:assert/strict";
import { parseArgs } from "node:util";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { expect: { type: "string", default: "enabled" }, origin: { type: "string" }, api: { type: "string" } },
});
const base = new URL(positionals[0] ?? "http://127.0.0.1:3000");
assert(["enabled", "disabled"].includes(values.expect), "--expect must be enabled or disabled");
const enabled = values.expect === "enabled";
const origin = new URL(values.origin ?? base.origin).origin;
const api = new URL(`${(values.api ?? `${base.origin}/api/v1`).replace(/\/$/, "")}/`);
const staticPaths = ["/", "/about", "/process", "/services", "/contact"];

async function read(url, status = 200) {
  const response = await fetch(url, { signal: AbortSignal.timeout(20000), redirect: "manual" });
  assert.equal(response.status, status, `${url}: HTTP status`);
  return { response, text: await response.text() };
}
function attribute(tag, name) {
  return tag.match(new RegExp(`\\b${name}="([^"]*)"`, "i"))?.[1].replaceAll("&amp;", "&");
}
async function page(path, noindex = !enabled, status = 200) {
  const { response, text } = await read(new URL(path, base), status);
  const html = text.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, "");
  const tags = [...html.matchAll(/<meta\b[^>]*>/gi)].map(([tag]) => tag);
  const robots = tags.filter((tag) => attribute(tag, "name")?.toLowerCase() === "robots");
  assert(robots.length, `${path}: robots metadata exists`);
  const directives = robots.map((tag) => attribute(tag, "content") ?? "");
  const blocksIndexing = /\b(?:noindex|none)\b/i;
  if (noindex) assert(directives.some((value) => blocksIndexing.test(value)), `${path}: noindex`);
  else {
    const googlebot = tags.filter((tag) => attribute(tag, "name")?.toLowerCase() === "googlebot");
    const blockingDirective = /\b(?:noindex|nofollow|none)\b/i;
    assert(![...directives, ...googlebot.map((tag) => attribute(tag, "content") ?? "")]
      .some((value) => blockingDirective.test(value)), `${path}: crawlable metadata`);
    assert(!blockingDirective.test(response.headers.get("x-robots-tag") ?? ""), `${path}: no blocking proxy header`);
    assert(/<title>\s*[^<\s]/i.test(html), `${path}: page title`);
    assert(tags.some((tag) => attribute(tag, "name") === "description" && attribute(tag, "content")?.trim()),
      `${path}: page description`);
  }
  if (status === 200) {
    const canonicals = [...html.matchAll(/<link\b[^>]*>/gi)].map(([tag]) => tag)
      .filter((tag) => attribute(tag, "rel")?.toLowerCase() === "canonical");
    assert.equal(canonicals.length, 1, `${path}: one canonical`);
    assert.equal(new URL(attribute(canonicals[0], "href")).href, new URL(new URL(path, base).pathname, origin).href, `${path}: canonical domain and path`);
  }
  return text;
}

const { text: robots } = await read(new URL("/robots.txt", base));
const directives = robots.split(/\r?\n/).map((line) => line.match(/^(Allow|Disallow):\s*(.+)$/i)).filter(Boolean);
function allowed(path) {
  const matching = directives.filter(([, , prefix]) => path.startsWith(prefix)).sort((a, b) => b[2].length - a[2].length || (a[1].toLowerCase() === "allow" ? -1 : 1));
  return !matching.length || matching[0][1].toLowerCase() === "allow";
}
assert.equal(allowed("/"), enabled, "robots: public pages");
for (const path of ["/admin", "/admin/login", "/admin-tools/projects/1/preview", "/api/v1/services"]) {
  assert(!allowed(path), `robots: exclude ${path}`);
}
assert.equal(allowed("/api/v1/media/projects/approved.webp"), enabled, "robots: public photography is crawlable");
if (enabled) assert(robots.includes(`Sitemap: ${origin}/sitemap.xml`), "robots: canonical sitemap location");

const { text: xml } = await read(new URL("/sitemap.xml", base));
const locations = [...xml.matchAll(/<loc>(.*?)<\/loc>/g)].map(([, value]) => value.replaceAll("&amp;", "&"));
assert.equal(new Set(locations).size, locations.length, "sitemap: no duplicates");
const services = JSON.parse((await read(new URL("services", api))).text);
const projects = JSON.parse((await read(new URL("projects", api))).text).filter((project) => project.status === "published");
if (projects.length) staticPaths.push("/projects");
if (enabled) {
  const expected = [...staticPaths, ...services.map((service) => `/services/${encodeURIComponent(service.slug)}`), ...projects.map((project) => `/projects/${encodeURIComponent(project.slug)}`)]
    .map((path) => new URL(path, origin).href).sort();
  assert.deepEqual(locations.slice().sort(), expected, "sitemap: only canonical pages and published CMS records");
  for (const url of locations) {
    const parsed = new URL(url);
    assert.equal(parsed.origin, origin, "sitemap: public origin");
    assert(!parsed.search && !parsed.hash, "sitemap: no filters or fragments");
  }
} else assert.equal(locations.length, 0, "preview sitemap is empty");

const home = await page("/");
if (enabled) {
  const siteData = [...home.matchAll(/<script\b[^>]*type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/gi)]
    .map(([, json]) => JSON.parse(json)).find((data) => data["@type"] === "WebSite");
  assert.equal(siteData?.name, "TORENOVATE", "home: structured site name");
  assert.equal(siteData?.url, new URL("/", origin).href, "home: structured canonical site URL");
}
for (const path of new Set([...staticPaths, ...locations.map((url) => new URL(url).pathname)])) {
  if (path !== "/") await page(path);
}
if (!projects.length) await page("/projects", true);
for (const slug of ["general-contracting", "basement-renovation", "kitchen-renovation", "bathroom-renovation", "exterior-decks"]) {
  const published = services.some((service) => service.slug === slug);
  await page(`/services/${slug}`, !enabled || !published, published ? 200 : 404);
}
for (const path of ["/privacy", "/projects?service=kitchen-renovation", "/contact?service=kitchen-renovation"]) await page(path, true);
for (const path of ["/indexing-missing-page", "/services/indexing-missing-service", "/projects/indexing-missing-project"]) await page(path, true, 404);

// These routes are served by FastAPI rather than Next.js behind the production proxy.
for (const path of ["/admin/login", "/api/v1/health"]) {
  const url = new URL(path, api.origin);
  const { response } = await read(url);
  assert(/noindex/i.test(response.headers.get("x-robots-tag") ?? ""), `${path}: backend noindex header`);
}
console.log(`Indexing ${enabled ? "enabled" : "disabled"}: robots, ${locations.length} sitemap URLs, canonicals, query/privacy exclusions, 404s, and backend exclusions passed.`);
