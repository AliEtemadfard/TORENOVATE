# TORENOVATE

Current source baseline: **2026-11-08**. Future work and maintenance are summarized
in [the Persian maintenance README](docs/README_MAINTENANCE_FA.md).
Publishing source to `main` does not deploy the site or transfer its database,
uploaded media, or local environment settings.

For gradual client handover, see the [homepage structure and editing guide](structure/README.md)
for every Home section, CMS controls, source-only changes, and current limitations.
Owners can use the [short Homepage editor guide](structure/OWNER_GUIDE.md) for
hero text/images, company introduction, manual reviews, and review-profile links.
The [About Page Management guide](structure/ABOUT_PAGE_GUIDE.md) covers About
copy, company story, mission/values, section headings, and publishing.

TORENOVATE is a custom website and owner-managed content system for a Canadian
general contracting and renovation company. The repository contains the public
Next.js website, FastAPI/PostgreSQL content API, authenticated administration,
and optimized project-media workflow. Fixture project records and images remain
illustrative. The Version 1 quote form validates and privately stores inquiries
for owner review; it does not send email or provide CRM functionality.

## Repository structure

```text
frontend/  Next.js, React, TypeScript, and the App Router
backend/   FastAPI, settings, API versioning, and database infrastructure
docs/      Architecture and project decisions
```

The applications run independently during development. The browser loads the
Next.js frontend, which will call the versioned FastAPI API under `/api/v1`.
FastAPI uses PostgreSQL through SQLAlchemy and Alembic for managed content.

```text
Browser -> Next.js frontend -> FastAPI /api/v1 -> PostgreSQL
```

## Local development

Dependencies are installed locally and are not committed to the repository.

### Backend environment

The root `environment.yml` is the canonical backend development environment. It
installs the backend in editable mode and disables Python's per-user package
directory so packages under `%APPDATA%\Python` cannot override the Conda
environment.

Create the environment once from the repository root:

```powershell
Set-Location 'F:\ali\work\torenovate\codebase'
conda env create --file environment.yml
conda env config vars set --name torenovate PYTHONNOUSERSITE=1
conda activate torenovate
Set-Location .\backend
Copy-Item .env.example .env
```

Update backend Python dependencies in an existing environment from the root:

```powershell
Set-Location 'F:\ali\work\torenovate\codebase'
conda env config vars set --name torenovate PYTHONNOUSERSITE=1
conda deactivate
conda activate torenovate
python -m pip install --upgrade -e "backend[dev]"
python -m pip check
```

The explicit `conda env config vars` command repairs pre-existing environments.
The deactivate/activate cycle applies it to the terminal before pip runs, so pip
cannot consider packages from User Site. Use `environment.yml` for creating the
environment; reinstall the editable package when `pyproject.toml` changes.

For normal development after the one-time setup:

```powershell
conda activate torenovate
Set-Location 'F:\ali\work\torenovate\codebase\backend'
python -m uvicorn app.main:app --reload
```

Always use `python -m pip` and `python -m uvicorn` instead of bare `pip` or
`uvicorn` commands. This guarantees that the command uses the active Conda
environment's Python interpreter. The health endpoint is available at
`http://localhost:8000/api/v1/health`.

### Content manager

After copying `.env.example`, generate the password hash and session secret using
the documented commands in that file. Never place a plain password in `.env`.
Apply migrations before starting the CMS:

```powershell
conda activate torenovate
Set-Location 'F:\ali\work\torenovate\codebase\backend'
python -m alembic upgrade head
python scripts/seed_catalog.py
python -m uvicorn app.main:app --reload
```

Open `http://localhost:8000/admin/` and sign in as the configured owner. Homepage
content is edited through **Homepage** in the existing admin menu;
normal fields save into the existing `home` PageContent record. Generic Page
Content administration excludes Home to avoid competing editing paths. The
homepage form preserves unrelated Home settings and needs no schema migration.
Saved changes appear after refresh when `CMS_API_URL` points to this backend.
Hero files use the configured persistent media directory and the existing image
optimizer. Only explicitly approved reviews are public; empty reviews/profile
links never restore source quotations or destinations. See the owner guide above
for save/publication behavior and the remaining developer-managed sections.
The About page's **Reviews & recognition** section reads the same Home reviews,
review-profile links, and awards. Manage this shared content through **Homepage**;
there is no separate About review source.

Use **About Page Management** for the page's own introduction, story,
mission/positioning, three value cards, background/warranty text, section copy,
and SEO overrides. The catalog seed initializes a missing About record with
neutral published copy, without overwriting existing content or publication
status. Empty optional business statements stay hidden. This uses the existing
PageContent schema and needs no new migration.

New projects begin as Draft. Use the project row actions **Manage photos** and
**Secure preview**, then select Published only after content approval. Uploads are
validated, resized, stripped of EXIF metadata, and stored as WebP under `MEDIA_DIR`.
Use a persistent, backed-up media directory outside ephemeral deployment storage.

See `docs/STAGE_4_IMPLEMENTATION.md` for the schema, public API, media limits,
canonical-service migration behavior, and remaining production work.

Projects have a single taxonomy: select **Service** when creating or editing a
project. There is no separate Category field or administration view. Migration
`20261108_06_service_only` removes the redundant category relationship and table
while preserving project service assignments, content, and media. Run
`python -m alembic upgrade head` before restarting the backend after this update.
The public API's `category` and `categorySlug` fields remain compatibility aliases
of the selected service's title and slug. Portfolio links use `?service=...`;
existing `?category=...` links still filter by service.

Migration `20261107_05_canonical_services` safely publishes the five approved
service records, fills only blank service copy, preserves existing non-empty CMS
copy, and adds editable grouped scope sections for General Contracting. In CMS
mode, the published records are now authoritative: unpublishing a service removes
it from every list, quote selector, relationship, and sitemap, and its route returns
404. Clearing optional copy or imagery never restores fixture content. Service and
project URL slugs are fixed after creation to preserve links; their titles remain
editable. Fixture data is used only when `CMS_API_URL` is absent.

In **Services → Edit**, use **Service overview heading** for the section heading
and **Cover photo caption** for a visible credit or virtual-staging disclosure.
Start each paragraph in **Service description** on a new line. Apply Alembic
migration `20261229_07_service_overview` before restarting the updated backend.

See [the current content management map](docs/CONTENT_MANAGEMENT.md) for all shared
sources and update behavior. Home SEO/body/awards are editable in Homepage;
company values/background and warranty are shared from About; Home uses the
Process page's stages. Page Contents edits body and metadata on Services, Projects,
Process, Contact, and Privacy. Image sample notices are no longer public.
The Privacy page includes a default policy for site inquiries. A published
Privacy record with a body replaces that policy through the CMS.

Quote inquiries appear in the authenticated **Quote Request** administration
view. Only their review status is editable. The public API exposes a validated
`POST /api/v1/quote-requests` route and no public inquiry read route.

### Frontend

Approved brand derivatives live under `frontend/public/brand/`: the full logo is
used on the homepage and footer, the compact logo in navigation, and the isolated
roof mark as the favicon. Preserve the source artwork outside the repository and
replace only these optimized derivatives when the client supplies an updated logo.

Service cover photos uploaded through the CMS are already optimized to WebP.
The service page displays their public API URLs directly, using the same approach
as managed homepage hero images; no hardcoded Next image-host entry is required.

In a second PowerShell terminal:

```powershell
Set-Location 'F:\ali\work\torenovate\codebase\frontend'
Copy-Item .env.example .env.local
npm ci
npm run dev
```

The public prototype is available at `http://localhost:3000`. Node.js must satisfy
`frontend/package.json` (at least 20.9). `npm ci` uses the committed package lock.

### Focused checks

```powershell
conda activate torenovate
Set-Location 'F:\ali\work\torenovate\codebase\backend'
python -m pytest
python -m ruff check app tests alembic

Set-Location '..\frontend'
npm run lint
npm run build
npm run typecheck
npm run start
```

With the frontend running, use another terminal to check linked routes and query
edge cases:

```powershell
Set-Location 'F:\ali\work\torenovate\codebase\frontend'
npm run check:routes
```

See [docs/architecture.md](docs/architecture.md) for boundaries and decisions.
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for the provider-independent deployment,
backup, migration, and verification runbook.
The public footer displays the frontend build's Git revision. Compare it with
`git rev-parse --short=12 HEAD` before and after deployment. A `-dirty` suffix
identifies a build from a checkout with uncommitted changes. For source exports
without Git metadata, provide the full commit as `TORENOVATE_BUILD_SHA` at build time.
See [docs/INDEXING_DEPLOYMENT.md](docs/INDEXING_DEPLOYMENT.md) for the prepared
`torenovate.ca` indexing configuration, Search Console setup, and read-only launch
checks. Development stays noindex. On the production server, use
`frontend/.env.production.example` as the reviewed launch template. Enable
`SITE_INDEXABLE=true` with the HTTPS public origin and CMS API, then rebuild and
restart the frontend. The portfolio joins the sitemap when a project is
published. Run `npm run test:indexing` for the configuration checks and
`npm run check:indexing -- https://torenovate.ca --expect=enabled` after deployment.
See [docs/foundation-review.md](docs/foundation-review.md) for this review's
findings, completed fixes, and decisions needed before production functionality.
