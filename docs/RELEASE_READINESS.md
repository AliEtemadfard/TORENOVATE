# Release readiness

Current source baseline: 2026-11-08. The current migration head is
`20261108_06_service_only`. Projects use Service only; Category API names are
derived compatibility aliases. Admin permission/selector fixes and explicit
WebP MIME handling are included. The latest focused backend suite has 25 tests;
see [the maintenance README](README_MAINTENANCE_FA.md) for follow-up work.
The 2026-11-08 release check passed all 25 backend tests, Ruff, Alembic metadata
comparison, frontend lint/typecheck, and an isolated Turbopack production build.
The built CMS site passed 24 linked-URL checks and three expected HTTP 404 checks.
The matrix below includes the earlier Stage 5 validation record; production
deployment and browser/visual approval remain separate from source publication.

Status meanings: **PASS** means implemented and locally verified; **BLOCKED** means a
launch dependency is unresolved; **NOT TESTED** means no valid execution occurred;
**CLIENT INPUT REQUIRED** means approval or factual source material is missing.

## Acceptance matrix

| Area | Status | Evidence or blocker |
| --- | --- | --- |
| Public pages and navigation | PASS | Fixture production build checked 34 linked URLs and true 404s. CMS-rendered Home, Services, Projects, Process, About, and Contact were checked separately. |
| Five-service structure | PASS | API and both frontend modes enforce the five canonical slugs; the retained legacy Interior row is not public. |
| Six-step process | PASS | Fixture and CMS modes preserve the ordered six stages. |
| Project galleries | PASS | All three layouts, grouping, order, cover, missing stages, captions, dimensions, and illustrative markers passed API/HTML integration tests. |
| Lightbox interaction | NOT TESTED | Keyboard/focus/Escape/Previous/Next behavior is implemented and source-reviewed, but a real browser interaction run was unavailable. |
| CMS management | PASS | Authenticated integration tests cover workflow states, secure preview, batch upload, optimization, edit, cover, replacement, removal, and cleanup. |
| Exact admin form click-through | NOT TESTED | Login is tested through the real form; all project fields were not re-entered through browser automation. |
| Frontend/backend CMS integration | PASS | Disposable PostgreSQL migration, seeded CMS, FastAPI, Next.js production build, and unique-marker checks passed with no fixture fallback. Test DB/media were cleaned. |
| Administrative authentication | PASS | Unauthenticated redirect, CSRF, wrong password, valid login, signed session invalidation, and protected tools are tested. |
| Contact/quote function | PASS | Validated private storage, idempotency, honeypot, rate limit, UI states, admin review, and no public read route are tested. No email is claimed. |
| Mobile/tablet/desktop visual QA | NOT TESTED | Browser automation was unavailable. Execute the checklist below at 375, 768, and 1440 px. |
| Image processing/performance | PASS | Content validation, 12 MB/40 MP bounds, resize, EXIF removal, WebP output, lazy loading, and CMS image dimensions are verified. |
| Security controls | PASS | Focused automated checks cover auth, CSRF, CORS, Draft/Hidden and media access, traversal, upload limits, secrets boundary, and production cookie setting. Deployment controls remain below. |
| Trusted proxy/TLS/shared rate limit | BLOCKED | Requires selected ingress addresses, HTTPS configuration, and proxy-level quote throttling. |
| SEO implementation | PASS | Metadata, canonicals, noindex defaults, robots, CMS-only sitemap, published-only URLs, alt text, and 404 behavior are implemented. |
| Public SEO approval | CLIENT INPUT REQUIRED | Final HTTPS domain, service area, content, and explicit indexing approval are missing. |
| Database migrations | PASS | Local PostgreSQL reached `20261108_06_service_only`; isolated upgrade/downgrade/re-upgrade and `alembic check` passed, preserving project/media content. |
| Media persistence | BLOCKED | Production persistent volume/provider, permissions, capacity alerts, and lifecycle are not selected. |
| Backup plan | PASS | Database/media/configuration backup and isolated restore procedure are documented. |
| Backup restore rehearsal | NOT TESTED | Must be performed against the selected provider using an isolated restore target. |
| Deployment configuration | BLOCKED | Runbook and examples exist, but hosting, TLS, domain, monitoring, and secrets manager are not configured. |
| Approved client content | CLIENT INPUT REQUIRED | Real projects/photos, reviews, awards, credentials, insurance/WSIB, warranty, contact details, logo, and final copy remain unapproved. |
| Privacy/legal approval | CLIENT INPUT REQUIRED | Interim notice is truthful, but retention, deletion, privacy contact, provider disclosure, effective date, and final legal approval are missing. |

## Readiness distinctions

- **Technically implemented:** public routes, CMS contract, media workflow, quote storage,
  security boundaries, SEO controls, and deployment/backup documentation.
- **Tested locally:** backend tests, fixture build/routes, a real disposable PostgreSQL
  CMS build, API-to-Next rendering, migrations, and authenticated admin/tool routes.
- **Ready for client design approval:** yes, using fixture mode or approved Draft content.
- **Ready for production deployment:** no. The BLOCKED and CLIENT INPUT REQUIRED rows
  above must be closed first.

## Manual visual and browser QA checklist

Run against the final production-like CMS build, not fixture mode, at approximately
375 px, 768 px, and 1440 px:

- Header, mobile navigation, footer, skip link, focus indicators, and no horizontal overflow.
- Home hero crop, CTA order, featured projects, reviews/credibility/warranty, and six-step preview.
- Services overview and all five details: image crop, headings, lists, related projects, and quote links.
- Portfolio filters and cards; verify Draft/Hidden content never appears.
- One project per gallery type: aspect ratios, missing stages, captions, illustrative labels,
  cover, and responsive grids.
- Lightbox with mouse/touch, Enter/Space activation, Escape, Arrow Left/Right,
  Previous/Next, Tab/Shift+Tab containment, close-button focus, and focus restoration.
- Process, About, Contact, Privacy, 404, and error/retry states.
- Quote form: browser validation, server error, offline error, rate-limit message,
  success state, double-click suppression, and mobile keyboard/controls.
- CMS login, project edit, media manager, secure preview, quote review, mobile usability,
  CSRF expiry/error behavior, and logout.
- Check for overlap, clipped text, poor contrast, stretched/cropped images, cumulative
  layout shift, and readable long content.

Record screenshots and defects. Do not mark the visual rows PASS from code inspection.

## Exact launch sequence

1. Obtain and approve all client content and legal/privacy decisions.
2. Select hosting, PostgreSQL, durable media storage, secret management, monitoring,
   TLS, and final domains.
3. Configure trusted proxy IPs, request-size limits, shared quote throttling, CORS,
   and production environment variables.
4. Back up, migrate, and load approved CMS content with `SITE_INDEXABLE=false`.
5. Run the automated matrix and the manual browser checklist on the staging deployment.
6. Run and document an isolated database/media restore rehearsal.
7. Obtain client design/content approval and technical release approval.
8. Deploy, complete post-deployment verification, then explicitly enable indexing.

No commit, push, merge, or deployment is part of Stage 5.

## Closing validation evidence

- `python -m pytest -q`: **23 passed**.
- `python -m ruff check app tests alembic scripts`: **passed**.
- `python -m ruff format --check app tests alembic scripts`: **passed**.
- `npm run lint`: **passed**.
- `npm run typecheck`: **passed**.
- `npm run build`: **passed** in fixture mode and in the isolated CMS mode.
- `npm run check:routes`: **passed**, 34 linked URLs plus gallery/fallback/query/404 checks.
- `npm run check:cms`: **passed** against migrated disposable PostgreSQL content.
- Local PostgreSQL `alembic upgrade head`, `alembic current`, and `alembic check`: **passed**.
- Tracked-secret check: local `.env` files are ignored and no committed private key or
  configured admin secret/password hash was found.
- `git diff --check`: **passed**.
- Browser interaction and visual viewport automation: **not run**.
