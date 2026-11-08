# TORENOVATE Project Documentation

> Archived Phase 1 documentation. The scope and setup below describe the earlier
> preview, including its former non-persistent quote form. For the current
> CMS-backed baseline use the [root README](../README.md),
> [maintenance guide](README_MAINTENANCE_FA.md), and [architecture](architecture.md).
> `TORENOVATE_LOCAL_PREVIEW_GUIDE.docx` is also an earlier preview guide.

## Project overview

TORENOVATE is a public website prototype and backend foundation for a Canadian
general contracting and renovation company. The current release defines the
customer journey, public information architecture, reusable page templates, and
the technical boundaries for later business features.

The current `main` branch is suitable for local review and Phase 1 approval. It
is not a production release. Portfolio records and images are illustrative, the
quote form does not send or store information, and business data is not yet
persisted.

For a non-technical Windows setup guide, start with the repository
[README](../README.md).

## Phase 1 scope

Phase 1 provides:

- a responsive public website prototype;
- shared navigation, footer, page sections, cards, calls to action, and forms;
- reusable service and project detail templates;
- relationships between services, projects, and quote links;
- project filtering with shareable URLs;
- preview-only quote form behavior;
- accessible navigation and keyboard interaction;
- explicit not-found and error states;
- a versioned FastAPI foundation under `/api/v1`;
- environment-based configuration and CORS allowlisting;
- SQLAlchemy and Alembic infrastructure for later persistence.

Phase 1 does not include:

- production content or verified customer claims;
- real project photography;
- quote submission, email delivery, or CRM integration;
- business database models and persisted records;
- a production-ready CMS or administration workflow;
- authentication, authorization, or file uploads;
- deployment, monitoring, backups, or production security certification.

## Public routes

| Route | Purpose |
| --- | --- |
| `/` | Company positioning, services, featured projects, process, and quote actions |
| `/services` | Service directory |
| `/services/[slug]` | Reusable service details with related projects |
| `/projects` | Portfolio with service-based filters |
| `/projects/[slug]` | Project scope, staged image sections, and related content |
| `/process` | Consultation-to-handover workflow |
| `/about` | Company story and working approach placeholder |
| `/contact` | Preview-only quote journey with service or project context |
| `/privacy` | Placeholder for approved legal content |

Unknown routes and unknown service or project slugs return a genuine not-found
response with recovery navigation.

## Architecture

The frontend and backend are independent applications with a defined integration
boundary.

```text
Browser
  -> Next.js frontend
  -> FastAPI API under /api/v1
  -> PostgreSQL through SQLAlchemy and Alembic
```

The current public content is stored in typed frontend fixtures. All content
access passes through `frontend/src/lib/content.ts`. A later API integration can
replace this source without rewriting each page component.

Public pages use the Next.js App Router under `frontend/src/app/(public)`. Shared
components live under `frontend/src/components`. Backend configuration, API
composition, database infrastructure, schemas, and services remain separated
under their existing packages.

## Repository structure

```text
frontend/
  src/app/           Public routes and layouts
  src/components/    Shared UI and interactive components
  src/data/          Illustrative service and project records
  src/lib/           Content and navigation utilities
  src/types/         Public view types

backend/
  app/api/           Versioned API routes
  app/core/          Application configuration
  app/db/            SQLAlchemy infrastructure
  app/models/        Future model registration point
  app/schemas/       API schemas
  app/services/      Future business services
  alembic/           Database migration infrastructure
  tests/             Backend behavior tests

docs/                Architecture, review notes, and project documentation
```

## Technology stack

### Frontend

- Next.js App Router
- React
- TypeScript
- CSS with responsive layout rules
- Node.js and npm

### Backend

- Python 3.12
- FastAPI
- Pydantic Settings
- SQLAlchemy
- Alembic
- PostgreSQL driver
- Pytest and Ruff

## Local frontend development

Install a current Node.js LTS release. From the repository root:

```powershell
Set-Location .\frontend
npm ci
npm run dev
```

Open `http://localhost:3000`.

The Phase 1 frontend reads illustrative local data and can be reviewed without
running the backend.

## Local backend development

The root `environment.yml` is the canonical backend environment. It installs the
backend as an editable package and disables Python user-site packages so they
cannot override Conda dependencies.

Create the environment once:

```powershell
Set-Location 'F:\ali\work\torenovate\codebase'
conda env create --file environment.yml
conda env config vars set --name torenovate PYTHONNOUSERSITE=1
conda activate torenovate
Set-Location .\backend
Copy-Item .env.example .env
```

Update an existing environment after dependency changes:

```powershell
Set-Location 'F:\ali\work\torenovate\codebase'
conda env config vars set --name torenovate PYTHONNOUSERSITE=1
conda deactivate
conda activate torenovate
python -m pip install --upgrade -e "backend[dev]"
python -m pip check
```

Run the API:

```powershell
conda activate torenovate
Set-Location 'F:\ali\work\torenovate\codebase\backend'
python -m uvicorn app.main:app --reload
```

The health endpoint is `http://localhost:8000/api/v1/health`.

Always use `python -m pip` and `python -m uvicorn` so commands use the active
Conda interpreter.

## Environment files

Environment files are local and must not be committed.

- `frontend/.env.local` is created from `frontend/.env.example` when API access
  is needed.
- `backend/.env` is created from `backend/.env.example`.
- Secrets and production credentials must never be placed in tracked files.

Browser-visible variables use the `NEXT_PUBLIC_` prefix. Backend-only secrets
must remain in the backend environment.

## Validation

Run backend checks from `backend`:

```powershell
conda activate torenovate
python -m pytest
python -m ruff check app tests alembic
python -m pip check
```

Run frontend checks from `frontend`:

```powershell
npm ci
npm run lint
npm run typecheck
npm run build
```

With the production build running, the route checker validates linked routes,
filters, query edge cases, and not-found behavior:

```powershell
npm run start
```

In another PowerShell window:

```powershell
npm run check:routes
```

## Content rules

- Treat all current project records and image placeholders as illustrative.
- Publish only claims, locations, credentials, warranties, and testimonials that
  the customer has verified.
- Keep service and project data centralized rather than duplicating page code.
- Preserve the relationship between a project and its primary service.
- Keep legal and privacy text in placeholder status until the customer or legal
  adviser approves it.

## Next phase decisions

Before adding production business functionality, confirm:

1. final services, service areas, business claims, and contact details;
2. real project records and permission to publish each image;
3. service and project database schemas;
4. image metadata, ordering, storage, and retention;
5. quote storage, notifications, spam controls, and retention policy;
6. administrative roles, authentication, authorization, and publishing flow;
7. API caching and frontend data refresh behavior;
8. hosting, HTTPS, backups, monitoring, and production ownership;
9. privacy, consent, analytics, and legal requirements.

Business models and migrations should be added only after these schemas and
workflows are agreed.

## Documentation index

- [Architecture](architecture.md)
- [Foundation review](foundation-review.md)
- [Information architecture specification](TORENOVATE_INFORMATION_ARCHITECTURE.md)
- [Client preview instructions](../README.md)

## Contribution guidance

- Inspect existing code and documentation before changing the repository.
- Keep frontend and backend concerns in their existing directories.
- Reuse shared components, utilities, schemas, and services.
- Keep public website logic separate from future administration features.
- Preserve the `/api/v1` prefix for public backend endpoints.
- Do not add business database models before their schema is approved.
- Add focused tests for behavior introduced by the current change.
- Do not commit secrets, generated dependency folders, or local environment files.
