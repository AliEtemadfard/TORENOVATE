// The public website reads CMS content server-side when CMS_API_URL is configured.
// Without it, the original local mock fixtures remain available for prototype review.
import { projects as mockProjects } from "@/data/projects";
import { services as mockServices } from "@/data/services";
import { normalizeProjects } from "@/lib/projects";
import type { NormalizedProject, Project, Service } from "@/types/content";

const apiBase = process.env.CMS_API_URL?.replace(/\/$/, "");

type ManagedPage = { key: string; headline: string; intro: string; body: string; seoTitle?: string; seoDescription?: string };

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
  return (await apiGet<Service[]>("/services")) ?? [];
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
