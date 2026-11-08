# TORENOVATE

Current source baseline: **2026-11-08**. Future work and maintenance are summarized
in [the Persian maintenance README](docs/README_MAINTENANCE_FA.md).
Publishing source to `main` does not deploy the site or transfer its database,
uploaded media, or local environment settings.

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
python -m uvicorn app.main:app --reload
```

Open `http://localhost:8000/admin/` and sign in as the configured owner. New
projects begin as Draft. Use the project row actions **Manage photos** and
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
copy, and adds editable grouped scope sections for General Contracting. The
frontend also supplies the same canonical service defaults when a CMS response is
temporarily empty, so navigation, detail routes, the footer, and quote selector do
not collapse.

Quote inquiries appear in the authenticated **Quote Request** administration
view. Only their review status is editable. The public API exposes a validated
`POST /api/v1/quote-requests` route and no public inquiry read route.

### Frontend

Approved brand derivatives live under `frontend/public/brand/`: the full logo is
used on the homepage and footer, the compact logo in navigation, and the isolated
roof mark as the favicon. Preserve the source artwork outside the repository and
replace only these optimized derivatives when the client supplies an updated logo.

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
See [docs/foundation-review.md](docs/foundation-review.md) for this review's
findings, completed fixes, and decisions needed before production functionality.

