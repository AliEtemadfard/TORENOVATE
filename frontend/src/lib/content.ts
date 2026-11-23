// The public website reads CMS content server-side when CMS_API_URL is configured.
// Without it, the original local mock fixtures remain available for prototype review.
import { projects as mockProjects } from "@/data/projects";
import { services as mockServices } from "@/data/services";
import { normalizeProjects } from "@/lib/projects";
import type { NormalizedProject, Project, Service } from "@/types/content";

const apiBase = process.env.CMS_API_URL?.replace(/\/$/, "");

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
export type ManagedPage = {
  key: string;
  headline: string;
  intro: string;
  body: string;
  seoTitle?: string;
  seoDescription?: string;
  structuredData?: {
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

const canonicalServiceSlugs = [
  "general-contracting",
  "basement-renovation",
  "kitchen-renovation",
  "bathroom-renovation",
  "exterior-decks",
] as const;

function withCanonicalServiceFallback(managed: Service[]): Service[] {
  const managedBySlug = new Map(managed.map((service) => [service.slug, service]));
  const fallbackBySlug = new Map(mockServices.map((service) => [service.slug, service]));

  return canonicalServiceSlugs.map((slug) => {
    const fallback = fallbackBySlug.get(slug)!;
    const service = managedBySlug.get(slug);
    if (!service) return fallback;
    return {
      ...fallback,
      ...service,
      title: service.title?.trim() || fallback.title,
      shortDescription: service.shortDescription?.trim() || fallback.shortDescription,
      description: service.description?.trim() || fallback.description,
      includes: service.includes?.length ? service.includes : fallback.includes,
      capabilities: service.capabilities?.length ? service.capabilities : fallback.capabilities,
      expectations: service.expectations?.length ? service.expectations : fallback.expectations,
      scopeGroups: service.scopeGroups?.length ? service.scopeGroups : fallback.scopeGroups,
      image: service.image || fallback.image,
      imageAlt: service.imageAlt?.trim() || fallback.imageAlt,
      primary: slug === "general-contracting",
    };
  });
}

async function apiGet<T>(path: string, optional = false): Promise<T | null> {
  if (!apiBase) return null;
  const response = await fetch(`${apiBase}${path}`, { cache: "no-store" });
  if (response.status === 404 && optional) return null;
  if (!response.ok) {
    throw new Error(`TORENOVATE CMS request failed (${response.status}) for ${path}`);
  }
  return (await response.json()) as T;
}

export async function getServices(): Promise<Service[]> {
  if (!apiBase) return mockServices;
  return withCanonicalServiceFallback((await apiGet<Service[]>("/services")) ?? []);
}

export async function getService(slug: string): Promise<Service | undefined> {
  return (await getServices()).find((service) => service.slug === slug);
}

export async function getProjects(): Promise<NormalizedProject[]> {
  const projects = !apiBase ? mockProjects : ((await apiGet<Project[]>("/projects")) ?? []);
  return normalizeProjects(projects);
}

export async function getProject(slug: string): Promise<NormalizedProject | undefined> {
  return (await getProjects()).find((project) => project.slug === slug);
}

export async function getProjectsForService(serviceSlug: string): Promise<NormalizedProject[]> {
  return (await getProjects()).filter((project) => project.serviceSlug === serviceSlug);
}

export async function getPageContent(key: string): Promise<ManagedPage | null> {
  if (!apiBase) return null;
  return await apiGet<ManagedPage>(`/pages/${encodeURIComponent(key)}`, true);
}
