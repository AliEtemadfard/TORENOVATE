# Application architecture

The current source baseline and future update workflow are summarized in
[the maintenance README](README_MAINTENANCE_FA.md). Source is maintained on `main`;
local credentials, client reference notes, database/media backups, and uploaded
content remain outside Git. Production deployment is a separate operation.

## Scope

The current implementation consists of the public website and an owner-managed
content system. It includes persisted service/project/page data, authenticated
administration, optimized media uploads, publication controls, and public read
APIs. It includes private Version 1 quote-request storage, but not email delivery,
CRM, customer accounts, or deployment infrastructure. The public route specification remains in
`TORENOVATE_INFORMATION_ARCHITECTURE.md`.

## Runtime relationship

```text
Browser
  -> Next.js frontend
  -> FastAPI API (/api/v1)
  -> PostgreSQL
```

The frontend and backend are separate applications and can be developed or
deployed independently. Browser-facing environment variables use Next.js's
`NEXT_PUBLIC_` convention. Backend configuration is loaded from environment
variables through Pydantic Settings.

The root `environment.yml` is the canonical backend development environment.
It installs `backend/` in editable mode and declares `PYTHONNOUSERSITE=1` to
exclude Python's per-user package directory. Existing environments must also set
that variable through `conda env config vars`. Use `python -m ...` commands to
bind tools to the environment's interpreter; see the verified update workflow in
the README. This does not isolate arbitrary `PYTHONPATH` overrides.

## Frontend

`frontend/` uses Next.js, React, TypeScript, and the App Router. `src/app/layout.tsx`
owns only the document and shared styles. Routes under `src/app/(public)` share
the public header, footer, and main landmark; the group does not change URLs.
Future `/admin` routes can have an independent layout outside this group.

Reusable UI belongs in `src/components`; feature-oriented code belongs in
`src/features`; non-UI helpers and public view types belong in `src/lib` and
`src/types`. `src/lib/content.ts` is the current content access boundary. Only
this module imports the mock service/project collections; interactive components
receive the minimal props they need. Replace its source with FastAPI reads when
the API contract is agreed. The TypeScript view types are not database schemas.

`src/lib/content.ts` is the content access boundary. CMS mode reads only published
services and projects and never merges fixture copy into missing or empty CMS
fields. Without `CMS_API_URL`, local fixtures remain available for layout work.
React request-scoped memoization shares API responses between metadata, page,
footer, and other server components without caching them across requests. Editing
published CMS content appears after refresh without a rebuild.
CMS requests use `CMS_API_URL` from the Next.js server. When FastAPI returns media
links on that internal origin, the frontend translates the media path to
`NEXT_PUBLIC_API_URL` for browsers and social preview metadata. Both API URLs
must reach the same deployment.

The public footer embeds the frontend Git revision at build time. Builds from
source exports can use `TORENOVATE_BUILD_SHA` as the revision when Git metadata
is unavailable. The revision identifies the frontend source used for the build.

Search indexing is an explicit release setting shared by page metadata,
`robots.txt`, and `sitemap.xml` through `src/lib/indexing.ts`. Local and staging
previews default to noindex. An enabled release fails configuration validation
unless `SITE_URL` is a public HTTPS domain origin and `CMS_API_URL` is a valid
versioned API URL. The sitemap uses raw published CMS services rather than the
navigation fixtures and includes only published projects. The portfolio is
indexable and listed in the sitemap once at least one project is published.
Unpublished services return 404 and leave all public discovery paths.
Filter/context URLs, Privacy, and not-found pages remain noindex. Public-page
links remain followable on an enabled site. The homepage identifies the preferred
site name with `WebSite` structured data. Robots excludes admin/tool/API routes while allowing published
media. FastAPI adds `X-Robots-Tag: noindex, nofollow` to its responses except
successful public image responses. These controls do not replace authentication
or publication checks. Optional `GOOGLE_SITE_VERIFICATION` supports Search Console
URL-prefix verification. See [the indexing deployment guide](INDEXING_DEPLOYMENT.md).

Stage 3 adds a frontend-only project presentation adapter in `src/lib/projects.ts`.
It converts the existing grouped CMS image arrays or the newer unified fixture image
collection into one ordered view model with explicit gallery stages and configurable
cover selection. Public portfolio components consume only that normalized model.
This began as a compatibility boundary rather than a backend contract; Stage 4 now
implements image management, cover relationships, project workflow, and schema support.

Stage 4 implements those CMS contracts while retaining the adapter for older API
responses and fixture mode. Published responses provide unified ordered images,
cover selection, gallery layout, optional project metadata, and related slugs.
Structured published PageContent can supply approved Home, About, Process, trust,
review, award, warranty, and contact data without changing page layouts.

The owner-facing **Homepage** view at `/admin/homepage` edits the existing
`PageContent(page_key="home")` record using normal fields. Hero text remains in
`headline`/`intro`; hero metadata, company introduction, ordered reviews, and
platform links use the existing `structured_data` JSON column. No additional
content table or database migration is required. Other Home keys and existing
SEO/body data survive each save. Generic Page Content forms exclude and protect
Home so the dedicated form is the single editing path. Its template is packaged
with the backend and extends the existing Starlette Admin layout/authentication.

The form validates lengths, HTTP(S) URLs, internal introduction destinations,
review ratings, and explicit approvals on the server. New reviews are unapproved;
legacy approvals are never inferred. A content-version check rejects stale forms;
existing-row saves lock the record during the update. Save preserves publication
status, while explicit publish/unpublish actions change it. There is no separate
draft revision of a published Home record.

Hero uploads reuse `OptimizedImageStorage` in the `pages/` folder of `MEDIA_DIR`.
Only the image currently referenced by a published Home record is served through
`/api/v1/media/pages/...`; owner thumbnails remain authenticated. Image metadata
is projected to a public URL/alt/authenticity object rather than exposing storage
metadata. Replacing/removing a selection retains old files to avoid deleting
shared references; they lose public homepage authorization. Storage cleanup is
an operational follow-up, not an implicit deletion during editing.

Home uses `next/image` with the existing responsive fill/crop/overlay and disables
additional Next optimization for the already optimized uploaded image.
Service detail pages apply the same direct-delivery rule to HTTP(S) CMS cover
images, so changing the backend host does not require a Next image-host allowlist.
Local illustrative service assets continue using the normal Next image loader.
CMS fetches
remain uncached so normal content edits appear after refresh without rebuilding.
Public image sample notices have been removed from the hero, services, project
cards, cover, gallery, and legacy boilerplate captions. Provenance flags remain
administrative metadata. Owner-written captions remain visible. Reviews and profile links
have no hardcoded fallback, including when Home is missing/unpublished or in
fixture mode. About reads the published Home record for its entire Reviews &
recognition section, sharing reviews, order/approval, profile links, and awards.
Home is the single source and Homepage is the editing entry point; legacy About
review/profile/award keys are retained in storage but ignored by this section.
About is the source for company values and professional background on Home, and
for warranty on Home, About, and Process. Empty or unpublished About content does
not restore unverified default promises. Home reads the same Process stages as
the Process page, including arbitrary supported counts and an explicitly empty
list. Contact details are shared by Contact and every footer. Home SEO/body are
now wired to its editor; Services/Projects/Process/Contact/Privacy display their
published PageContent fields. See [the content map](CONTENT_MANAGEMENT.md).

About's own text is managed through the authenticated **About Page Management**
view at `/admin/about-page`. It reuses `PageContent(page_key="about")`, the existing
headline/intro/SEO columns, and JSON groups for copy, name/story, positioning,
mission, three working-approach/value cards, and warranty. The form merges only
its known fields and preserves unrelated data and legacy approved cards. Body is
an explicitly editable plain-text field.
Normal input fields have backend length validation, CSRF protection, explicit
publication actions, and the same content-version/row-lock safeguards as Home.
The generic Page Content form excludes/protects both dedicated records.

The existing `scripts/seed_catalog.py` calls the idempotent About initializer:
only an absent record gets neutral published copy. Existing records, including
unpublished or partially filled records, are never overwritten or republished.
Optional business history/mission/values/background/warranty content starts
empty and is omitted publicly until entered, avoiding invented credentials or
specific warranty promises. This is a content initialization change, not a schema
migration or startup-time table creation. About has no independent static image;
project images continue through Projects. Its shared recognition still reads
Home; its project selection still reads the published Projects API. Existing
metadata generation continues using About's SEO overrides and intro. See
[the About owner guide](../structure/ABOUT_PAGE_GUIDE.md).

`/projects?service=<service-slug>` filters on the server with normal navigable
links. Invalid or repeated query values fall back to all projects. Quote URLs
support both `service` and `project`; a valid project takes precedence and supplies
its service. Invalid values are ignored. Unknown detail slugs return HTTP 404.
Public route errors offer retry/home navigation without exposing exception text.

## Backend

`backend/app/main.py` creates the FastAPI application. Routers are composed under
`app/api`, with the current contract rooted at `/api/v1`. Configuration belongs
in `app/core`; database infrastructure belongs in `app/db`; future ORM models,
request/response schemas, and business operations have dedicated packages.

The health endpoint has no database dependency so it can report application
availability independently of PostgreSQL.

CORS permits GET requests from `localhost:3000` and `127.0.0.1:3000` by default
only in development. Other environments must set the JSON array `CORS_ORIGINS`
explicitly. GET and POST are permitted so the browser can submit the quote form;
credentials remain disabled and administrative authentication is same-origin on
the backend application. The
`/api/v1` prefix is fixed in settings.

## Data layer

PostgreSQL is the content system of record. SQLAlchemy models services,
projects, related content, project images, structured page content, and private
quote requests; Alembic owns all schema changes. The five public service slugs are canonical. Legacy Interior
records are retained but unpublished and existing relationships are migrated to
General Contracting rather than deleted.

`20261107_05_canonical_services` publishes the five approved service records,
fills only blank content fields, normalizes their public titles/order, and adds an
editable JSON list of grouped service-scope sections. It does not overwrite
non-empty service descriptions or delete legacy records.

`20261108_06_service_only` makes `Project.service_id` the sole project taxonomy.
It removes `projects.category_id` and the redundant `categories` table without
changing project service assignments, content, images, or quotes. Downgrading
reconstructs categories from services; former independent category assignments
are not restored. The admin exposes no Category view or project field. Seeds and
tests create projects using only Service. The API returns `serviceTitle` and
`serviceSlug`; legacy `category`/`categorySlug` response fields are derived aliases
of those same values. Public cards, detail pages, SEO, and filters use Service.
Legacy `?category=` URLs remain supported, with an explicit `?service=` taking
precedence. Never infer a second taxonomy from these compatibility names.

`20261229_07_service_overview` adds optional overview headings and cover photo
captions to existing services. The public service API exposes both fields. The
detail page uses a service-specific fallback heading and renders saved
description line breaks as paragraphs. Captions are shown with a cover photo.

Future schema work must continue through Alembic revisions rather than runtime
table creation.

SQLAlchemy uses a synchronous, lazily created engine with `pool_pre_ping` and
request-scoped/admin-operation sessions. Synchronous public database work remains
in synchronous FastAPI routes. No shared global Session is used.

`app/models/__init__.py` is the model registration point imported by Alembic.
Shared metadata defines deterministic constraint names. Alembic can locate the
backend from its config path, independent of the shell working directory.

The authenticated Starlette Admin remains single-owner. Owner-only companion routes
provide batch upload and draft preview using the same signed session plus CSRF form
tokens. Media is content-validated, bounded, orientation-corrected, resized, EXIF-
stripped, converted to WebP, and stored with generated names. Public media delivery
authorizes each key against a Published project or canonical Published service.

The quote workflow is intentionally narrow: `POST /api/v1/quote-requests` validates
and stores an inquiry with an idempotency key, honeypot, and a per-process rate
limit. There is no public read endpoint. The owner can review inquiries and update
only their status in the authenticated CMS. A production reverse proxy must add a
shared rate limit; the application limiter is not coordinated across workers.

## Boundaries

- Do not put business logic in API route functions when services are introduced.
- Do not import backend-only secrets into frontend code.
- Do not expose non-public values through `NEXT_PUBLIC_` variables.
- Do not couple health checks to optional external services.
- Add infrastructure only when a defined feature requires it.

