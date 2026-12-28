# Search indexing deployment

This change prepares indexing for `https://torenovate.ca`. It does not change the
live server, DNS, Search Console, client content, or Git remotes. Indexing is
explicitly enabled for the production deployment; normal local/staging settings
remain disabled. No database migration or new dependency is required.

## 1. Apply the server environment

Review `frontend/.env.production.example` and merge its values into the production
process manager's environment or an ignored `frontend/.env.production.local`.
Do not overwrite unrelated existing settings or credentials. Next.js reads this
file for a production build/start; it does not apply to `npm run dev`.

```dotenv
SITE_URL=https://torenovate.ca
SITE_INDEXABLE=true
CMS_API_URL=http://127.0.0.1:8000/api/v1
NEXT_PUBLIC_API_URL=https://torenovate.ca/api/v1
SEO_SERVICE_AREA=Toronto and the GTA
```

The CMS address is server-side: use the actual backend host if frontend/backend
run in separate containers. The browser API address must remain publicly reachable
over HTTPS. Existing process-level variables override environment files, so remove
or update an old `SITE_INDEXABLE=false` there too. `SITE_URL` must be an origin,
without a path, query, credentials, or fragment. An invalid enabled configuration
now fails explicitly instead of producing an indexable demo or local canonical.

For local development or staging, retain `SITE_INDEXABLE=false`. A preview can use
the public canonical origin while remaining noindex.

## 2. Deploy both applications and rebuild the frontend

Apply the reviewed backend code and restart its existing service so the admin/API
exclusion headers take effect. Install from the existing dependency lockfiles and
build/start the frontend with the final environment:

```sh
cd frontend
npm ci
npm run build
```

Restart the existing frontend service after a successful build. Do not start a
second process on the same port. Merely editing an environment file or copying the
source is insufficient; the frontend must be rebuilt and restarted.

## 3. Check proxy and canonical host settings

Keep the existing `/api/v1`, `/admin`, and `/admin-tools` routing. Ensure the proxy,
CDN, and hosting platform do not inject a site-wide `X-Robots-Tag: noindex` or
replace `robots.txt` with an old maintenance file. Purge cached robots/sitemap/HTML
responses if those are cached. Do not add a blanket noindex header to all images.

HTTP should redirect to HTTPS, and HTTPS www should redirect to the non-www
canonical host. If using nginx, the following is an example of a **separate www
server block**, not a replacement for the existing application/proxy configuration:

```nginx
server {
    listen 443 ssl;
    server_name www.torenovate.ca;
    # Keep the actual certificate/key settings covering www.torenovate.ca here.
    return 301 https://torenovate.ca$request_uri;
}
```

Keep the existing HTTP redirect blocks and confirm TLS covers each hostname.
Merge and validate any nginx change with `nginx -t` before reloading it. Do not
copy this partial example over the active server configuration.

## 4. Run the read-only verification

From `frontend/`, with Node.js available:

```sh
npm run test:indexing
npm run check:indexing -- https://torenovate.ca --expect=enabled
```

If the backend is served on a different origin, supply its public versioned URL:

```sh
npm run check:indexing -- https://torenovate.ca --expect=enabled --api=https://api.example.com/api/v1
```

The HTTP check makes GET requests only. It verifies:

- Crawlable public-page metadata with one canonical on the expected domain,
  titles, descriptions, and homepage site-name data.
- Robots allows public pages and published photography, excludes admin/tool/API
  routes, and points at the canonical sitemap.
- The sitemap matches the static pages and published CMS records, without fixture
  fallbacks, duplicate URLs, filter queries, or private routes.
- The portfolio stays accessible but is omitted from indexing and the sitemap until
  at least one project is published. It becomes eligible on publication.
- Unpublished service routes return 404 and never reappear through fixture defaults.
- Sitemap pages return HTTP 200; unknown routes return 404 and noindex.
- Privacy and filter/context URLs remain noindex by design. They are not sitemap
  destinations; links from them remain followable on the enabled site.
- Backend login and health/API responses carry an exclusion header. Published
  images remain protected by the existing authorization rules, without noindex
  on successful image responses.

Do not remove the exclusions from admin or unpublished content to make the check
pass. Fix the specific failing environment, proxy, response, or content source.

For a local CMS-backed build, the equivalent commands are:

```sh
npm run check:indexing -- http://127.0.0.1:3000 --expect=enabled --origin=https://torenovate.ca --api=http://127.0.0.1:8000/api/v1
npm run check:indexing -- http://127.0.0.1:3000 --expect=disabled --origin=http://localhost:3000 --api=http://127.0.0.1:8000/api/v1
```

Use the command matching the build's actual environment; enabling indexing on a
local transport for QA does not publish that server to the Internet.

## 5. Verify ownership and submit the sitemap

These account/DNS steps must happen after deployment with the owner's authorized
access; they cannot be completed just by changing repository files.

1. In Google Search Console, add the Domain property `torenovate.ca` and publish
   the exact DNS TXT record Google supplies. Alternatively, add the URL-prefix
   property `https://torenovate.ca/` and use HTML-tag verification.
2. For HTML-tag verification, set `GOOGLE_SITE_VERIFICATION` to the **content value
   only** from Google's tag, then rebuild/restart the frontend. The root metadata
   renders the verification tag. DNS verification does not need this variable.
3. Verify ownership, then submit `https://torenovate.ca/sitemap.xml`.
4. Use URL Inspection's live test on Home and a service detail. Confirm crawling
   is allowed and the canonical is the non-www HTTPS URL, then request indexing.
5. Monitor sitemap processing and Page indexing reports after Google recrawls.
   A passing deployment check makes the site eligible; it does not guarantee
   indexing, ranking, or a particular processing time.

Use the Performance report to monitor real local queries such as “home renovation
Toronto” and “basement renovation Toronto.” Each published service has a dedicated
page. Use its owner-managed SEO title and description when more specific copy is
available. Publish genuine project descriptions and photos before promoting the
portfolio. Google decides which results to show for each location and query.

References: [Google robots metadata](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag),
[Search Console ownership verification](https://support.google.com/webmasters/answer/9008080),
[sitemap submission](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap).

## Disable indexing again

Set `SITE_INDEXABLE=false`, rebuild, and restart the frontend, then run the check
with `--expect=disabled`. This restores blocked crawling, noindex metadata, and an
empty sitemap. Search-engine removal is asynchronous; use Search Console's
appropriate removal tools if an urgent removal is required.
