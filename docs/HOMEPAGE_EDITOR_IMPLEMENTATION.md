# Homepage Editor Implementation

Implemented and checked locally on **15 November 2026**.

The existing admin now has one **Homepage** entry at `/admin/homepage`. Owners
can edit hero text and photography, every specified company-introduction field,
ordered manual reviews, and Google Reviews/HomeStars URLs without source or JSON.
The form reuses `PageContent(page_key="home")`; generic Page Content forms exclude
Home and reject competing creation/editing paths.

## Owner use

Sign in to the existing backend admin and choose **Homepage**. Edit the four
labeled sections, then use **Save changes**, **Save and publish**, or **Save and
unpublish**. Refresh the public homepage to see published changes. Save preserves
the current publication status; saving a published page updates it immediately.
There is no independent staged draft of a published page.

See [the practical owner guide](../structure/OWNER_GUIDE.md) and
[the complete homepage reference](../structure/README.md).

## Behavior

- Hero uploads reuse the authenticated storage/optimizer, actual-content
  validation, 12 MiB/40-megapixel limits, EXIF removal, and WebP optimization.
  The form shows the current custom image and a local preview of a new file.
  Replacement and default restoration work without changing an asset path.
- The existing hero crop, overlay, text hierarchy, and responsive layout remain.
  Default imagery always has its illustrative notice. Custom photography retains
  it until the owner explicitly marks the image as approved real photography.
- Introduction fields use plain inputs/textareas. Internal paths and safe HTTP(S)
  destinations are supported; an empty link label/destination hides the link.
- Reviews support create/edit/delete, up/down ordering, optional 1–5 stars,
  optional readable date/source URL, and explicit approval. New reviews start
  unapproved; legacy approvals are not inferred. Existing extra review metadata
  is preserved while known fields are edited. Deletion is confirmed and applied
  on save.
- Only approved reviews reach public Home output. Empty/deleted/disabled reviews
  never restore old source quotations. Empty profile URLs hide their buttons.
  About reads the same Home reviews, profiles, and awards. Legacy About-specific
  recognition data is retained but ignored. There is no platform synchronization.
- Unrelated Home keys, credibility, awards, warranty, SEO overrides, and body
  data are preserved. The existing first-award panel is unchanged. Service,
  project, media, header/footer, and SEO functionality remain in their existing
  implementation boundaries.
- Backend validation covers text lengths, URLs, ratings, approval state, and
  uploads. Signed owner sessions and CSRF protection are reused. A content-version
  check rejects stale forms; existing-row saves use a database row lock.

## Persistence and migration

**No database migration was added or required.** Hero text uses existing
`headline`/`intro`; image metadata, introduction, reviews, and profile links use
the existing JSON column. A missing Home record is created on its first
successful save. Existing explicit review approval is retained; historical source
reviews are not imported automatically.

Hero files live under `MEDIA_DIR/pages/`. Public media authorization accepts only
the image currently selected by a published Home record. Replaced/removed files
are retained privately to avoid deleting shared references. Automated cleanup of
these retained files is not included. Keep the existing persistent-volume and
backup arrangements.

The developer database was inspected read-only and had no Home record at the
start. Acceptance tests used a separately created PostgreSQL database and
separate media directory; no test homepage/reviews were inserted into the
developer database.

## Changed files

| Area | Files |
| --- | --- |
| New backend owner form/template | `backend/app/admin/homepage.py`, `backend/app/admin/templates/homepage.html` |
| New validation/content helpers | `backend/app/schemas/homepage.py`, `backend/app/services/homepage.py` |
| Existing backend integration | `backend/app/admin/setup.py`, `backend/app/api/v1/endpoints/content.py`, `backend/app/services/media.py` |
| Template packaging | `backend/pyproject.toml` |
| Backend regression tests | `backend/tests/test_homepage.py` |
| Homepage and shared reviews | `frontend/src/app/(public)/page.tsx`, `frontend/src/components/trust-sections.tsx` |
| Frontend types/link safety | `frontend/src/lib/content.ts`, `frontend/src/lib/links.ts` |
| Existing route smoke expectations | `frontend/scripts/check-routes.mjs` |
| Documentation | Root `README.md`, `docs/architecture.md`, `structure/README.md`, `structure/OWNER_GUIDE.md`, this report |

No runtime dependency, new environment variable, unrelated content model, or
additional CMS framework was added. Backend template files are included in
package data.

## Executed checks

| Check | Result |
| --- | --- |
| Full backend pytest suite | **40 passed** |
| Ruff check across backend app/tests/migrations | Passed |
| Ruff format check on changed Python files | Passed |
| Frontend lint | Passed |
| Frontend typecheck | Passed |
| Frontend production build | Passed |
| Existing public-route checker against the isolated CMS-backed production server | **25 linked URLs and 3 expected HTTP 404s passed** |
| PostgreSQL + production frontend + headless Chrome acceptance flow | Passed |
| Desktop/mobile screenshots | Captured and visually inspected |

The browser flow exercised actual login and forms, local upload preview,
hero text/image save, public image delivery, replacement/default restoration,
all introduction fields, unapproved-review privacy, approval/edit/order,
disable/delete, empty platform links/reviews, public refresh without rebuilding,
mobile navigation, and existing service/featured-project rendering. It checked
horizontal overflow with long introduction copy at a 390px mobile viewport and
also exercised a 1440px desktop viewport. The native browser-control service was
unavailable; headless Chrome provided the browser checks instead.

Backend tests additionally exercise JPEG/PNG/WebP processing, invalid uploads and
URLs, rating limits, unpublished media access, CSRF/auth restrictions, stale
saves, legacy approval/metadata retention, and the generic Home editing guard.
The existing route checker was updated because its previous assertions required
the very hardcoded fallback reviews this change intentionally removes.

## Remaining limits and release checks

- Adding/deleting/reordering review cards and local file preview require
  JavaScript. Existing text fields can still be saved without it.
- There is a maximum of 100 review entries in this form. Dates remain readable
  text to preserve existing date formats. There is no live import, scheduling,
  separate revision history, or page builder.
- Other fixed Home sections, process-preview integration, styling/layout,
  logos/header/footer, and Home SEO wiring remain developer tasks. Credibility,
  awards, and warranty data are preserved but have no new visual editor here.
- Real devices, other browser engines, external review-source accuracy,
  production-domain/proxy/media configuration, and production deployment were
  **NOT TESTED**. Confirm them during the existing deployment/content-approval
  workflow. This implementation was not deployed or pushed.
