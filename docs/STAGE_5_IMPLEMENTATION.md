# Stage 5 implementation

## Outcome

Stage 5 completes the integration and release-preparation work without committing,
pushing, merging, or deploying. The public fixture mode and CMS mode were tested
independently. CMS mode used a disposable PostgreSQL database migrated from zero to
the current head; its test database and media were removed after verification.

The application is technically integrated, but it is not approved for production.
Real client content, a final privacy policy, browser visual QA, hosting/TLS/storage
decisions, and a provider-specific backup restore rehearsal remain outstanding.

## Quote-request workflow

The former preview-only form now posts to `POST /api/v1/quote-requests` and stores a
private `QuoteRequest` record. The workflow includes:

- required name, email, and project description;
- server-side email, length, service, and project-reference validation;
- client success/error/submitting states and duplicate-button suppression;
- an idempotency key so retries do not create duplicate records;
- a honeypot and a basic per-process rate limiter;
- a private CMS list/detail view where only inquiry status is editable;
- no public read endpoint, email delivery, attachment upload, CRM, or sales pipeline.

Migration `20261103_04_quote_requests` was applied to the configured local PostgreSQL
database. Existing counts remained 6 services, 6 categories, 0 projects, 0 project
images, and 0 page records; the new quote table began with 0 records. `alembic check`
reported no pending schema operations.

Email is intentionally not claimed. The agreed Version 1 workflow is private CMS
storage. If the owner later requires notifications, SMTP/API credentials and a
separate approved change will be needed.

## CMS and frontend integration

The disposable PostgreSQL run proved that CMS mode did not silently use fixtures:

- API service descriptions contained a unique CMS marker.
- Exactly the five canonical service slugs were returned and rendered.
- CMS Home, About, Process, and Contact markers appeared in rendered Next.js HTML.
- The six process stages remained in the approved order.
- Approved review/credibility/warranty test content rendered; an unapproved item did not.
- Three Published projects rendered all three gallery layouts.
- Explicit cover selection, stage ordering, optional captions, illustrative labels,
  image dimensions, and Featured homepage behavior were observed in API/HTML checks.
- A Draft test project returned 404 and did not appear in the portfolio.
- A fake `.invalid` quote request was stored once and an identical retry returned the
  same request ID.

The fixture-mode production build independently checked 34 linked URLs, five
services, the six-stage process, three galleries, missing-image/cover fallbacks,
query edge cases, the functional quote form, and three true HTTP 404 responses.

## Administrative workflow

Automated integration tests use in-memory SQLite and temporary media so no real
record or file is changed. The combined coverage verifies:

- real Starlette Admin login form, CSRF token, failed login, successful login, and
  authenticated dashboard access;
- Draft creation semantics and absence from public APIs;
- three projects representing Before/During/After, Before/After, and Final Only;
- multiple images, stages, ordering, cover selection, alt text, optional captions,
  illustrative state, secure preview, publishing, Featured, Hidden, and private media;
- batch upload/optimization, metadata edit, replacement, cover change, removal, and
  safe file deletion through authenticated admin-tools HTTP routes.

Project creation/content edits and status transitions are exercised at the ORM/API
integration boundary rather than by browser-clicking every Starlette Admin form.
That exact UI workflow remains part of the manual pre-launch acceptance test.

## Preview decision

The authenticated server-rendered preview remains in place. Reusing the exact Next.js
page would require a deployment-origin decision and a cross-application draft-auth
contract. Adding that infrastructure in Stage 5 would expand scope and risk exposing
Draft content. The existing preview now resolves protected uploaded images correctly,
requires the owner session, and returns both a `noindex,nofollow` meta directive and
`X-Robots-Tag` header.

## Security and performance changes

- CORS allows only GET and POST and only configured origins outside development.
- Quote input is validated and stored without a public read API.
- Existing signed session, production Secure cookie, CSRF, upload size/pixel/content
  checks, generated WebP names, bounded storage roots, and Published-only media rules
  remain covered by tests.
- Public project-image responses now include stored width/height. Cards, hero images,
  gallery thumbnails, and lightbox images use those dimensions where available to
  reduce layout shifts; legacy fixture images remain compatible.
- Sitemap generation remains disabled unless a valid HTTPS `SITE_URL`, explicit
  indexing opt-in, and CMS mode are all present. Public CMS endpoints already exclude
  Draft/Hidden projects, so they cannot enter the sitemap.
- A truthful interim privacy notice now describes quote storage and clearly identifies
  the legal/client decisions still required.

Deployment-specific limitations remain: shared rate limiting, trusted proxy IPs,
TLS, monitoring, persistent-volume permissions/capacity, backup automation, and a
restore rehearsal must be verified on the selected platform.

## Automated results

- Backend tests: 23 passed.
- Backend Ruff lint: passed.
- Frontend ESLint: passed.
- Frontend typecheck: passed.
- Fixture production build and route check: passed.
- CMS/PostgreSQL production build and integration check: passed.
- Local main database migration and `alembic check`: passed.
- Browser/UI automation: not run; no usable browser automation surface was available.
- Destructive restore test: not run.

The final repository-wide format check, final build, route check, and
`git diff --check` passed in the closing validation pass.

## Content readiness

The following remain visibly provisional or unpublished and require client input:

- approved project records, real photography, cover/stage/order choices, captions,
  locations, scopes, and permission to publish;
- official logo/wordmark and replacement of AI-generated illustrative images;
- verified customer testimonials and permission, Google/HomeStars URLs, exact award
  names/years, links, and permitted badge assets;
- evidence and approved wording for credentials, insurance, WSIB, subcontractor roles,
  and licences;
- approved workmanship warranty terms and exclusions;
- production phone/email/address/service area and final Home/About/Process copy;
- final privacy policy, privacy contact, effective date, inquiry retention/deletion
  rules, hosting-provider disclosures, and any required cookie language;
- final public domain and SEO service-area wording.

Warnings such as `(Client confirmation required)` and illustrative labels were retained.
