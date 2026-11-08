import type { Metadata } from "next";

import { selectProjectCover } from "@/lib/projects";
import type { NormalizedProject, Service } from "@/types/content";

export const SITE_NAME = "TORENOVATE";

/**
 * SITE_URL must be the actual public origin before search indexing is enabled.
 * Development remains noindex by default, even when a public URL is configured.
 */
function getConfiguredOrigin(): URL | null {
  const raw = process.env.SITE_URL?.trim();
  if (!raw) return null;
  try {
    const url = new URL(raw);
    if (!(["http:", "https:"].includes(url.protocol))) return null;
    if (url.username || url.password || url.search || url.hash || url.pathname !== "/") return null;
    return url;
  } catch {
    return null;
  }
}

export const siteOrigin = getConfiguredOrigin()?.origin ?? "http://localhost:3000";

// Explicit opt-in prevents a placeholder/local/test site being accidentally indexed.
export const searchIndexingEnabled =
  process.env.SITE_INDEXABLE === "true" &&
  getConfiguredOrigin()?.protocol === "https:" &&
  !["localhost", "127.0.0.1", "::1"].includes(getConfiguredOrigin()?.hostname ?? "");

const area = process.env.SEO_SERVICE_AREA?.trim() ?? "";

function cleanText(value: string | undefined | null): string {
  return (value ?? "").replace(/\s+/g, " ").trim();
}

function shortDescription(value: string, limit = 170): string {
  const text = cleanText(value);
  if (text.length <= limit) return text;
  const chunk = text.slice(0, limit + 1);
  const lastSpace = chunk.lastIndexOf(" ");
  return (lastSpace > Math.floor(limit * 0.65) ? chunk.slice(0, lastSpace) : chunk.slice(0, limit)).trimEnd() + "…";
}

export function withServiceArea(text: string): string {
  return area ? `${text} in ${area}` : text;
}

function brandedTitle(value: string): string {
  const title = cleanText(value);
  return title.toLowerCase().includes(SITE_NAME.toLowerCase()) ? title : `${title} | ${SITE_NAME}`;
}

function absolutePageUrl(path: string): string {
  return new URL(path, `${siteOrigin}/`).toString();
}

export type SeoInput = {
  path: string;
  fallbackTitle: string;
  fallbackDescription: string;
  seoTitle?: string | null;
  seoDescription?: string | null;
  imageUrl?: string;
  imageAlt?: string;
  noindex?: boolean;
};

export function buildMetadata(input: SeoInput): Metadata {
  const title = brandedTitle(input.seoTitle || input.fallbackTitle);
  const description = shortDescription(input.seoDescription || input.fallbackDescription) ||
    `Explore renovation services and completed projects by ${SITE_NAME}.`;
  const url = absolutePageUrl(input.path);
  const index = searchIndexingEnabled && !input.noindex;
  let image: string | undefined;
  if (input.imageUrl) {
    try {
      const candidate = new URL(input.imageUrl);
      if (["http:", "https:"].includes(candidate.protocol)) image = candidate.toString();
    } catch { /* Ignore malformed or incomplete image URLs. */ }
  }

  return {
    title,
    description,
    alternates: { canonical: url },
    robots: { index, follow: index },
    openGraph: {
      title,
      description,
      url,
      siteName: SITE_NAME,
      locale: "en_CA",
      type: "website",
      ...(image ? { images: [{ url: image, alt: input.imageAlt || title }] } : {}),
    },
    twitter: {
      card: image ? "summary_large_image" : "summary",
      title,
      description,
      ...(image ? { images: [image] } : {}),
    },
  };
}

export function serviceMetadata(service: Service): Metadata {
  return buildMetadata({
    path: `/services/${encodeURIComponent(service.slug)}`,
    fallbackTitle: withServiceArea(service.title),
    fallbackDescription: service.shortDescription || service.description ||
      `Learn about ${service.title} with ${SITE_NAME}.`,
    seoTitle: service.seoTitle,
    seoDescription: service.seoDescription,
  });
}

export function projectMetadata(project: NormalizedProject): Metadata {
  // The location comes only from this specific, verified project; no city is invented.
  const location = cleanText(project.location);
  const fallbackTitle = location && !project.title.toLowerCase().includes(location.toLowerCase())
    ? `${project.title} – ${location}` : project.title;
  const image = selectProjectCover(project);
  return buildMetadata({
    path: `/projects/${encodeURIComponent(project.slug)}`,
    fallbackTitle,
    fallbackDescription: project.summary || project.description ||
      `View this ${project.serviceTitle} renovation project by ${SITE_NAME}.`,
    seoTitle: project.seoTitle,
    seoDescription: project.seoDescription,
    imageUrl: image?.url,
    imageAlt: image?.label,
  });
}

export type PageSeo = {
  seoTitle?: string;
  seoDescription?: string;
  intro?: string;
} | null;

export function pageMetadata(
  path: string,
  fallbackTitle: string,
  fallbackDescription: string,
  page?: PageSeo,
  noindex = false,
): Metadata {
  return buildMetadata({
    path,
    fallbackTitle,
    fallbackDescription: page?.intro || fallbackDescription,
    seoTitle: page?.seoTitle,
    seoDescription: page?.seoDescription,
    noindex,
  });
}
