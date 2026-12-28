// Run against a local CMS-backed Next.js production build and its isolated API.
import assert from "node:assert/strict";

const site = new URL(process.argv[2] ?? "http://127.0.0.1:3015");
const api = new URL(process.argv[3] ?? "http://127.0.0.1:8015/api/v1/");
for (const url of [site, api]) {
  assert(["localhost", "127.0.0.1", "[::1]"].includes(url.hostname), "Use local QA servers");
}

async function json(path, expectedStatus = 200) {
  const response = await fetch(new URL(path, api), { signal: AbortSignal.timeout(15000) });
  assert.equal(response.status, expectedStatus, `${path}: API status`);
  return expectedStatus === 200 ? response.json() : null;
}

async function html(path) {
  const response = await fetch(new URL(path, site), { signal: AbortSignal.timeout(15000) });
  assert.equal(response.status, 200, `${path}: page status`);
  const source = await response.text();
  return source.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, "");
}

const canonical = [
  "general-contracting",
  "basement-renovation",
  "kitchen-renovation",
  "bathroom-renovation",
  "exterior-decks",
];
const services = await json("services");
assert.deepEqual(services.map((item) => item.slug).sort(), [...canonical].sort());
assert(services.every((item) => item.description.includes("CMS Stage 5 integration marker")));

const projects = await json("projects");
assert.equal(projects.length, 3);
assert(!projects.some((item) => item.slug === "cms-stage5-draft-hidden"));
assert.equal((await fetch(new URL("projects/cms-stage5-draft-hidden", api))).status, 404);
assert.deepEqual(new Set(projects.map((item) => item.galleryLayout)), new Set([
  "before-during-after", "before-after", "final-only",
]));
assert(projects.every((item) => item.coverImageId && item.images.every((image) => image.width === 640 && image.height === 420)));

const home = await html("/");
assert(home.includes("CMS Stage 5 Home Marker"));
assert(home.includes("CMS QA final-only"), "featured CMS project reaches home");
assert(!home.includes("Illustrative portfolio preview"), "fixture marker must not leak into CMS mode");

const servicesPage = await html("/services");
assert.equal((servicesPage.match(/class="card service-card/g) ?? []).length, 5);
for (const slug of canonical) {
  const page = await html(`/services/${slug}`);
  assert(page.includes("CMS Stage 5 integration marker"), `${slug}: CMS body`);
}

const portfolio = await html("/projects");
assert(!portfolio.includes("CMS QA draft must stay private"));
for (const project of projects) {
  assert(portfolio.includes(project.title), `${project.slug}: portfolio card`);
  const detail = await html(`/projects/${project.slug}`);
  assert(detail.includes(`data-gallery-layout="${project.galleryLayout}"`));
  assert(detail.includes("width=\"640\""));
  assert(!detail.includes("Illustrative gallery preview"), "Image sample notices are removed");
}

const processPage = await html("/process");
assert(processPage.includes("CMS Stage 5 Process Marker"));
for (const title of ["Site Visit &amp; Consultation", "Estimate", "Contract", "Construction", "Handover", "Warranty &amp; Support"]) {
  assert(processPage.includes(title), `${title}: CMS six-step process`);
}
const about = await html("/about");
assert(about.includes("CMS Stage 5 About Marker"));
assert(about.includes("Approved CMS QA review."));
assert(home.includes("Approved CMS QA review."), "Home owns the shared reviews");
assert(!about.includes("Legacy About review must not render."), "About has no separate review source");
assert(!about.includes("Must not render"));
assert(about.includes("QA warranty marker"));

const contact = await html("/contact");
assert(contact.includes("CMS Stage 5 Contact Marker"));
assert(contact.includes("Submit quote request"));
assert(!contact.includes("Preview only"));

const quotePayload = {
  name: "Stage Five QA",
  email: "qa@example.invalid",
  service: "general-contracting",
  project: "cms-stage5-final",
  description: "Isolated integration request for local QA only.",
  idempotencyKey: "stage5-http-integration-123456",
};
async function submitQuote() {
  const response = await fetch(new URL("quote-requests", api), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(quotePayload),
    signal: AbortSignal.timeout(15000),
  });
  assert.equal(response.status, 201, "quote request status");
  return response.json();
}
const firstQuote = await submitQuote();
const repeatedQuote = await submitQuote();
assert(Number.isInteger(firstQuote.requestId), "stored quote request ID");
assert.equal(repeatedQuote.requestId, firstQuote.requestId, "idempotent duplicate submission");

console.log("CMS integration passed: PostgreSQL content, five services, six process stages, three galleries, visibility, featured content, trust content, and idempotent quote storage.");
