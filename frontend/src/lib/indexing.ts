type IndexingEnvironment = {
  SITE_URL?: string;
  SITE_INDEXABLE?: string;
  CMS_API_URL?: string;
};

/** One policy for page metadata, robots.txt, and sitemap.xml. */
export function getIndexingConfiguration(env: IndexingEnvironment) {
  const flag = env.SITE_INDEXABLE?.trim() || "false";
  if (flag !== "true" && flag !== "false") {
    throw new Error("SITE_INDEXABLE must be true or false.");
  }

  let origin: URL | undefined;
  try {
    const url = new URL(env.SITE_URL?.trim() || "");
    if (["http:", "https:"].includes(url.protocol) && !url.username && !url.password &&
      !url.search && !url.hash && url.pathname === "/") origin = url;
  } catch { /* An unconfigured local preview uses its local origin. */ }

  if (flag === "true") {
    const hostname = origin?.hostname.replace(/^\[|\]$/g, "").replace(/\.$/, "").toLowerCase() || "";
    if (origin?.protocol !== "https:" || !hostname.includes(".") ||
      hostname === "localhost" || hostname.endsWith(".localhost") ||
      hostname.endsWith(".local") || hostname.endsWith(".test") ||
      /^\d+(?:\.\d+){3}$/.test(hostname) || hostname.includes(":")) {
      throw new Error("Indexing requires SITE_URL to be the public HTTPS domain origin.");
    }
    try {
      const api = new URL(env.CMS_API_URL?.trim() || "");
      if (!["http:", "https:"].includes(api.protocol) || api.username || api.password ||
        api.search || api.hash || api.pathname.replace(/\/$/, "") !== "/api/v1") throw new Error();
    } catch {
      throw new Error("Indexing requires CMS_API_URL ending in /api/v1; demo content must stay noindex.");
    }
  }

  return {
    siteOrigin: origin?.origin ?? "http://localhost:3000",
    searchIndexingEnabled: flag === "true",
  };
}
