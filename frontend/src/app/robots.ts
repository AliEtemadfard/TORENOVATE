import type { MetadataRoute } from "next";

import { searchIndexingEnabled, siteOrigin } from "@/lib/seo";

export const dynamic = "force-dynamic";

export default function robots(): MetadataRoute.Robots {
  if (!searchIndexingEnabled) {
    return { rules: [{ userAgent: "*", disallow: "/" }] };
  }
  return {
    rules: [{
      userAgent: "*",
      allow: ["/", "/api/v1/media/"],
      disallow: ["/admin", "/admin-tools", "/api/"],
    }],
    sitemap: `${siteOrigin}/sitemap.xml`,
  };
}
