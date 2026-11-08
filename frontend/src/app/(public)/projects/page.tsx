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
      <PageHero eyebrow="Projects & case studies" title="Craftsmanship, documented with clarity.">
        <p className="lead">Explore flexible project case-study layouts designed to show the scope, process, and finished details behind residential renovation work.</p>
        {!process.env.CMS_API_URL && <p className="temporary-note">Illustrative portfolio preview - approved TORENOVATE project photography and details are required before launch.</p>}
      </PageHero>
      <Section title="Explore the portfolio" tone="muted">
        <p className="section-intro">Each preview demonstrates how a real project can be presented with the photography that is genuinely available - without empty gallery stages.</p>
        <ProjectBrowser projects={projects} services={services} serviceSlug={getQueryValue(params.service !== undefined ? params.service : params.category)} />
      </Section>
      <CTASection title="Planning something similar?" description="Request a quote to start discussing your renovation." />
    </>
  );
}
