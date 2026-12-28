import type { MetadataRoute } from "next";

import { getProjects, getPublishedServices } from "@/lib/content";
import { searchIndexingEnabled, siteOrigin } from "@/lib/seo";

export const dynamic = "force-dynamic";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  // Never advertise test/mock data or an unapproved domain to crawlers.
  if (!searchIndexingEnabled || !process.env.CMS_API_URL) return [];
  const staticPaths = ["/", "/about", "/process", "/services", "/contact"];
  const [services, projects] = await Promise.all([getPublishedServices(), getProjects()]);
  const publishedProjects = projects.filter((project) => project.status === "published");
  if (publishedProjects.length) staticPaths.push("/projects");
  return [
    ...staticPaths.map((path) => ({ url: new URL(path, siteOrigin).toString() })),
    ...services.map((service) => ({
      url: new URL(`/services/${encodeURIComponent(service.slug)}`, siteOrigin).toString(),
    })),
    ...publishedProjects.map((project) => ({
      url: new URL(`/projects/${encodeURIComponent(project.slug)}`, siteOrigin).toString(),
    })),
  ];
}
