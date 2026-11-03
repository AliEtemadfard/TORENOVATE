# Stage 2 implementation

## Implemented client feedback

- Replaced the six-category fixture with five primary services: General
  Contracting, Basement Renovations, Kitchen Renovations, Bathroom Renovations,
  and Decks & Exterior.
- Positioned General Contracting as the primary service and grouped planning,
  building work, mechanical coordination, and finishing trades beneath it.
- Added a permanent redirect from `/services/interior-renovation` to
  `/services/general-contracting`; the existing exterior slug remains stable.
- Added service-specific introductions, scope, typical activities, expectations,
  quote links, related-project navigation, and responsive illustrative imagery.
- Added one shared six-stage process source used by the homepage and Process page.
- Added reusable credibility, reviews/recognition, and project-specific warranty
  presentations to the homepage and About page.
- Preserved the Stage 1 name-origin section, navigation, design system, and
  explicit illustrative-image policy.

## Main files and reusable structures

- `frontend/src/data/services.ts`: five public prototype service fixtures.
- `frontend/src/lib/process.ts`: shared six-stage process.
- `frontend/src/lib/trust.ts`: provisional credibility and warranty copy.
- `frontend/src/components/trust-sections.tsx`: reusable trust, reviews,
  recognition, and warranty components.
- `frontend/src/app/(public)/services/`: overview and data-driven service detail.
- `frontend/src/app/(public)/process/page.tsx`: detailed six-stage explanation.

## Client information still required

- Exact civil/structural engineering education, credential, and approved title.
- General liability insurer, valid status, approved wording, and any coverage
  amount the client wants published.
- WSIB status, clearance evidence, and approved public wording.
- Genuine project records, approved descriptions, and project photography.
- Client-approved testimonials with reviewer permission, source, date, and links.
- Official Google Reviews and HomeStars profile URLs.
- Verified HomeStars award name, year or years, and permitted official badges.
- Final workmanship warranty language, applicable scopes, and conditions; the
  reported approximate 2-3 year range is not published as a universal promise.
- Confirmation of service copy, subcontractor wording, and trade credentials.

## Deferred CMS/backend implications

The local fixture prototype now has five categories, but the existing CMS may
still contain the earlier six-category records. Stage 2 does not change the API,
database schema, migrations, admin, or upload model. Before CMS-backed launch,
content owners must migrate or curate published records to the five service
slugs, move Interior projects under General Contracting, and add CMS fields for
service imagery, grouped scope, expectations, trust evidence, reviews, awards,
and editable warranty copy if those items must be admin-managed.

## Validation

- `npm run lint`: passed.
- `npm run typecheck`: passed; Next.js route types generated successfully.
- `npm run build`: passed with all public routes compiled.
- `npm run check:routes`: passed; 34 linked URLs, all five service details,
  six-stage ordering, the legacy redirect, query edge cases, and three real 404s.
- Direct HTTP checks for Home, Services, Process, About, and the temporary image
  files: passed.
- `git diff --check`: passed.
- Visual browser inspection: not performed because the browser-control host was
  unavailable in this environment. Responsive behaviour is covered by CSS and
  compilation, but still requires human desktop/mobile design review.

## Known limitation

Temporary images are illustrative and documented separately. No customer quote,
award badge, insurance mark, WSIB mark, or credential graphic is fabricated.
