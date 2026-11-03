# Application architecture

## Scope

The current implementation consists of the public website and an owner-managed
content system. It includes persisted service/project/page data, authenticated
administration, optimized media uploads, publication controls, and public read
APIs. It does not include quote delivery, CRM, customer accounts, or deployment
infrastructure. The public route specification remains in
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

Stage 2 keeps the five-service prototype fixtures in `src/data/services.ts`, the
shared six-stage workflow in `src/lib/process.ts`, and provisional credibility
copy in `src/lib/trust.ts`. The optional CMS path remains unchanged. Published
CMS data must be migrated or curated to the same five public categories before
CMS-backed review; the frontend does not silently rewrite persisted CMS records.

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

`/projects?category=<service-slug>` filters on the server with normal navigable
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
explicitly. Credentials are disabled; future write/auth endpoints must define
their methods, origins, and credential/CSRF policy when implemented. The
`/api/v1` prefix is fixed in settings.

## Data layer

PostgreSQL is the content system of record. SQLAlchemy models services, categories,
projects, related content, project images, and structured page content; Alembic owns
all schema changes. The five public service slugs are canonical. Legacy Interior
records are retained but unpublished and existing relationships are migrated to
General Contracting rather than deleted.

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

## Boundaries

- Do not put business logic in API route functions when services are introduced.
- Do not import backend-only secrets into frontend code.
- Do not expose non-public values through `NEXT_PUBLIC_` variables.
- Do not couple health checks to optional external services.
- Add infrastructure only when a defined feature requires it.

