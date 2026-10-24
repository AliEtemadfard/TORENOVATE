import type { Metadata } from "next";
import { pageMetadata } from "@/lib/seo";
import { ProjectBrowser } from "@/components/project-browser";
import { CTASection, PageHero, Section } from "@/components/ui";
import { getProjects, getServices, getPageContent } from "@/lib/content";
import { getQueryValue } from "@/lib/navigation";
import type { SearchParams } from "@/types/content";

export async function generateMetadata({ searchParams }: { searchParams: Promise<SearchParams> }): Promise<Metadata> {
  const content = await getPageContent("projects");
  const query = await searchParams;
  return pageMetadata("/projects", "Renovation Project Portfolio",
    "Explore TORENOVATE renovation projects and before, during and after photographs.",
    content, Object.keys(query).length > 0);
}

export default async function ProjectsPage({ searchParams }: { searchParams: Promise<SearchParams> }) {
  const params = await searchParams;
  const [projects, services] = await Promise.all([getProjects(), getServices()]);
  return (
    <>
      <PageHero title="Project portfolio"><p className="lead">Explore renovation scopes and the services behind each project.</p>{!process.env.CMS_API_URL && <p>These illustrative projects will be replaced with real TORENOVATE work before launch.</p>}</PageHero>
      <Section title="Browse project categories" tone="muted">
        <ProjectBrowser projects={projects} services={services} category={getQueryValue(params.category)} />
      </Section>
      <CTASection title="Planning something similar?" description="Request a quote to start discussing your renovation." />
    </>
  );
}
