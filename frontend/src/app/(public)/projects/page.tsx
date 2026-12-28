import type { Metadata } from "next";
import { pageMetadata } from "@/lib/seo";
import { ProjectBrowser } from "@/components/project-browser";
import { CTASection, PageHero, Section } from "@/components/ui";
import { getProjects, getServices, getPageContent } from "@/lib/content";
import { getQueryValue } from "@/lib/navigation";
import type { SearchParams } from "@/types/content";

export async function generateMetadata({ searchParams }: { searchParams: Promise<SearchParams> }): Promise<Metadata> {
  const [content, projects, query] = await Promise.all([getPageContent("projects"), getProjects(), searchParams]);
  return pageMetadata("/projects", "Renovation Project Portfolio",
    "Explore TORENOVATE renovation projects and before, during and after photographs.",
    content, !projects.some((project) => project.status === "published") || Object.keys(query).length > 0);
}

export default async function ProjectsPage({ searchParams }: { searchParams: Promise<SearchParams> }) {
  const params = await searchParams;
  const [projects, services, content] = await Promise.all([getProjects(), getServices(), getPageContent("projects")]);
  return (
    <>
      <PageHero eyebrow="Projects & case studies" title={content?.headline || "Craftsmanship, documented with clarity."}>
        <p className="lead">{content?.intro ?? "Explore our renovation projects, from planning through the finished details."}</p>
        {content?.body && <p style={{ whiteSpace: "pre-line" }}>{content.body}</p>}
      </PageHero>
      <Section title="Explore the portfolio" tone="muted">
        <ProjectBrowser projects={projects} services={services} serviceSlug={getQueryValue(params.service !== undefined ? params.service : params.category)} />
      </Section>
      <CTASection title="Planning something similar?" description="Request a quote to start discussing your renovation." />
    </>
  );
}
