// The public website reads CMS content server-side when CMS_API_URL is configured.
// Without it, the original local mock fixtures remain available for prototype review.
import { projects as mockProjects } from "@/data/projects";
import { services as mockServices } from "@/data/services";
import { createCmsMediaResolver } from "@/lib/cms-media";
import { normalizeProjects } from "@/lib/projects";
import { cache } from "react";
import { safeContentLink } from "@/lib/links";
import { siteOrigin } from "@/lib/seo";
import type { NormalizedProject, Project, Service } from "@/types/content";

const apiBase = process.env.CMS_API_URL?.trim().replace(/\/$/, "");
const resolveCmsMediaUrl = createCmsMediaResolver(apiBase, process.env.NEXT_PUBLIC_API_URL?.trim());

export type ManagedCredibility = { title: string; text: string; approved?: boolean };
export type ManagedReview = {
  reviewer: string;
  text: string;
  source: string;
  rating?: number;
  date?: string;
  href?: string;
  approved?: boolean;
};
export type ManagedAward = { title: string; text: string; href?: string; approved?: boolean };
export type ManagedWarranty = { title?: string; text?: string };
export type ManagedProfileLinks = { googleReviews?: string; homeStars?: string };
export type ManagedProcessStep = { title: string; summary: string; detail: string };
export type ManagedContact = { email?: string; phone?: string; address?: string; hours?: string };
export type ManagedPage = {
  key: string;
  headline: string;
  intro: string;
  body: string;
  seoTitle?: string;
  seoDescription?: string;
  structuredData?: {
    contact?: ManagedContact;
    about?: {
      heroLabel?: string;
      storyLabel?: string;
      credibilityTitle?: string;
      credibilityText?: string;
      reviewsTitle?: string;
      projectsTitle?: string;
      projectsEmptyTitle?: string;
      projectsEmptyText?: string;
      projectsLinkText?: string;
      ctaTitle?: string;
      ctaText?: string;
      ctaLabel?: string;
    };
    mission?: { title?: string; text?: string };
    workingApproach?: { label?: string; title?: string; items?: { title: string; text: string }[] };
    hero?: { imageUrl?: string | null; alt?: string; illustrative?: boolean };
    introduction?: {
      label?: string;
      heading?: string;
      description?: string;
      link_text?: string;
      link_url?: string;
    };
    nameRoots?: { title?: string; text?: string };
    positioning?: { title?: string; text?: string };
    credibility?: ManagedCredibility[];
    reviews?: ManagedReview[];
    awards?: ManagedAward[];
    warranty?: ManagedWarranty;
    profiles?: ManagedProfileLinks;
    process?: ManagedProcessStep[];
  };
};

const apiGet = cache(async function apiGet<T>(path: string, optional = false): Promise<T | null> {
  if (!apiBase) return null;
  const response = await fetch(`${apiBase}${path}`, { cache: "no-store" });
  if (response.status === 404 && optional) return null;
  if (!response.ok) {
    throw new Error(`TORENOVATE CMS request failed (${response.status}) for ${path}`);
  }
  return (await response.json()) as T;
});

export async function getServices(): Promise<Service[]> {
  if (!apiBase) return mockServices;
  return getPublishedServices();
}

/** Published CMS records only; sitemap discovery must never use fixture fallbacks. */
export async function getPublishedServices(): Promise<Service[]> {
  if (!apiBase) return [];
  const services = (await apiGet<Service[]>("/services")) ?? [];
  return services.map((service) =>
    service.image ? { ...service, image: resolveCmsMediaUrl(service.image) } : service,
  );
}

export async function getService(slug: string): Promise<Service | undefined> {
  return (await getServices()).find((service) => service.slug === slug);
}

export async function getProjects(): Promise<NormalizedProject[]> {
  if (!apiBase) return normalizeProjects(mockProjects);
  return normalizeProjects((await apiGet<Project[]>("/projects")) ?? [], resolveCmsMediaUrl);
}

export async function getProject(slug: string): Promise<NormalizedProject | undefined> {
  return (await getProjects()).find((project) => project.slug === slug);
}

export async function getProjectsForService(serviceSlug: string): Promise<NormalizedProject[]> {
  return (await getProjects()).filter((project) => project.serviceSlug === serviceSlug);
}

export async function getPageContent(key: string): Promise<ManagedPage | null> {
  if (!apiBase) return null;
  const page = await apiGet<ManagedPage>(`/pages/${encodeURIComponent(key)}`, true);
  const hero = page?.structuredData?.hero;
  if (!page || !hero?.imageUrl) return page;
  return {
    ...page,
    structuredData: {
      ...page.structuredData,
      hero: { ...hero, imageUrl: resolveCmsMediaUrl(hero.imageUrl) },
    },
  };
}

export async function resolveContentLink(value?: string): Promise<string | undefined> {
  const href = safeContentLink(value, true);
  if (!href) return undefined;
  const parsed = new URL(href, siteOrigin);
  const publicHost = new URL(siteOrigin).hostname.replace(/^www\./, "");
  if (!href.startsWith("/") && parsed.hostname.replace(/^www\./, "") !== publicHost) return href;
  const path = parsed.pathname.replace(/\/$/, "") || "/";
  if (["/", "/services", "/projects", "/process", "/about", "/contact", "/privacy"].includes(path)) return href;
  const parts = path.split("/");
  if (parts.length === 3 && parts[1] === "services" && await getService(parts[2])) return href;
  if (parts.length === 3 && parts[1] === "projects" && await getProject(parts[2])) return href;
  return undefined;
}
