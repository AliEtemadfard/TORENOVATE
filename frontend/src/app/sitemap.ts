import type { MetadataRoute } from "next";

import { getProjects, getServices } from "@/lib/content";
import { searchIndexingEnabled, siteOrigin } from "@/lib/seo";

export const dynamic = "force-dynamic";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  // Never advertise test/mock data or an unapproved domain to crawlers.
  if (!searchIndexingEnabled || !process.env.CMS_API_URL) return [];
  const staticPaths = ["/", "/about", "/process", "/services", "/projects", "/contact"];
  const [services, projects] = await Promise.all([getServices(), getProjects()]);
  return [
    ...staticPaths.map((path) => ({ url: new URL(path, siteOrigin).toString() })),
    ...services.map((service) => ({
      url: new URL(`/services/${encodeURIComponent(service.slug)}`, siteOrigin).toString(),
    })),
    ...projects.map((project) => ({
      url: new URL(`/projects/${encodeURIComponent(project.slug)}`, siteOrigin).toString(),
    })),
  ];
}
