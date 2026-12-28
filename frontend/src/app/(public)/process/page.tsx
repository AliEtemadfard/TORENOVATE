import type { Metadata } from "next";
import Link from "next/link";

import { WarrantySupport } from "@/components/trust-sections";
import { CTASection, PageHero, ProcessSteps, ProjectCard, Section } from "@/components/ui";
import { resolveProcessSteps } from "@/lib/process";
import { getPageContent, getProjects } from "@/lib/content";
import { pageMetadata } from "@/lib/seo";

export async function generateMetadata(): Promise<Metadata> {
  const content = await getPageContent("process");
  return pageMetadata(
    "/process",
    "Our Renovation Process",
    "Understand the TORENOVATE project process from site visit and consultation through warranty and support.",
    content,
  );
}

export default async function ProcessPage() {
  const [projects, content, about] = await Promise.all([getProjects(), getPageContent("process"), getPageContent("about")]);
  const managedSteps = content?.structuredData?.process;
  const steps = resolveProcessSteps(managedSteps);
  return (
    <>
      <PageHero eyebrow="How we work" title={content?.headline || "Our project process"}>
        <p className="lead">{content?.intro ?? "A practical path from the first site conversation through handover, warranty, and support."}</p>
        {content?.body && <p style={{ whiteSpace: "pre-line" }}>{content.body}</p>}
      </PageHero>
      {steps.length > 0 && <><Section title="The renovation journey"><ProcessSteps showDescriptions steps={steps} /></Section>
      <Section title="What each stage means" tone="muted">
        <ol className="process-details process-details--stage-two">{steps.map((step, index) => <li key={step.title}><span className="process-detail-number">{String(index + 1).padStart(2, "0")}</span><div><h3>{step.title}</h3><p>{step.detail}</p></div></li>)}</ol>
      </Section></>}
      {about?.structuredData?.warranty?.text && <Section><WarrantySupport warranty={about.structuredData.warranty} /></Section>}
      <Section title="Projects" tone="muted">{projects.length ? <div className="card-grid">{projects.slice(0, 3).map((project) => <ProjectCard key={project.slug} project={project} />)}</div> : <div className="portfolio-empty"><h3>No projects to display yet</h3></div>}<p className="section-link"><Link className="text-link" href="/projects">View all projects <span aria-hidden="true">→</span></Link></p></Section>
      <CTASection title="Start your project conversation" description="Tell us about the property, the scope you are considering, and where you would like to begin." />
    </>
  );
}
