# About Page Management

Values and professional background also appear on Home. Warranty text is shared
by Home, About, and Process; clearing the terms or unpublishing About hides them
everywhere. Additional Page Text edits the About body. See the
[current content map](../docs/CONTENT_MANAGEMENT.md) for all shared sources.

Sign in to the existing Content Manager and select **About Page Management**
(`/admin/about-page`). The editor uses normal fields and the existing About
record. You never need to enter `page_key` or edit JSON.

## What you can edit

| Editor section | Controls |
| --- | --- |
| Page Introduction | Small label, main heading, introductory description |
| Company Background and Story | Section label, heading, company story |
| Mission and Positioning | Positioning heading/statement and optional mission heading/statement |
| Values and Working Approach | Section label/heading and three value-card headings/descriptions |
| Professional Background | Heading and approved background description |
| Shared Reviews | About's section heading only; review content stays in Homepage |
| Warranty and Support | Heading and approved description, without an automatic duration claim |
| Featured Projects | Section heading, empty-state heading/description, portfolio-link text |
| Contact Invitation | Closing heading, description, and quote-button text |
| Search Metadata | Optional custom search title and description |

The same section components, colors, grids, and mobile layout are retained.
Descriptions are plain text and support line breaks. Empty optional story,
mission, value cards, background, and warranty text stays hidden rather than
displaying invented history, credentials, values, or warranty promises. Fill
those fields with approved company copy when ready.

## Save and publish

1. Edit the fields you need.
2. **Save changes** preserves the current publication status. On a published
   record, saved changes become public immediately.
3. **Save and publish** makes the managed About content public.
4. **Save and unpublish** saves privately. The public About route still opens
   with neutral defaults and its shared reviews/projects; private About copy is
   not returned by the public API.
5. Refresh `/about`. Ordinary content changes do not require a frontend rebuild.

There is no separate staged revision of a published page. A stale form is
rejected if another window has changed the record; reload before saving again.
Validation messages identify fields that exceed their text limits.

## Existing shared management

- **Customer reviews, approval/order, platform links, and recognition:** read
  from Home. Use the existing **Homepage** management. Only the About section
  heading is edited here. No review records are copied into About.
- **Featured projects and photos:** use **Projects**, including Manage photos,
  publication, cover selection, and Featured. About shows up to three eligible
  featured projects; this editor changes only surrounding copy.
- **Services:** use the existing **Service** editor.
- **Images:** About currently has no page-specific static photograph. Project
  images and shared branding retain their existing sources; no competing upload
  workflow was added.
- Existing approved credibility cards and unrelated JSON/body settings are
  preserved. This simple form does not introduce a separate card/award builder.

## Safe initialization

After the normal database migrations, run the existing catalog initializer:

```powershell
Set-Location backend
python scripts/seed_catalog.py
```

It now creates a missing About record with neutral published introduction/UI
copy, empty optional business statements, and no placeholder reviews, credentials,
or warranty claims. Repeated runs do not duplicate or overwrite About content,
publication status, or existing service data. An existing unpublished record is
deliberately not republished by the seed.

No schema migration is needed: existing `PageContent` text/SEO fields and
`structured_data` hold the values. The generic Page Content form protects Home
and About so each has only its dedicated editing interface.

`GET /api/v1/pages/about` returns the record when published. After deliberate
unpublishing it returns 404 by the existing publication contract; this does not
mean the public `/about` route is missing.
