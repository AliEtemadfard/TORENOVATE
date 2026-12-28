import type { Metadata } from "next";
import Link from "next/link";

import { CTASection, PageHero, ProjectCard, Section, ServiceCard } from "@/components/ui";
import { getPageContent, getProjects, getServices } from "@/lib/content";
import { pageMetadata, withServiceArea } from "@/lib/seo";

export async function generateMetadata(): Promise<Metadata> {
  const content = await getPageContent("services");
  return pageMetadata(
    "/services",
    withServiceArea("Residential Renovation Services"),
    "Explore general contracting, basement, kitchen, bathroom, deck and exterior renovation services.",
    content,
  );
}

export default async function ServicesPage() {
  const [projects, services, content] = await Promise.all([getProjects(), getServices(), getPageContent("services")]);
  return (
    <>
      <PageHero eyebrow="Our services" title={content?.headline || "Residential renovation services organized around the whole project."}>
        <p className="lead">{content?.intro ?? "Explore our residential renovation services."}</p>
        {content?.body && <p style={{ whiteSpace: "pre-line" }}>{content.body}</p>}
      </PageHero>
      <Section>
        <div className="intro-split">
          <div><p className="eyebrow">General contractor approach</p><h2>One coordinated scope, with specialist trades where required.</h2></div>
          <div className="intro-split__copy"><p className="lead">TORENOVATE manages project planning, construction sequencing, and coordination. Plumbing, electrical, HVAC, roofing, and other specialist work may be coordinated through subcontractors as the project requires.</p></div>
        </div>
      </Section>
      <Section title="Renovation services" tone="muted">
        <div className="card-grid services-grid">{services.map((service) => <ServiceCard key={service.slug} service={service} />)}</div>
      </Section>
      <Section>
        <div className="section-heading-row"><div><p className="eyebrow">Our work</p><h2>Related projects</h2></div><Link className="text-link" href="/projects">Browse all projects <span aria-hidden="true">→</span></Link></div>
        {projects.length ? (
          <div className="card-grid">{projects.slice(0, 3).map((project) => <ProjectCard key={project.slug} project={project} />)}</div>
        ) : (
          <div className="portfolio-empty"><h3>No projects to display yet</h3></div>
        )}
      </Section>
      <CTASection title="Have a renovation in mind?" description="Request a quote to begin a project conversation." />
    </>
  );
}
