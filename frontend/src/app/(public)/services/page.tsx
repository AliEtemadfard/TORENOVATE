import type { Metadata } from "next";
import Link from "next/link";

import { CTASection, PageHero, ProjectCard, Section, ServiceCard } from "@/components/ui";
import { getPageContent, getProjects, getServices } from "@/lib/content";
import { pageMetadata } from "@/lib/seo";

export async function generateMetadata(): Promise<Metadata> {
  const content = await getPageContent("services");
  return pageMetadata(
    "/services",
    "Residential General Contracting & Renovation Services",
    "Explore general contracting, basement, kitchen, bathroom, deck and exterior renovation services.",
    content,
  );
}

export default async function ServicesPage() {
  const [projects, services] = await Promise.all([getProjects(), getServices()]);
  return (
    <>
      <PageHero eyebrow="Five primary services" title="Residential renovation services organized around the whole project.">
        <p className="lead">General Contracting is the core service, supported by four focused renovation services for common residential project scopes.</p>
      </PageHero>
      <Section>
        <div className="intro-split">
          <div><p className="eyebrow">General contractor approach</p><h2>One coordinated scope, with specialist trades where required.</h2></div>
          <div className="intro-split__copy"><p className="lead">TORENOVATE manages project planning, construction sequencing, and coordination. Plumbing, electrical, HVAC, roofing, and other specialist work may be coordinated through subcontractors as the project requires.</p></div>
        </div>
      </Section>
      <Section title="Five primary services" tone="muted">
        <div className="card-grid services-grid">{services.map((service) => <ServiceCard key={service.slug} service={service} />)}</div>
      </Section>
      <Section>
        <div className="section-heading-row"><div><p className="eyebrow">Portfolio direction</p><h2>Related project examples</h2></div><Link className="text-link" href="/projects">Browse all projects <span aria-hidden="true">→</span></Link></div>
        {projects.length ? (
          <><p className="section-intro">{!process.env.CMS_API_URL ? "Illustrative layout examples only — not completed TORENOVATE work." : "Published TORENOVATE project examples."}</p><div className="card-grid">{projects.slice(0, 3).map((project) => <ProjectCard key={project.slug} project={project} />)}</div></>
        ) : (
          <div className="portfolio-empty"><h3>Project portfolio in preparation</h3><p>Verified project photography and descriptions will be added after client approval.</p></div>
        )}
      </Section>
      <CTASection title="Have a renovation in mind?" description="Request a quote to begin a project conversation." />
    </>
  );
}
