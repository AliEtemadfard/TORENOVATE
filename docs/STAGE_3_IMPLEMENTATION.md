# Stage 3 implementation

## Implemented portfolio experience

- Redesigned `/projects` as a large-image portfolio with the existing five-service filters.
- Redesigned `/projects/[slug]` as a reusable case study with a cover hero, overview,
  optional objectives, scope, adaptive gallery, project details, related work, and quote CTA.
- Added one configuration-driven gallery for Before/During/After, Before/After, and
  Final Only records. Empty stages are not rendered.
- Added an accessible, dependency-free lightbox with close, previous/next, Escape,
  arrow-key navigation, focus containment/restoration, and touch-sized controls.
- Added safe states for missing optional metadata, unavailable configured covers,
  missing images, and legacy CMS project responses.

## Project image presentation model

`frontend/src/types/content.ts` defines optional project fields and one image model:

```text
ProjectImage
  id              stable selection key
  url             optional public image URL
  stage           before | during | after | final
  order           deterministic display order
  alt             useful alternative text
  caption         optional context
  illustrative    prevents temporary imagery being presented as real work

Project
  coverImageId    explicit cover selection
  galleryLayout   before-during-after | before-after | final-only
  images          ordered ProjectImage collection
```

`frontend/src/lib/projects.ts` normalizes this model. If `coverImageId` is missing
or points to an unavailable image, the first available After/Final image is used,
then the first available image, then a labelled placeholder. Legacy `beforeImages`,
`duringImages`, and `afterImages` responses remain accepted.

## Demonstration fixtures and temporary assets

- `willowdale-full-home-refresh`: Before/During/After layout.
- `modern-basement-richmond-hill`: Before/After layout.
- `calm-ensuite-markham`: Final Only layout.
- Additional fixtures exercise missing metadata, unavailable cover selection, and
  an image-free fallback.

All fixtures are explicitly illustrative. Neutral placeholders are used for missing
construction stages; no fabricated before-and-after transformation is presented as
TORENOVATE work. Stage 3 adds no new image files and reuses the temporary assets
listed in `docs/TEMPORARY_VISUAL_ASSETS.md`.

## Existing CMS compatibility

The public API and database schema are unchanged. `src/lib/content.ts` continues to
use local fixtures without `CMS_API_URL` and normalizes the existing CMS response
when it is configured. The current API's grouped legacy image arrays therefore keep
working, while the frontend is ready for a future unified image response.

## Stage 4 CMS checklist (deferred)

- Add stable image IDs, explicit stage, integer order, caption, and authenticity flag.
- Add an explicit project cover-image relationship.
- Add approved approximate location, project status, objectives, related services,
  and optional related-project relationships.
- Support upload, replacement, removal, ordering, stage assignment, cover selection,
  preview, and publication workflow in administration.
- Preserve public-only media authorization and validate useful alt text.

No upload UI, CMS administration, backend contract, model, or migration is included
in Stage 3.

## Client information still required

- Approved real project titles, descriptions, scope, status, and approximate locations.
- Approved TORENOVATE photography, cover selections, stage assignments, ordering,
  alt text, and optional captions.
- Confirmation of which projects may be published and which projects may be related.

## Validation

- `npm run lint`: passed.
- `npm run typecheck`: passed; Next.js route types generated successfully.
- `npm run build`: passed with all public routes compiled.
- `npm run check:routes`: passed; 34 linked URLs, all three gallery layouts,
  ordering, cover selection/fallback, missing metadata/images, category and quote
  edge cases, and three true HTTP 404s.
- `git diff --check`: passed.
- Desktop browser inspection: not completed because the computer-control host could
  not determine the active Chrome URL safely. No visual browser verification is claimed.

## Remaining limitations

The portfolio is ready for client design review, not production publication. Current
images and case studies are illustrative; real approved project records are required.
Automated checks validate rendered structure and routes, while final desktop/mobile
visual review and touch interaction remain required unless separately recorded.
