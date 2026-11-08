# Stage 4 implementation

## Existing CMS capabilities reused

- Starlette Admin mounted at `/admin` with the existing single-owner PBKDF2 login.
- SQLAlchemy models, Alembic migrations, PostgreSQL, and local media storage.
- Existing Service, Category, Project, ProjectImage, and PageContent administration.
- Public read-only `/api/v1` content endpoints with fixture fallback in Next.js.
- Published-only project/media authorization and the Stage 3 project adapter.

## New CMS features

- Projects now support optional objectives, details, three gallery layouts,
  explicit cover selection, related services/projects, Draft/Published/Hidden
  visibility, and an independent Featured flag.
- Project images now support Before/During/After/Final, deterministic ordering,
  caption, alt text, authenticity/illustrative status, replacement, and removal.
- Owner-only row actions open a batch media manager and secure draft preview.
- Services support expectations, optimized cover imagery, cover alt text, existing
  scope/activity fields, and SEO overrides. Service creation/deletion and taxonomy
  slug editing are disabled to protect the five-category structure.
- PageContent supports structured process, contact, credibility, review, award,
  name-origin, positioning, and warranty data without unrestricted HTML/page building.
  Public review, award, and credibility collections return only `approved: true` items.

## Database migration

Migration `20261103_03_stage4_cms` adds the project, image, service, relation, and
structured-content fields. It preserves legacy rows and uploaded file metadata.
Projects attached to `interior-renovation` are reassigned to `general-contracting`
when both records exist; the legacy service/category records are retained and the
legacy service is unpublished. No record is deleted.

The migration was applied successfully to the configured local PostgreSQL database:

- Previous revision: `20261024_02_service_seo`.
- Current revision: `20261103_03_stage4_cms` (head).
- Counts before and after: 6 services, 6 categories, 0 projects, 0 images,
  and 0 page-content records.
- The sixth records are the retained legacy Interior taxonomy; only five canonical
  service slugs are eligible for public service output and new project assignment.
- A representative PostgreSQL project/image/cover CRUD transaction succeeded and
  was rolled back; the smoke record did not persist.

For an existing environment, back up the database and run:

```powershell
conda activate torenovate
Set-Location .\backend
python -m alembic upgrade head
```

Review any legacy Interior records after migration and confirm their new General
Contracting classification. Do not delete legacy taxonomy records until the owner
has verified all historic relationships.

## Public API contract

Published project responses now include `id`, `objectives`, `details`, `status`,
`galleryLayout`, `coverImageId`, unified ordered `images`, related service/project
slugs, and the legacy grouped image arrays. A published-only project detail endpoint
is available at `/api/v1/projects/{slug}`. Draft and Hidden records return 404.

Images include `id`, `url`, `stage`, `order`, `alt`, `caption`, and `illustrative`.
Service responses include expectations and optional cover-image data. Public media
requests are authorized against a published project or canonical published service;
internal storage paths are not returned.

## Image processing and administration

- Accepted contents: verified JPEG, PNG, or WebP, regardless of filename/MIME claim.
- Maximum upload: 12 MB; maximum decoded dimensions: 40 megapixels.
- EXIF orientation is applied, EXIF metadata is removed, and the longest side is
  reduced to 2560 pixels when necessary.
- Output is quality-84 WebP with a random UUID filename in the existing local storage.
- Paths remain rooted under `projects/` or `services/`; traversal and collisions are
  prevented by storage validation and generated names.
- Project media manager accepts 1-20 files per batch. A numeric order control is the
  keyboard-accessible reordering mechanism. Replacement preserves metadata/order;
  removal clears the cover reference when necessary and removes only the associated file.

## Publication and secure preview

- New projects default to Draft.
- Only Published projects from published services appear in public list/detail/media APIs.
- Hidden and Draft projects remain owner-only; Featured never bypasses publication.
- Preview and media routes validate the same signed owner session and use CSRF tokens
  for modifications. Unauthenticated requests redirect to the CMS login.
- The secure preview reflects current draft content and media, with links back to media
  management and CMS. It is intentionally a lightweight server-rendered approximation,
  not yet the exact Next.js case-study layout. A pixel-identical cross-application
  preview can be considered in Stage 5 only if deployment origins/auth are defined.

## Local workflow

1. Configure `DATABASE_URL`, `ADMIN_USERNAME`, `ADMIN_PASSWORD_HASH`,
   `ADMIN_SECRET_KEY`, and persistent `MEDIA_DIR` in `backend/.env`.
2. Run `python -m alembic upgrade head` and `python -m uvicorn app.main:app --reload`.
3. Sign in at `http://localhost:8000/admin/`.
4. Edit one of the five services or create a project; projects begin as Draft.
5. Use **Manage photos** for batch upload, stage/order metadata, cover, replacement,
   and removal. Use **Secure preview** before selecting Published.

## Security considerations

- Administrative CRUD, uploads, media management, and preview require owner auth.
- Passwords/secrets stay in `.env`; none are committed or logged.
- Session cookies are signed, eight-hour, SameSite Lax, and HTTPS-only in production.
- Public endpoints never expose Draft/Hidden content or unattached/private media.
- File validation uses decoded contents, bounded size/pixels, safe destinations, and
  generated filenames. Uploaded EXIF and original filenames are not retained.

## Tests performed

- Backend: 13 tests passed.
- Ruff check and format check: passed.
- Local PostgreSQL migration, schema inspection, count preservation, CRUD rollback,
  public API smoke, admin-login redirect, and unauthorized admin-tools redirect: passed.
- `alembic check`: passed with no new upgrade operations detected.
- Frontend lint, typecheck, production build, and route checks: passed.
- Route checks covered 34 linked URLs, three Stage 3 gallery layouts, fallbacks,
  category/quote edges, and three true 404s.
- `git diff --check`: passed before implementation and at final audit.

Targeted tests cover CRUD, publication states, featured visibility, draft/hidden
restrictions, auth session invalidation, taxonomy compatibility, approved content
filtering, unified/legacy project responses, upload content validation, optimization,
stage/order/cover behavior, batch upload, replacement, removal, and safe file cleanup.

## Remaining integration work and limitations

- The actual deployment origin, persistent media-volume/backup policy, TLS, reverse
  proxy limits, and operational monitoring belong to Stage 5.
- Ordering uses accessible numeric controls rather than drag-and-drop.
- Structured PageContent is a constrained JSON editor; it avoids a page builder but
  still requires following the documented keys.
- Automated security tests are focused; an external production security review and
  deployment-specific CSRF/proxy verification remain Stage 5 work.
- No real approved project, review, award, credential, insurance, or warranty content
  was created during this stage.

## Client information still required

- Approved project records, status, approximate location, descriptions, objectives,
  scope, related work, and real photography with cover/stage/order/alt/caption choices.
- Verified testimonials, reviewer permission, sources, dates, and source URLs.
- Official Google Reviews and HomeStars profile URLs; verified award name/year/link
  and permitted badge assets.
- Approved civil/structural education wording, insurance/insurer wording, WSIB status,
  and supporting evidence.
- Approved workmanship warranty wording and project-specific conditions.
- Production contact information and the final structured Home/About/Process content.

Until supplied and approved, provisional claims must remain marked
`(Client confirmation required)` and unpublished.
