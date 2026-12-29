# Content sources and page consistency

Current as of December 29, 2026. This map supersedes older stage/demo notes
about fixture fallbacks, image labels, Home SEO, and separate warranty copy.
Deploy both applications and apply the current database migrations. Content edits
then appear after refresh without another frontend build.

## Editing map

| Owner location | Managed content | Public consumers |
| --- | --- | --- |
| Homepage | Hero heading, description, photo, alt text, introduction and link | Home |
| Homepage | Additional body, search title and description | Home body and metadata |
| Homepage | Approved reviews, profile links, approved awards | Home and About |
| About Page Management | Headline, intro, body, story, mission, positioning, section/CTA text and SEO | About |
| About Page Management | Values and professional background | Home and About |
| About Page Management | Warranty title and terms | Home, About and Process |
| Services | Name, description, overview heading, lists, grouped scope, cover photo, alt text, caption, SEO, publication | Home/services cards, detail, footer, project labels/relationships, portfolio filters, quote options and sitemap |
| Projects / Manage photos | Title, service, summary, description, location, objectives, scope, additional details, visibility, featured flag, related projects/services, images/cover/captions/layout and SEO | Portfolio, details, Home/About featured cards, service/Process projects, quote context and sitemap |
| Page Contents: services/projects/process/contact/privacy | Headline, introduction, body and SEO | The corresponding page and its metadata |
| Page Contents: process | Ordered `process` list | Home preview and Process overview/details |
| Page Contents: contact | Structured `contact` object | Contact and every public footer |

## Publication, clearing, and stable links

- Services in CMS mode are authoritative. Missing/unpublished services do not
  restore demo records. Their detail routes return 404; projects under them and
  their media also stop being public. Each list/filter/quote option uses the same
  published service set.
- Service and project URL slugs are fixed after creation. Editing a title does
  not break existing URLs. Page keys are likewise fixed and restricted to actual
  supported templates. Home/About keep their dedicated forms.
- Empty optional copy, lists, photos, shared warranty, reviews, awards, or process
  stages remain empty/hidden. They do not revive previous fixture content or
  unverified warranty/credibility statements. A missing Process setting uses the
  neutral default workflow; an explicit `process: []` hides the stages.
- Required page headings use a neutral fallback if blank. About's optional CTA
  button can be hidden with a blank label; clearing all CTA fields hides it.
- Related projects can cross service boundaries. Only published, eligible
  selections appear. An explicit empty related-project list hides the section;
  legacy fixtures without this property may use same-service suggestions.
- A Home introduction link to an unavailable internal service/project is omitted
  instead of exposing a broken link. This applies to paths and same-site full URLs.
- Quote submissions validate the current published service/project context. A
  stale form gets a readable error; duplicate accepted requests stay idempotent.

## Structured page sections

The existing Page Contents advanced JSON field accepts process stages on the
`process` page, with up to 30 stages, including an empty list:

```json
{"process":[{"title":"Consultation","summary":"Discuss the scope.","detail":"Review priorities and existing conditions."}]}
```

Contact details are edited on the `contact` page:

```json
{"contact":{"email":"owner@example.com","phone":"+1 416 555 0100","address":"Approved business address","hours":"Approved business hours"}}
```

Blank contact fields hide their output. Email/phone become clickable links. This
example is documentation, not seeded company information.

The Privacy page has a default policy covering the inquiry form, storage and
privacy requests through Contact. A published `privacy` record with a nonblank
body replaces that policy. Keep any managed policy aligned with the actual
contact channel, hosting and retention practices.

Shared warranty/company fields belong to About; reviews/profiles/awards belong to
Homepage. Generic Page Contents rejects duplicate shared sections with directions
to the correct editor, rather than silently saving settings that do not render.
Legacy duplicate JSON is retained in storage, but no longer controls public shared
sections. If an older deployment stored actual warranty terms in Home/Process,
copy the approved terms into About's warranty fields before release, then remove
the duplicate legacy key when editing that Page Contents record. Existing About
terms remain the authoritative source; no company claims are invented or copied
over an owner's existing About content automatically.

Homepage's advanced Awards field is a list of entries with `title`, optional
`text`/`href`, and boolean `approved`. All approved entries appear on Home/About;
`[]` removes them all. Invalid URLs or JSON are rejected before saving.

## Photography

System-generated image sample notices are removed from Home, service details,
project cards/covers, galleries/lightboxes, and known legacy boilerplate captions.
Owner-written captions and descriptive alternative text remain. Provenance flags
are preserved internally and do not produce public notices.
The Hero editor's explicit Restore default image action still selects the default
background; clearing a service cover hides it rather than selecting a fixture.
The public service detail page displays its cover photo. The service cards on
Home and Services show the service name and summary.
To add text below the image, go to **Services → Edit → Cover photo caption**.
Describe the actual work or disclose virtual staging, as appropriate for the
photo. Update the caption when replacing the cover. The **Cover image alt** field
describes the image for assistive technology. Project gallery photos already
have their own **Caption** field under **Projects → Manage photos**.

On the same service form, **Service overview heading** sets the heading above
the long description. Leave it blank for the default based on the service name.
Start each paragraph in **Service description** on a new line.

Gallery layout now controls visible stages: Final only shows completed photos;
Before/After omits During; Before/During/After displays available stages in order.
After and Final photos share the completed stage. Empty stages are omitted.
Changing a cover affects cards, the project header, and social metadata. Removing
all unified photos cannot restore stale legacy image arrays.
Home hero and service cover changes also update their social preview image;
clearing the managed image removes that preview rather than retaining stale metadata.

## Verification

```sh
cd frontend
npm run lint
npm run test:content
npm run test:indexing
npm run build
npm run check:routes -- http://127.0.0.1:3000
```

The route checker follows current links rather than assuming fixed service names,
five published services, or six workflow stages. It checks shared Process/warranty
output and gallery/quote routes. Run backend pytest for actual owner form saves,
publication, validation, media permissions, and quote context tests. Indexing launch
checks remain documented in [INDEXING_DEPLOYMENT.md](INDEXING_DEPLOYMENT.md).
