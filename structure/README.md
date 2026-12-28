# TORENOVATE Homepage Structure and Editing Guide

**Current editing behavior:** see [the December 2026 content map](../docs/CONTENT_MANAGEMENT.md).
The detailed layout snapshot below dates from November. Its old fallback,
image-notice, Home SEO, shared warranty, and process-editing descriptions have
been superseded by that map and the current owner guides.

Source review date: **15 November 2026**. Page covered: **Home (`/`)**, including
its shared header, footer, responsive behavior, links, and search metadata.

This guide describes what the current implementation actually supports. It is
intended for gradual client handover: what visitors see, what the owner can edit
in the content manager, what requires a developer, and which settings exist but
do not currently affect the homepage.

This is a source-based inventory, not a report of the current database contents
or a production acceptance test. CMS values can replace the defaults listed
below. The homepage editor now provides normal fields for hero text/images,
company introduction, reviews, and platform links. Start with the
[short owner guide](OWNER_GUIDE.md). External review sources and production
deployment are outside the local acceptance checks.

For the sample portfolio records and a client presentation walkthrough, see the
[project demonstration guide](PROJECT_DEMO_GUIDE.md).
For editable About-only copy, use the separate [About owner guide](ABOUT_PAGE_GUIDE.md).

## Contents

- [1. How homepage editing works](#1-how-homepage-editing-works)
- [2. Complete page map](#2-complete-page-map)
- [3. Every visible section and its controls](#3-every-visible-section-and-its-controls)
- [4. Edit Home content in the CMS](#4-edit-home-content-in-the-cms)
- [5. Manage homepage services](#5-manage-homepage-services)
- [6. Manage featured projects and photographs](#6-manage-featured-projects-and-photographs)
- [7. Edit design, layout, images, and shared components](#7-edit-design-layout-images-and-shared-components)
- [8. Search metadata and environment settings](#8-search-metadata-and-environment-settings)
- [9. All homepage actions and destinations](#9-all-homepage-actions-and-destinations)
- [10. Limitations and content awaiting approval](#10-limitations-and-content-awaiting-approval)
- [11. Suggested incremental handover](#11-suggested-incremental-handover)
- [12. Source file reference](#12-source-file-reference)

## 1. How homepage editing works

There are three ways to change the homepage:

| Editing method | Who uses it | Examples | How it becomes visible |
| --- | --- | --- | --- |
| **CMS content editing** | Signed-in owner/content editor | Hero heading/description/image, company introduction, ordered approved reviews, platform links, service cards, featured projects | Save and publish the relevant record, then reload the public page in CMS mode |
| **Frontend source/assets** | Developer | Other fixed section headings/buttons, logos, section order, colors, fonts, process preview | Edit the relevant files; review locally, then build and deploy the frontend for production |
| **Environment configuration** | Developer/operator | CMS connection, public domain, indexing, metadata service-area phrase | Update the environment and restart development or rebuild/redeploy production |

**“Not editable in the CMS” does not mean permanently unchangeable.** All page
content and behavior can be changed through development. The distinction is
whether the existing owner interface can make the change today.

### CMS mode versus illustrative fixture mode

The server-side variable `CMS_API_URL` selects the content source. A typical
local value is `http://127.0.0.1:8000/api/v1`.

| Situation | Current homepage behavior |
| --- | --- |
| `CMS_API_URL` is configured | Next.js reads `/services`, `/projects`, and `/pages/home` from that API |
| `CMS_API_URL` is absent/empty | Services and projects come from `frontend/src/data`; Home copy and trust/warranty sections use frontend defaults; reviews/profile links stay empty; CMS edits have no effect |
| Home record is missing or unpublished and its endpoint returns 404 | The page still renders with default hero, introduction, and trust/warranty content, without fallback reviews or profile links |
| Services API succeeds but records or fields are missing | CMS values remain authoritative; unpublished services and cleared optional content stay absent |
| Projects API succeeds with no eligible projects | The featured section shows its portfolio-in-preparation message; demo projects are not substituted |
| A configured CMS request fails with a network error or an unexpected non-success response | Rendering can fail and use the public error screen; this is not an automatic switch to demo mode |

CMS fetches use `cache: "no-store"`. Normal CMS content changes do not require a
frontend rebuild; reload the page after saving. A page already open in a browser
does not receive live push updates. The owner must edit the database used by the
API that the public frontend actually calls.

## 2. Complete page map

The current order is fixed in the homepage component:

| Order | Section | Main purpose | Existing editing method |
| --- | --- | --- | --- |
| 1 | Skip link and sticky header | Accessible entry, company identity, main navigation | Source and brand assets |
| 2 | Hero | Full logo, introductory statement, main quote and portfolio links | Homepage editor for heading/description/image/alt/authenticity; other items require source/assets |
| 3 | Company introduction | Explain the overall general-contracting approach | Homepage editor for all specified text and link fields |
| 4 | Services | Display five connected service cards | CMS card copy; fixed taxonomy/order/layout in source |
| 5 | Featured projects | Show up to three selected published projects | CMS projects/photos; selection limit and section copy in source |
| 6 | Why TORENOVATE | Company values | About Page Management, shared with About |
| 7 | Trust and credibility | Technical background, insurance, WSIB, completed-work evidence | CMS approved entries or frontend defaults |
| 8 | Customer reviews and recognition | Review quotations, review-profile links, optional award | Homepage editor for approved reviews and optional profile URLs; existing approved award data is preserved |
| 9 | Warranty and support | Workmanship warranty wording | About Page Management, shared with About and Process |
| 10 | Process preview | Ordered working process | Page Contents: process, shared with Process |
| 11 | Closing call to action | Invite a renovation inquiry | Source |
| 12 | Footer | Brand description, company/service/portfolio/legal links | CMS service names; other items require source/assets |

There is no existing owner control for dragging sections, changing this order,
adding a section, selecting page templates, or hiding an entire section.

## 3. Every visible section and its controls

### 3.1 Skip link and header

The keyboard-focusable **“Skip to content”** link moves to the main page content.
The header remains at the top while the visitor scrolls.

| Item | Current content/behavior | How to change it |
| --- | --- | --- |
| Compact logo | `/brand/torenovate-logo-compact.png`; clicking returns to `/` | Replace the optimized asset, or edit its path/size/alternative text in `site-header.tsx` |
| Navigation, in order | Home, Services, Projects, Our Process, About, Contact | Edit the `links` array in `site-header.tsx` |
| Quote button | “Request a Quote” → `/contact` | Edit the header component |
| Current-page indicator | Marks Home as the active route on `/` | Route-aware behavior in the header component |
| Mobile control | “Menu” / “Close menu”; opens/collapses navigation | Header state/labels and global CSS |
| Keyboard behavior | Escape closes the menu and returns focus to its button; leaving the header closes it; navigation closes it | Header component |
| Skip-link wording and target | “Skip to content” → `#main-content` | `public-shell.tsx`; keep the matching main landmark |

These are shared across the public website. Header/footer changes affect other
public pages too. No header item is currently managed by the Home CMS record.

### 3.2 Hero: the first large banner

| Item | Current default | Existing control |
| --- | --- | --- |
| Background image | `/images/hero-illustrative-kitchen.png` by default | Upload/replace/restore through Homepage in the admin; stored in persistent `MEDIA_DIR` |
| Image alternative text | “Illustrative contemporary residential kitchen interior” for the default image | Hero Image Alt Text for a custom image |
| Dark image overlay | Deep-blue translucent layer for text contrast | `.home-hero__scrim` in global CSS |
| Full logo | `/brand/torenovate-logo-full.png` | Static asset; also used in the footer |
| Small introductory label | “Toronto & GTA residential contracting” | Homepage source |
| Main heading (H1) | “Premium Build & Renovate” | Homepage editor: Hero Heading (`headline` internally) |
| Lead paragraph | “Professional Residential General Contracting, Construction & Renovations Across Toronto and the GTA.” | Homepage editor: Hero Description (`intro` internally) |
| Primary button | “Request a Quote” → `/contact` | Homepage source |
| Secondary button | “Explore Our Projects” → `/projects` | Homepage source |
| Photography notice | “Illustrative image — approved TORENOVATE photography required.” | Automatic for the default image; controlled by the illustrative/unapproved checkbox for custom images |

An empty `headline` or `intro` restores its default. It does not hide the element.
Changing the heading does not automatically change the browser/search title.

To replace the hero photograph, open **Homepage > Hero Section**, select a
JPEG/PNG/WebP image, check its local preview, enter alternative text, and save.
The current custom image is shown in the form. Choose **Restore default image**
to remove the custom selection. Do not select both removal and a replacement.
The same secure optimizer used for project images validates actual file content,
limits size/dimensions, strips EXIF, and saves WebP under `MEDIA_DIR/pages/`.

The existing responsive crop, dark overlay, typography, and spacing remain.
Uncheck the illustrative/unapproved checkbox only for approved company
photography. Returning to the default illustration always restores its notice.
Old files are retained privately to avoid deleting shared references; only the
current image of a published Home record has public homepage-media access.

### 3.3 Company introduction

This keeps its existing two-column design. All following fields are editable in
**Homepage > Company Introduction**; these are their defaults:

| Element | Current content |
| --- | --- |
| Label | “A connected approach” |
| Heading | “General contracting for the renovation as a whole.” |
| Paragraph | “TORENOVATE is positioned for homeowners planning complete, coordinated residential renovation work rather than isolated handyman tasks.” |
| Link | “About TORENOVATE” → `/about` |

Use Introduction Label, Heading, Description, Link Text, and Link URL. Plain
text wraps without a rich-text editor. Use an internal path such as `/about` or
a full HTTP(S) destination. External links open safely in a new tab. An empty
link URL or label hides the link. Defaults apply only to missing legacy keys;
explicitly saved empty introduction fields remain empty.

Internally the values use `structured_data.introduction`. The Home record's
`body`, `positioning`, and `nameRoots` do not control this section. Editing the
separate About record does not automatically rewrite this introduction.

### 3.4 Services

Fixed section heading: **“Services for a connected scope”**.

Fixed introduction: “Explore five connected services, with General Contracting
as the primary project-delivery service.”

Each card displays a small **“Primary service”** or **“Service”** label, its title,
a link to its service detail page, and its short description. The current default
cards, in order, are:

| Service title | Canonical slug | Default short description |
| --- | --- | --- |
| General Contracting | `general-contracting` | Project planning, construction coordination, and connected residential renovation delivery. |
| Basement Renovation | `basement-renovation` | Coordinated lower-level renovations designed around practical residential use. |
| Kitchen Renovation | `kitchen-renovation` | Organized kitchen renovations connecting layout, cabinetry, surfaces, and trades. |
| Bathroom Renovation | `bathroom-renovation` | Bathroom renovation planning from layout and waterproofing to final fixtures. |
| Decks & Exterior Renovation | `exterior-decks` | Residential deck and exterior construction planned for durable everyday use. |

The **“Explore all services”** link goes to `/services`.

Edit each Service record's `title` and `short_description` in the CMS to change
the corresponding homepage card. Title changes also affect other consumers of
service data, including footer service links. General Contracting is visually
emphasized as the primary service by its slug.

Service photographs, full descriptions, scope groups, activity lists,
expectations, and service SEO fields are **not displayed in these homepage
cards**. They are used elsewhere. Uploading a Service cover does not add an
image to a Home service card.

The five-service selection, order, primary designation, section heading,
introductory text, card layout, card labels, and directory-link text require
source changes. See [service editing limitations](#5-manage-homepage-services)
before changing publication or slugs.

### 3.5 Featured project examples

| Element | Current content/behavior |
| --- | --- |
| Small label | “Portfolio direction” |
| Heading | “Featured project examples” |
| Directory link | “Explore our projects” → `/projects` |
| Introduction in fixture mode | “Illustrative layout examples for development review — not completed TORENOVATE work.” |
| Introduction in CMS mode with featured projects | “Published TORENOVATE projects selected for the homepage.” |
| Empty-state heading | “Project portfolio in preparation” |
| Empty-state explanation | “Verified TORENOVATE project photographs and descriptions will be published here after client approval.” |

The homepage takes the project list, keeps `featured = true` entries, and shows
the **first three**. In CMS mode, the backend list includes only projects with
`status = published` whose linked Service is published. It sorts by creation
time, newest first, then highest ID for ties. Featuring an old project does not
change its creation time. There is no homepage drag/reorder field.

Each card contains:

- One clickable cover photograph, or a labeled cover-image placeholder.
- A label: **“Project · [service title]”**, or **“Illustrative example · [service
  title]”** if any image in that project is marked illustrative.
- The project title linked to `/projects/[slug]`.
- Location, only when supplied.
- The project summary.

Image captions, full project descriptions, objectives, scope lists, details,
related projects/services, and gallery stages are not shown as text or galleries
on Home. They belong to the linked case-study experience. Changing gallery
layout does not turn the homepage card into a gallery.

In fixture mode the featured examples are **Whole-Home Coordination Preview**,
**Basement Renovation Preview**, and **Ensuite Final Photography Preview**. Their
location is “Toronto & GTA (Client confirmation required)”; summaries explain
before/during/after, before/after, and final-only presentation examples. These
records are illustrative demonstrations, not evidence of completed company work.

All section labels, introductions, empty-state copy, the three-card limit, and
card markup require source changes. Project data and photos are CMS-managed;
see [the project workflow](#6-manage-featured-projects-and-photographs).

### 3.6 Why TORENOVATE

Label: **“Why TORENOVATE”**. Heading: **“A practical, project-led client
experience.”** A visible note says **“Positioning statements below require client
confirmation.”**

| Number | Title | Description |
| --- | --- | --- |
| 01 | One renovation conversation | Plan the overall scope before breaking it into individual tasks. |
| 02 | Clearer project path | Use an understandable sequence from first discussion to handover. |
| 03 | Built around the home | Keep connected spaces, trades, and finishing decisions in view. |

All of this is in the homepage source. There is no current CMS connection for
these three statements, their count/order, or the confirmation note.

### 3.7 Trust and credibility

Fixed label: **“Trust & credibility”**. Fixed heading: **“Evidence-led, with
verification before launch.”** Fixed introduction: “The client has identified the
following credibility topics. Exact credentials, coverage, and supporting
documentation remain pending.”

The default numbered cards are:

| Default title | Default explanation |
| --- | --- |
| Technical background | Civil and structural engineering education or background has been identified by the client; exact credentials and wording are pending verification. |
| General liability insurance | Coverage status, insurer, policy scope, and any coverage amount must be confirmed before publication. |
| WSIB status | Applicable coverage or clearance wording and supporting details must be supplied and approved by the client. |
| Completed projects | Real TORENOVATE project photography and approved project descriptions are required before launch. |

Every default card also shows **“(Client confirmation required)”**.

The existing cards use Home `structured_data.credibility` entries containing
`title`, `text`, and Boolean `approved: true`. The new Homepage form preserves
these values but does not provide new credibility controls; changing them still
requires developer-managed content maintenance. Only approved entries
are returned publicly. Their array order controls their display order; numbers
are generated automatically. A non-empty returned list replaces all default
cards and removes the default per-card confirmation notes.

The section's outer heading and pending-verification introduction remain fixed
even after approved cards are supplied. A developer must update them separately
when the wording is approved. An empty approved list restores the default cards;
it does not hide this section. There are no credential-upload or badge-image
slots in the current homepage trust cards.

### 3.8 Customer reviews and recognition

Fixed outer heading: **Customer reviews & recognition**. The reviews panel
shows **Customer reviews** and **Verified customer feedback.**

Open **Homepage > Customer Reviews** to add, edit, delete, reorder, approve, or
disable reviews with normal controls. Each card supports reviewer name, review
text, source, optional rating (1–5), optional date, optional original-review URL,
and **Approved for public display**. Move up/down controls change the saved
array order. New entries are unapproved. Existing stored reviews retain their
approval status; missing approval is never inferred as true.

Only approved entries from a published Home record appear. Clearing all entries,
deleting a review, disabling it, unpublishing Home, or omitting Home content does
not restore source quotations. With no approved reviews the list displays:
**Approved customer reviews will appear here when available.**

Each public review shows its quotation, reviewer/source, optional date/stars, and
optional **Original review** link. External links open in a new tab with safe
link attributes. The stored quotation date remains readable text so older date
formats are preserved. This is manual review management, without platform
synchronization or an aggregate rating/count.

Open **Homepage > Review Platform Links** to edit **Google Reviews Profile URL**
and **HomeStars Profile URL**. Only valid configured HTTP(S) URLs are displayed.
Empty fields hide their buttons; old hardcoded URLs never reappear. An
original-review URL belongs to its individual review and is independent of these
profile buttons.

The former source quotations/profile URLs remain in `trust.ts` as historical
source data, but the shared review component no longer reads them. This also
prevents fallback quotations on About. About's entire Reviews & recognition
section reads Home's reviews, profiles, and first approved award. Homepage is the
single editing location for this shared content; old About-specific review,
profile, and award keys are retained but ignored. Other About content is unchanged.

The existing optional award panel is preserved. It displays only the first
approved award from Home `structured_data.awards`, with its title/text and optional
**Official award information** link. Without an award it uses the existing
single-panel layout. Its small **HomeStars recognition** label remains fixed.
The new form preserves this data but does not introduce an award editor or
badge-image control. More awards, another organization's label, or a visual
award-management form still require development.

### 3.9 Warranty and support

Fixed small label: **“Warranty & support”**.

| Item | Frontend default | CMS override |
| --- | --- | --- |
| Heading | “2–3 Year Workmanship Warranty” | Home `structured_data.warranty.title` |
| Paragraph | “Warranty coverage depends on the project scope and the terms of the agreement.” | Home `structured_data.warranty.text` |

Each missing/empty field falls back independently. Warranty data does **not**
have the API's per-item `approved` filter. Publishing the Home record exposes
the supplied warranty text. Confirm actual coverage before publishing; the
default heading itself is a claim that requires approval. There is no warranty
download, registration form, or duration selector on the homepage.

The new Homepage form preserves existing warranty data without exposing new
warranty controls. The table describes the existing internal override contract;
changing it currently requires developer-managed content maintenance.

### 3.10 Process preview

Fixed label: **“How we work”**. Heading: **“A clear six-stage process.”**
Lead text: “From Site Visit & Consultation through project-specific Warranty &
Support.” Link: **“View our process”** → `/process`.

The numbered list is:

1. Site Visit & Consultation
2. Estimate
3. Contract
4. Construction
5. Handover
6. Warranty & Support

Home displays only these titles and automatic numbers. Step summaries and
detailed descriptions are not displayed here. The source is `projectProcess`
in `frontend/src/lib/process.ts`, used by `<ProcessSteps />`.

**Current integration limit:** Home does not pass CMS process steps into this
component. Editing `structured_data.process` in a `home` or `process` record
does not change the homepage list. The separate Process page can read its own
managed six-step list. To change Home today, edit `process.ts`; check the Process
page too, because CMS overrides there can cause the two lists to differ. Changing
the number of steps also requires reviewing the hardcoded “six-stage” wording.

### 3.11 Closing call to action

| Element | Current content |
| --- | --- |
| Heading | “Planning a residential renovation?” |
| Description | “Tell us about the scope you are considering and begin with a project conversation.” |
| Button | “Request a Quote” → `/contact` |

The homepage supplies the title/description to the shared `CTASection` component.
Its default button label/destination are defined in `ui.tsx`. A developer can
override `label` and `href` for the Home instance, or change the shared defaults
when the intended change applies to all consumers. Its dark background and
spacing are CSS-controlled. There is no embedded quote form in this section.

### 3.12 Footer

| Column | Current contents | Editing method |
| --- | --- | --- |
| Brand | Full logo linked to Home; “Professional residential general contracting, construction and renovations across Toronto and the GTA.” | Brand asset and `site-footer.tsx` |
| Company | About, Our Process, Contact | Footer source |
| Services | The five service titles, linked to `/services/[slug]` | CMS service titles; membership/order follow canonical frontend behavior |
| Portfolio / Start a project | Projects; Request a Quote | Footer source |
| Legal | Privacy Policy → `/privacy` | Footer source for the label/link; the policy page has separate content |

No phone number, email address, physical address, opening hours, social icon
list, newsletter form, or copyright line is currently rendered in the footer.
Adding any of them requires implementation. Editing a Contact record does not
automatically populate the footer. Header and footer are shared public layout,
not sections stored in Home `structured_data`.

## 4. Edit Home content in the CMS

Use the [short owner guide](OWNER_GUIDE.md) for the practical workflow.

1. Start the configured backend and frontend using the [root README](../README.md).
   `CMS_API_URL` must point to this backend for public managed content.
2. Open the backend's `/admin/` URL and sign in. Locally this is
   `http://localhost:8000/admin/`.
3. Choose **Homepage** in the menu (`/admin/homepage`). Its four labeled sections
   are Hero Section, Company Introduction, Customer Reviews, and Review Platform
   Links. No page key or JSON entry is required.
4. Edit normal text fields, upload/preview an image, and manage review cards.
   Validation messages appear in the form; correct errors before saving. Image
   files must be selected again after a failed save.
5. **Save changes** preserves publication status and updates a published page
   immediately. **Save and publish** publishes; **Save and unpublish** saves
   privately and removes the managed content from the public page.
6. Refresh the public homepage. Normal content edits do not require a rebuild.

The status is shown in the editor. There is no independent staged revision of an
already published page. Unpublishing restores ordinary default copy and the
illustrative hero, without restoring reviews/profile links. If another window
changes the record, the form rejects a stale save and asks you to reload.

The existing `PageContent(page_key="home")` record is reused and created on the
first successful save if absent. The key is fixed internally. Generic Page
Content administration excludes/protects Home, so there is one editing path.
No table, column, migration, additional CMS framework, or rich-text editor was
introduced.

### Storage and unaffected fields

| Stored field/key | Role |
| --- | --- |
| `headline`, `intro` | Hero heading/description; blank values restore ordinary defaults |
| `structured_data.hero` | Optimized image metadata, alternative text, illustrative status; public API projects this to `imageUrl`/alt/status |
| `structured_data.introduction` | Label, heading, description, link text, link destination |
| `structured_data.reviews` | Ordered review entries with explicit approval; unpublished entries never reach public output |
| `structured_data.profiles` | Optional Google Reviews and HomeStars URLs; empty means hidden |
| `published` | Publication status of the existing Home record |
| `body`, `seo_title`, `seo_description` | Existing values preserved; still not consumed as Home body/metadata |
| Credibility, awards, warranty, process, other Home keys | Preserved without replacement; the new editor does not expose new controls for them |

Legacy JSON entries are shown as normal review fields. Existing explicit approvals
remain intact. No source quotations are imported or approved automatically. Extra
stored review metadata and unrelated profile/introduction/hero settings are
preserved when known fields are saved. Existing SEO/body data also remain intact.

Backend validation applies text limits, URL safety, 1–5 optional ratings, explicit
review approvals, upload limits, and stale-write detection. The interface allows
up to 100 reviews. Review deletion requires confirmation and is applied only
when saved; up/down ordering is keyboard-accessible. JavaScript is required for
adding/deleting/reordering cards and local image preview; existing fields can be
saved without it.

Only a published Home record's currently selected `pages/` image is publicly
served. Owner thumbnails require authentication. Replaced/removed images are
retained privately rather than automatically deleted; storage cleanup must be
managed separately. Authentication, signed sessions, CSRF checks, and existing
media processing are reused.

The public API continues under `/api/v1/pages/home` and `/api/v1/media/...`.
Missing/unpublished Home still returns 404 and the frontend uses ordinary copy
fallbacks, but reviews and platform links never fall back. Existing shared trust,
award, and warranty behavior is otherwise unchanged.

## 5. Manage homepage services

1. In the CMS, open Service and edit one of the five canonical records.
2. Change `title` and `short_description` for the homepage card. Long description,
   scope, activities, expectations, cover image, and SEO changes affect service
   detail content rather than the Home card.
3. Save with `published` enabled for CMS values to reach the public service API.
4. Reload Home and check its cards, the footer, and the linked service page.

Important limits in the current implementation:

- Service creation and deletion are disabled in the admin. Additional service
  types need coordinated backend/frontend changes.
- Home always follows the canonical five-service order. There is no service
  display-order control in the current admin or homepage adapter.
- Unpublishing a canonical Service does **not** reliably hide its homepage card:
  the frontend restores that slot's default service. It also removes that
  Service's projects from the public project list. Empty title/description fields
  can similarly restore default copy.
- **Keep canonical slugs unchanged.** The actual admin registration includes a
  `slug` field and does not mark it read-only. Older documentation describes slug
  editing as disabled, but the reviewed source does not enforce that restriction.
  Treat it as an internal identifier: changing it can exclude CMS content from
  canonical API output, restore fallback cards, and break existing detail links.
- There is one project taxonomy: **Service**. There is no separate Category
  editor. Compatibility API field names do not create a second classification.

Changing service membership/order or making publication hide a card is a
development task in `content.ts`, the service fixtures, and relevant backend
contracts. It is not a routine CMS content change.

## 6. Manage featured projects and photographs

### Add or update a homepage project

1. Open Project in the CMS and create a record, or edit an existing one.
2. Set its title, unique lowercase/hyphenated URL slug, one canonical Service,
   optional public location, and summary. These populate the card.
3. Complete the case-study description/scope and other detail fields for the
   destination page, even though those fields are not shown on Home.
4. Keep a new record in **Draft** while preparing it. Use the row action
   **“Manage photos”** to upload and edit images.
5. Supply meaningful alternative text, choose a cover image, and correctly mark
   illustrative versus verified project photography. Get approval for the copy,
   location, photographs, and publication rights.
6. Use **“Secure preview”** to inspect draft content. This is an owner-only backend
   preview, not a pixel-identical preview of the Next.js homepage/card layout.
7. Enable **Featured**, choose **Published**, and confirm the linked Service is
   also published. Reload Home and the linked project page.

**Draft**, **Hidden**, and **Archived** projects do not appear publicly. Featured
never bypasses publication. Unchecking Featured removes a project from Home but
leaves an otherwise Published project in the portfolio. Hiding/unpublishing a
project removes it from public portfolio/detail/media access as well.

If more than three eligible projects are Featured, only the three newest by
creation time appear. To choose exactly three, leave Featured enabled only for
those three. A manual order, pinned position, or larger homepage selection
requires a code/data-contract change; image `sort_order` does not reorder projects.

### Cover selection and image management

Cover selection uses this order:

1. The explicitly selected project cover, if it has a usable URL.
2. The first available After/Final image in the normalized image order.
3. The first remaining image with a URL.
4. A labeled cover placeholder if no usable image exists.

The media manager supports batch upload, Before/During/After/Final stage,
numeric display order, alternative text, caption, illustrative status, cover
selection, image replacement, and removal. Images are grouped/sorted by stage
and then numeric order in the frontend. Caption text is not printed on the Home
card. Any illustrative image in the project triggers its illustrative card label,
even if the selected cover itself is real.

Accepted uploads are content-validated JPEG, PNG, or WebP, up to 12 MiB per file
and 40 million decoded pixels, with 1–20 files per batch. Processing corrects
orientation, removes EXIF metadata, reduces the longest side to at most 2560
pixels, and stores generated WebP files. These are project/service media
capabilities. Hero now has its own upload control using the same optimizer;
logos remain static assets.

Changing a project slug changes its public destination. Existing bookmarks may
break; automatic redirects for renamed project slugs are not implemented. New
slugs must be unique and use lowercase letters, digits, and hyphens.

## 7. Edit design, layout, images, and shared components

The homepage is not a visual page builder. A developer can make the following
changes in the existing frontend without inventing new CMS fields:

| Requested change | Current source of control | Scope to review |
| --- | --- | --- |
| Rewrite fixed section copy, labels, notes, or Home buttons | `src/app/(public)/page.tsx` | Home; confirm any affected destination |
| Reorder, remove, or add a Home section | Same page component | Home structure, headings, responsive layout |
| Change hero image/alt/authenticity or introduction fields | Homepage admin form | Home |
| Change logo path, crop, overlay, height, or spacing | Page component, public assets, `.home-hero*` CSS | Home; full logo also affects footer if replacing the same file |
| Change service/project card markup or labels | `src/components/ui.tsx` | All public pages using those cards |
| Change trust/review/award/warranty markup or fixed panel labels | `src/components/trust-sections.tsx` | Other pages using the same sections |
| Change default trust items or warranty | `src/lib/trust.ts` | Consumers of these defaults; reviews/profile URLs no longer fall back |
| Change Home process titles/default descriptions | `src/lib/process.ts` | Home and other consumers, including Process fallback |
| Change navigation or footer columns | `site-header.tsx`, `site-footer.tsx` | All public pages |
| Change colors, typography, grids, spacing, borders, or button appearance | `src/styles/globals.css` | Shared visual styles across the site |
| Change which data Home reads or its fallback rules | `src/lib/content.ts` and the Home component | CMS integration and other consumers of shared data |
| Make currently fixed content editable in admin | Frontend wiring; possibly API/types/admin/schema changes | A separate implementation step; adding arbitrary JSON keys alone is insufficient |

### Current design settings

- Brand colors include deep blue `#0B4054` and olive `#969C24`; off-white
  `#F7F7F4`, white, and charcoal support the page. CSS variables at `:root`
  centralize the palette.
- Body text uses Arial/Helvetica/sans-serif. Headings use Georgia/Times New
  Roman/serif. Font families and responsive sizes are defined in global CSS.
- The content container is up to 1200px wide, with responsive side margins.
- Desktop service/project grids use three columns; medium widths from 761 to
  1100px use two; widths up to 760px use one. Trust cards use four columns on
  large screens, two at medium widths, and one on small screens.
- Small screens switch navigation to the menu button and stack split sections,
  warranty content, review/award panels, and the process preview.
- The hero crops its image with `object-fit: cover`; its overlay is stronger on
  small screens. Replacing an image requires checking both wide and narrow crops.
- Visible focus outlines, the skip link, semantic headings/landmarks, image
  alternative text, menu accessibility, and reduced-motion rules are part of the
  current presentation. Keep these working when changing the design.

Static brand assets are in `frontend/public/brand/`: compact navigation logo,
full hero/footer logo, and `torenovate-favicon.png`. The favicon path is configured
in `src/app/layout.tsx`. Update meaningful alternative text and image dimensions
when the asset changes. Keep original artwork separately and publish optimized
derivatives. New filenames can help ensure updated assets are requested after
deployment; update all references to a renamed asset.

There is no Home carousel, video background, slideshow, lightbox, animation
editor, dark-mode switch, multilingual selector, or per-device content editor.
Such requests require implementation. Project galleries on detail pages do not
automatically add these features to Home.

## 8. Search metadata and environment settings

Search/browser metadata is separate from visible page content.

| Item | Current homepage behavior | How to change it |
| --- | --- | --- |
| Browser/search title | Normally `Premium Build & Renovate | TORENOVATE`; an optional service-area phrase is added before branding | Homepage `metadata` declaration and `SEO_SERVICE_AREA` |
| Meta description | “Professional Residential General Contracting, Construction & Renovations Across Toronto and the GTA.” | Homepage metadata source |
| CMS Home SEO overrides | Currently not passed to `pageMetadata` | Developer must wire Home metadata to the managed page before those admin fields work |
| Canonical homepage URL | Configured site origin plus `/`; defaults to `http://localhost:3000/` when origin is absent/invalid | `SITE_URL`, validated in `seo.ts` |
| Open Graph/Twitter | Generated title, description, and page URL; Home does not supply a dedicated social-share image | `seo.ts` and Home metadata input |
| Language/locale | Document `en-CA`; Open Graph `en_CA` | Root layout and SEO helper |
| Favicon | `/brand/torenovate-favicon.png` | Public asset and root layout |
| Search index/follow | Explicitly disabled unless indexing conditions are met | `SITE_INDEXABLE` and a valid public HTTPS `SITE_URL` |
| `robots.txt` | Disallows crawling when indexing is off; otherwise advertises sitemap and restricts admin/API paths | `src/app/robots.ts` and SEO settings |
| `sitemap.xml` | Empty unless indexing is enabled and CMS mode is configured; otherwise includes Home and public routes/content | `src/app/sitemap.ts`, environment, public CMS records |

`SEO_SERVICE_AREA` adds wording such as “in [approved area]” to the generated
homepage title. It does not rewrite visible Toronto/GTA copy or the fixed meta
description. A developer must update those separately if the service area changes.

Relevant frontend environment variables are documented in
[`frontend/.env.example`](../frontend/.env.example):

| Variable | Purpose |
| --- | --- |
| `CMS_API_URL` | Server-side CMS base URL ending in `/api/v1`; controls Home managed-data mode |
| `NEXT_PUBLIC_API_URL` | Browser API base for functionality such as the Contact quote form; not the Home server-side content switch |
| `SITE_URL` | Exact intended public origin, without credentials, subpath, query, or fragment |
| `SITE_INDEXABLE` | Explicit opt-in string `true`; also requires a valid public HTTPS origin to enable indexing |
| `SEO_SERVICE_AREA` | Optional approved regional phrase used by metadata helpers |

Use `.env.local` for local frontend configuration and the deployment provider's
environment configuration in production. Restart development after changes;
rebuild/redeploy production when changing environment-driven metadata. Never put
backend credentials in browser-visible `NEXT_PUBLIC_` variables.

The CMS field called `structured_data` is a content object for the frontend. The
homepage does not render it as schema.org JSON-LD. Business/rating structured
search markup would be a separate development task.

## 9. All homepage actions and destinations

| Visitor action | Destination/result |
| --- | --- |
| Focus and activate Skip to content | Moves to `#main-content` |
| Click either logo | `/` |
| Click Home | `/` |
| Click Services / Explore all services | `/services` |
| Click Projects / Explore Our Projects / Explore our projects | `/projects` |
| Click Our Process / View our process | `/process` |
| Click About | `/about` |
| Click the company introduction link | Owner-configured internal/HTTP(S) destination; defaults to `/about`; hidden if empty |
| Click Contact or any Home Request a Quote button | `/contact` |
| Click a service title | `/services/[canonical-slug]` |
| Click a featured project's image or title | `/projects/[project-slug]` |
| Click Google Reviews / HomeStars profile | Configured external profile in a new tab |
| Click Original review | That review's optional external URL in a new tab |
| Click Official award information | First displayed award's optional external URL in a new tab |
| Click Privacy Policy | `/privacy` |
| Use Menu / Close menu on a narrow screen | Opens/closes the same navigation links |

Home has no direct inquiry submission, portfolio filter, search box, login,
checkout, file-upload form, or review-submission interaction. All current Home
quote links go to plain `/contact`; they do not preselect a service/project.

The Contact journey is a separate page. Its Version 1 form can validate and
privately store quote inquiries for owner review when configured correctly. It
does not send email or provide CRM functions. A successful click from Home
does not itself submit an inquiry. Change Contact/form behavior in its own
implementation, and test it separately when included in handover scope.

## 10. Limitations and content awaiting approval

### What cannot currently be changed through the owner interface

- Section order, visibility toggles, new sections, or arbitrary page layouts.
- Logos, favicon, visual theme, fonts, responsive rules, button styling, or grid columns.
  The hero photograph is now owner-managed.
- Most section labels/headings/introductions, the Why statements, header/footer
  copy, button labels/targets, and fixed approval notices.
- Home process steps through a Process CMS record.
- Home search title/description through the existing Home SEO fields.
- Service membership/order or primary designation; hiding a canonical card by
  unpublishing a Service is counteracted by fallback behavior.
- Featured-project limit or a manual project-card order.
- Hiding credibility or warranty simply by clearing CMS data, because their
  source defaults still reappear. Reviews and profile links now clear correctly.
- Multiple award panels, award/credential badges, live review imports, or a
  direct homepage quote form.

These are current interface/integration limits, not permanent design limits.
Each can be scoped as a development step. This guide does not implement them.

### Visible provisional material to resolve during handover

| Material | What still needs a decision/action |
| --- | --- |
| Hero illustration and photography notice | Supply approved real imagery through Homepage, set alt text, and mark its authenticity; the notice follows the image selection |
| “Featured project examples” / “Portfolio direction” | Decide final labels even when real CMS projects replace examples |
| Illustrative fixture records | Use CMS mode and approved published projects; confirm no demonstration work is being represented as actual work |
| Why statements and confirmation note | Approve the actual positioning and update fixed source copy/note |
| Credential/insurance/WSIB cards and pending-verification introduction | Verify evidence, provide approved entries, and update fixed surrounding wording |
| Review quotations, names, dates, stars, profile links | Confirm accuracy, sources, and publication permission in the normal review editor; empty lists/URLs stay empty |
| Optional award | Confirm organization/title/year/source and update the HomeStars-specific label if necessary |
| Default “2–3 Year Workmanship Warranty” | Approve exact coverage/conditions or replace the default before handover |
| Toronto/GTA and company-positioning copy | Confirm the actual service area and approved business description in every fixed and managed location |
| Privacy destination and quote journey | Review the separate Privacy and Contact pages before treating the linked customer journey as accepted |
| Public domain/indexing/social metadata | Configure and verify for the actual deployment after content approval |

Unpublishing Home does not take the site offline: it restores ordinary default
copy and trust/warranty fallback material. Reviews and profile links remain empty.
To remove an unapproved default warranty/credibility claim, change that remaining
default or rendering logic; unpublishing is not a universal removal mechanism.

### Failure screen

When public-page rendering fails, the current error component offers
**“We couldn't load this page.”**, **“Please try again, or return to the home
page.”**, a **“Try again”** button, and a **“Return Home”** link. Wording and
recovery behavior are source-controlled in `src/app/(public)/error.tsx`, not CMS
content. A fallback for missing Home content is different from this request-error
screen.

## 11. Suggested incremental handover

This sequence uses existing capabilities and separates content acceptance from
later feature requests:

1. **Agree on copy and brand assets.** Collect approved hero image/logo files,
   H1/introduction, service-area wording, and all fixed section copy. Identify any
   provisional notice that still needs to remain visible.
2. **Complete the five service cards.** Edit the CMS titles/summaries and review
   each destination. Retain canonical slugs.
3. **Prepare the portfolio.** Create approved projects, upload real images,
   choose covers, publish eligible records, and feature the intended selection.
4. **Approve trust material.** Verify credentials, insurance/WSIB statements,
   review text/links, recognition, and warranty. Update managed data and any
   remaining trust/warranty defaults or fixed surrounding copy that would otherwise remain.
5. **Review the full page on desktop and mobile.** Include the header menu,
   keyboard navigation, long text, hero crop, card links, footer, empty states,
   and every quote entry point. Verify the result in CMS mode.
6. **Review linked journeys and metadata.** Accept service/project details,
   About, Process, Contact, and Privacy within their own scope; configure the
   production domain and indexing only after approval.
7. **Record acceptance and remaining work.** Note which sections are approved,
   what still needs client input, and which requested changes require development.
   Source publication, production deployment, database content, and uploaded
   media are separate deliverables.

For routine CMS edits, save/publish and verify the affected public sections and
their links. For source/layout changes, run the appropriate existing frontend
checks and inspect desktop/mobile presentation. No new test suite is needed
merely to edit this documentation.

See the [deployment runbook](../docs/DEPLOYMENT.md) and
[maintenance guide](../docs/README_MAINTENANCE_FA.md) for operational handover.
Database records, uploaded media, and local environment settings are not
transferred by copying or publishing this repository alone.

## 12. Source file reference

Paths below are relative to the repository root. Shared components can affect
more than Home; check their other consumers before editing them.

| File | Responsibility |
| --- | --- |
| [Home page](../frontend/src/app/(public)/page.tsx) | Section order, fixed copy, managed hero/introduction, featured limit, current Home metadata |
| [Public layout](../frontend/src/app/(public)/layout.tsx) | Wraps public routes in the shared shell |
| [Root layout](../frontend/src/app/layout.tsx) | Language, shared metadata defaults, favicon, stylesheet imports |
| [Public shell](../frontend/src/components/public-shell.tsx) | Skip link, header, main landmark, footer |
| [Header](../frontend/src/components/site-header.tsx) | Navigation, compact logo, quote button, mobile menu |
| [Footer](../frontend/src/components/site-footer.tsx) | Footer copy, full logo, company/service/legal links |
| [UI components](../frontend/src/components/ui.tsx) | Section, service/project cards, process list, closing CTA |
| [Trust components](../frontend/src/components/trust-sections.tsx) | Trust cards, reviews, first award, profile links, warranty rendering |
| [Content access](../frontend/src/lib/content.ts) | CMS reads, types, canonical service merge/fallbacks |
| [Current content map](../docs/CONTENT_MANAGEMENT.md) | Shared company, review, warranty, process, and publication sources; provisional trust defaults have been removed |
| [Process defaults](../frontend/src/lib/process.ts) | Six-stage titles, summaries, details |
| [Project adapter](../frontend/src/lib/projects.ts) | Image normalization/order and cover selection |
| [Service defaults](../frontend/src/data/services.ts) | Five canonical service definitions/default copy |
| [Project fixtures](../frontend/src/data/projects.ts) | Illustrative records used without CMS configuration |
| [Global styles](../frontend/src/styles/globals.css) | Brand variables, fonts, spacing, sections, responsive layout |
| [SEO helpers](../frontend/src/lib/seo.ts) | Origin validation, indexing conditions, canonical/social metadata |
| [Robots route](../frontend/src/app/robots.ts) | Crawler policy |
| [Sitemap route](../frontend/src/app/sitemap.ts) | Public route discovery when enabled |
| [Public error screen](../frontend/src/app/(public)/error.tsx) | Rendering-error recovery text/actions |
| [Frontend environment example](../frontend/.env.example) | Supported public-site configuration variables |
| [Homepage admin](../backend/app/admin/homepage.py) | Single Home form, validation, persistence, image upload, publication, stale-write checks |
| [Homepage template](../backend/app/admin/templates/homepage.html) | Owner fields, image previews, review cards, ordering/deletion controls |
| [Homepage validation](../backend/app/schemas/homepage.py) | Text limits, link and review validation |
| [Homepage projection](../backend/app/services/homepage.py) | Ordinary defaults, legacy form loading, public review/profile projection |
| [Owner guide](OWNER_GUIDE.md) | Short practical editing instructions |
| [Admin setup](../backend/app/admin/setup.py) | Dedicated Homepage registration, generic Home protection, existing administration |
| [Admin tools](../backend/app/admin/tools.py) | Project batch uploads, cover controls, metadata editing, secure preview |
| [CMS models](../backend/app/models/cms.py) | Stored fields, defaults, project visibility, canonical taxonomy |
| [Public content API](../backend/app/api/v1/endpoints/content.py) | Published record selection/order, approval filtering, public media authorization |
| [Media processing](../backend/app/services/media.py) | Upload validation, optimization, generated media storage |

The repository also contains older stage/preview documents. When a historical
description differs from the current source, use the current implementation and
this guide's explicit limitations when explaining homepage capabilities.
