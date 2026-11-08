import type { Metadata } from "next";
import Link from "next/link";

import { ReviewsRecognition, TrustSignals, WarrantySupport } from "@/components/trust-sections";
import { CTASection, PageHero, ProjectCard, Section } from "@/components/ui";
import { getPageContent, getProjects } from "@/lib/content";
import { pageMetadata } from "@/lib/seo";

export async function generateMetadata(): Promise<Metadata> {
  const content = await getPageContent("about");
  return pageMetadata(
    "/about",
    "About Our Renovation Company",
    "Learn about TORENOVATE and our approach to general contracting and renovations.",
    content,
  );
}

export default async function AboutPage() {
  const [projects, content] = await Promise.all([getProjects(), getPageContent("about")]);
  const managed = content?.structuredData;
  return (
    <>
      <PageHero eyebrow="About TORENOVATE" title={content?.headline || "Built around the renovation as a whole."}>
        <p className="lead">{content?.intro || "A residential general contracting and renovation position designed for connected home projects."}</p>
      </PageHero>
      <Section>
        <div className="about-intro">
          <div><p className="eyebrow">Our Name, Our Roots</p><h2>{managed?.nameRoots?.title || "Toronto in our name. Renovation in our focus."}</h2></div>
          <p className="lead">{managed?.nameRoots?.text || "TORENOVATE was created by combining Toronto and Renovate, reflecting our roots in the Greater Toronto Area and our commitment to quality residential renovation and construction."}</p>
        </div>
      </Section>
      <Section title="General contracting positioning" tone="muted">
        <div className="content-measure"><p className="lead">{managed?.positioning?.text || "TORENOVATE is a partner for homeowners planning connected improvement projects, coordinating scope, trades, timing, and the details that bring a renovation together."}</p></div>
      </Section>
      <Section>
        <div className="section-heading-row"><div><p className="eyebrow">Working approach</p><h2>Designed to make the client journey clearer.</h2></div></div>
        <div className="feature-grid feature-grid--compact">
          <div><span className="feature-number">01</span><h3>Shared scope</h3><p>Begin with a clear understanding of the renovation being considered.</p></div>
          <div><span className="feature-number">02</span><h3>Connected delivery</h3><p>View the work as one renovation rather than a collection of tasks.</p></div>
          <div><span className="feature-number">03</span><h3>Practical communication</h3><p>Keep the intended next step easy to understand.</p></div>
        </div>
      </Section>
      <Section title="Professional background & credibility" tone="muted">
        <p className="section-intro">A restrained preview of credibility information identified by the client. Documentation and exact wording are required before publication.</p>
        <TrustSignals signals={managed?.credibility} />
      </Section>
      <Section title="Reviews & recognition"><ReviewsRecognition reviews={managed?.reviews} awards={managed?.awards} profiles={managed?.profiles} /></Section>
      <Section tone="muted"><WarrantySupport warranty={managed?.warranty} /></Section>
      <Section title="Selected project examples" tone="muted">
        {projects.some((project) => project.featured) ? (
          <div className="card-grid">{projects.filter((project) => project.featured).slice(0, 3).map((project) => <ProjectCard key={project.slug} project={project} />)}</div>
        ) : (
          <div className="portfolio-empty"><h3>Verified project stories are coming</h3><p>Only genuine TORENOVATE work will be shown in this section.</p></div>
        )}
        <p className="section-link"><Link className="text-link" href="/projects">View all project examples <span aria-hidden="true">→</span></Link></p>
      </Section>
      <CTASection title="Discuss your renovation" description="Tell us what you are planning for your home." />
    </>
  );
}
