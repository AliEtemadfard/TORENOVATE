// Run against a locally running production build. No browser dependency needed.
import assert from "node:assert/strict";

const base = new URL(process.argv[2] ?? "http://127.0.0.1:3000");
assert(["localhost", "127.0.0.1", "[::1]"].includes(base.hostname), "Use a local test server");

async function read(path, expectedStatus = 200) {
  const response = await fetch(new URL(path, base), { signal: AbortSignal.timeout(15000) });
  assert.equal(response.status, expectedStatus, `${path}: HTTP status`);
  // Strip the RSC payload so checks concern the rendered HTML, not serialized data.
  const source = await response.text();
  // Next.js can deliver a dynamic not-found fallback in its RSC payload for
  // hydration. Assert status/content here; browser QA checks the resulting DOM.
  if (expectedStatus === 404) {
    assert(source.includes("Page not found"), `${path}: not-found recovery content`);
    return source;
  }
  const html = source.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, "");
  assert.equal((html.match(/<main\b/g) ?? []).length, 1, `${path}: one main landmark`);
  assert.equal((html.match(/<h1\b/g) ?? []).length, 1, `${path}: one page heading`);
  return html;
}

const pending = ["/", "/about", "/process", "/services", "/projects", "/contact", "/privacy"];
const visited = new Set();
while (pending.length) {
  const path = pending.shift();
  if (visited.has(path)) continue;
  assert(visited.size < 100, "Unexpected navigation loop or excessive routes");
  visited.add(path);
  const html = await read(path);
  for (const match of html.matchAll(/<a\b[^>]*href="([^"]+)"/g)) {
    const href = match[1].replaceAll("&amp;", "&");
    if (href.startsWith("/") && !href.startsWith("//")) {
      const url = new URL(href, base);
      pending.push(url.pathname + url.search);
    }
  }
}
const cards = (html) => (html.match(/<article\b[^>]*class="card project-card"/g) ?? []).length;
const servicesHtml = await read("/services");
const serviceSlugs = [...new Set([...servicesHtml.matchAll(/href="\/services\/([^"/?#]+)"/g)].map((match) => match[1]))];
assert.equal((servicesHtml.match(/<article\b[^>]*class="card service-card/g) ?? []).length, serviceSlugs.length, "Each published service has one card");
for (const slug of serviceSlugs) {
  const servicePage = await read(`/services/${slug}`);
  for (const match of servicePage.matchAll(/<img\b[^>]*src="(https?:\/\/[^"<>]+\/api\/v1\/media\/services\/[^"<>]+)"/g)) {
    const image = await fetch(match[1].replaceAll("&amp;", "&"), { signal: AbortSignal.timeout(15000) });
    assert.equal(image.status, 200, `${slug}: uploaded service image loads`);
    assert(image.headers.get("content-type")?.startsWith("image/"), `${slug}: media is an image`);
  }
}

const processHtml = await read("/process");
const stepTitles = (html) => [...html.matchAll(/<strong>(.*?)<\/strong>/g)].map((match) => match[1]);
assert.deepEqual(stepTitles(await read("/")), stepTitles(processHtml), "Home and Process share the same ordered stages");

const legacyService = await fetch(new URL("/services/interior-renovation", base), {
  redirect: "manual",
  signal: AbortSignal.timeout(15000),
});
assert([307, 308].includes(legacyService.status), "Legacy Interior Renovation redirect status");
assert.equal(legacyService.headers.get("location"), "/services/general-contracting", "Legacy service redirect target");

const projectsHtml = await read("/projects");
const projectCount = cards(projectsHtml);
let contact;
if (projectCount && projectsHtml.includes('/projects/willowdale-full-home-refresh')) {
  assert.equal(cards(await read("/projects?service=basement-renovation")), 1);
  assert.equal(cards(await read("/projects?service=unknown")), projectCount);
  assert.equal(cards(await read("/projects?service=kitchen-renovation&service=basement-renovation")), projectCount);
  assert.equal(cards(await read("/projects?service=basement-renovation&category=kitchen-renovation")), 1);
  assert.equal(cards(await read("/projects?category=basement-renovation")), 1);
  assert.equal(cards(await read("/projects?category=unknown")), projectCount);
  assert.equal(cards(await read("/projects?category=kitchen-renovation&category=basement-renovation")), projectCount);

  const fullGallery = await read("/projects/willowdale-full-home-refresh");
  assert(fullGallery.includes('data-gallery-layout="before-during-after"'), "Before/During/After gallery layout");
  const galleryMarkup = fullGallery.slice(fullGallery.indexOf('data-gallery-layout="before-during-after"'));
  const beforeIndex = galleryMarkup.indexOf("Before - neutral layout placeholder");
  const duringIndex = galleryMarkup.indexOf("During construction - neutral layout placeholder");
  const afterIndex = galleryMarkup.indexOf("completed residential interior");
  assert(beforeIndex >= 0 && beforeIndex < duringIndex && duringIndex < afterIndex, "Deterministic stage and image ordering");
  assert(fullGallery.includes('/images/illustrative-general-contracting.png'), "Explicit project cover is rendered");

  const beforeAfterGallery = await read("/projects/modern-basement-richmond-hill");
  assert(beforeAfterGallery.includes('data-gallery-layout="before-after"'), "Before/After gallery layout");
  assert(!beforeAfterGallery.includes("During construction</h3>"), "Empty During stage is omitted");

  const finalOnlyGallery = await read("/projects/calm-ensuite-markham");
  assert(finalOnlyGallery.includes('data-gallery-layout="final-only"'), "Final-only gallery layout");
  assert(finalOnlyGallery.includes("Final project photography"), "Final-only heading");
  assert(!finalOnlyGallery.includes(">Before</h3>"), "Empty Before stage is omitted");

  const coverFallback = await read("/projects/bright-main-floor-vaughan");
  assert(coverFallback.includes('/images/hero-illustrative-kitchen.png'), "Unavailable configured cover falls back safely");
  assert(!coverFallback.includes("Approximate location"), "Missing optional location is omitted");
  assert(!coverFallback.includes("Project status"), "Missing optional status is omitted");

  const noImages = await read("/projects/cedar-deck-aurora");
  assert(noImages.includes("Project photography is not available yet."), "Missing gallery images show a safe fallback");
  assert(noImages.includes("Photo unavailable"), "Missing cover image shows a labelled fallback");
  assert(!noImages.includes('src=""'), "Missing images never render an empty source");

  contact = await read("/contact?project=modern-basement-richmond-hill&service=kitchen-renovation");
  assert(contact.includes("Inspired by:"), "Project context reaches contact");
  assert.match(contact, /<input\b(?=[^>]*name="project")(?=[^>]*value="modern-basement-richmond-hill")[^>]*>/);
} else if (projectCount) {
  // Managed portfolios contain owner content, not the fixed fixture slugs/counts.
  const serviceFilter = cards(await read("/projects?service=basement-renovation"));
  assert(serviceFilter <= projectCount);
  assert.equal(cards(await read("/projects?category=basement-renovation")), serviceFilter);
  assert.equal(cards(await read("/projects?service=basement-renovation&category=kitchen-renovation")), serviceFilter);
  assert.equal(cards(await read("/projects?service=unknown")), projectCount);
  assert.equal(cards(await read("/projects?category=unknown")), projectCount);
  assert.equal(cards(await read("/projects?service=kitchen-renovation&service=basement-renovation")), projectCount);
  assert.equal(cards(await read("/projects?category=kitchen-renovation&category=basement-renovation")), projectCount);
  const paths = new Set([...projectsHtml.matchAll(/href="(\/projects\/[^"?#]+)"/g)].map((match) => match[1]));
  assert(paths.size > 0, "Published CMS projects have detail links");
  for (const path of paths) {
    const detail = await read(path);
    assert(detail.includes('data-gallery-layout="') ||
      (detail.includes('class="gallery-empty"') && detail.includes("Project photography is not available yet.")),
    `${path}: managed gallery or the supported empty-gallery state`);
  }
  contact = await read("/contact?service=basement-renovation");
} else {
  assert(projectsHtml.includes("No projects to display yet"), "Empty CMS shows an honest portfolio state");
  assert.equal(cards(await read("/projects?category=basement-renovation")), 0);
  assert.equal(cards(await read("/projects?service=basement-renovation")), 0);
  contact = await read("/contact?service=basement-renovation");
}

assert(contact.includes("Submit quote request"), "Functional quote submission control");
assert(!contact.includes("Preview only"), "Prototype-only quote copy removed");
assert.match(contact, /<textarea\b(?=[^>]*name="description")(?=[^>]*required)/, "Required project description");
assert.match(contact, /<input\b(?=[^>]*name="website")/, "Quote honeypot field");
assert.match(contact, /<form\b(?=[^>]*class="quote-form")(?=[^>]*method="post")/, "No-JavaScript fallback uses POST");
if (serviceSlugs.includes("basement-renovation")) assert.match(contact, /<option\b(?=[^>]*value="basement-renovation")(?=[^>]*selected)[^>]*>/, "Selected service reaches quote form");
const invalid = await read("/contact?service=unknown&project=unknown");
assert(!invalid.includes("Inspired by:"), "Unknown project ignored");
assert(!invalid.includes("Selected service:"), "Unknown service ignored");
const repeated = await read("/contact?service=basement-renovation&service=kitchen-renovation");
assert(!repeated.includes("Selected service:"), "Ambiguous values ignored");

const home = await read("/");
const privacy = await read("/privacy");
assert(!/client confirmation required|require client approval before launch/i.test(privacy),
  "Privacy page has no release placeholders");
assert(home.includes("torenovate-logo-full.png"), "Full approved logo rendered");
assert(home.includes("torenovate-logo-compact.png"), "Compact approved logo rendered");
const reviewCount = (home.match(/class="review"/g) ?? []).length;
assert(reviewCount > 0 || home.includes("Approved customer reviews will appear here when available."),
  "Managed reviews or the explicit empty state render without hardcoded review fallback");
// Empty review-profile URLs intentionally hide their buttons. Owner-managed
// review names, URLs, and warranty copy must not be asserted as fixed fixtures.
const warrantyMarkup = (html) => html.match(/<aside class="warranty-panel"[\s\S]*?<\/aside>/)?.[0] ?? "";
assert.equal(warrantyMarkup(home), warrantyMarkup(processHtml), "Home and Process share warranty content or its removal");
assert.equal(warrantyMarkup(home), warrantyMarkup(await read("/about")), "About owns the same shared warranty");
assert(!home.includes("Official award details and profile link pending"), "Unverified award is not published");

function recognitionMarkup(html) {
  const start = html.indexOf('<div class="recognition-layout');
  assert(start >= 0, "Shared reviews/recognition panel exists");
  const tags = /<\/?div\b[^>]*>/g;
  tags.lastIndex = start;
  let depth = 0;
  for (let tag; (tag = tags.exec(html));) {
    depth += tag[0].startsWith("</") ? -1 : 1;
    if (depth === 0) return html.slice(start, tags.lastIndex);
  }
  assert.fail("Shared recognition markup must be balanced");
}
assert.equal(recognitionMarkup(await read("/about")), recognitionMarkup(home),
  "About uses the same Home reviews, approval/order, profile links, and award");

for (const path of ["/missing-page", "/services/missing-service", "/projects/missing-project"]) {
  const html = await read(path, 404);
  assert(html.includes("Page not found"), `${path}: not-found content`);
}
console.log(`Checked ${visited.size} linked URLs, ${projectCount ? "project galleries" : "empty-project handling"}, service/quote content, and 3 true HTTP 404s.`);
