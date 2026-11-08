import type { Metadata } from "next";
import Link from "next/link";

import { WarrantySupport } from "@/components/trust-sections";
import { CTASection, PageHero, ProcessSteps, ProjectCard, Section } from "@/components/ui";
import { projectProcess } from "@/lib/process";
import { getPageContent, getProjects } from "@/lib/content";
import { pageMetadata } from "@/lib/seo";

export async function generateMetadata(): Promise<Metadata> {
  const content = await getPageContent("process");
  return pageMetadata(
    "/process",
    "Our Six-Stage Renovation Process",
    "Understand the TORENOVATE project process from site visit and consultation through warranty and support.",
    content,
  );
}

export default async function ProcessPage() {
  const [projects, content] = await Promise.all([getProjects(), getPageContent("process")]);
  const managedSteps = content?.structuredData?.process;
  const steps = managedSteps?.length === 6 ? managedSteps : projectProcess;
  return (
    <>
      <PageHero eyebrow="Six clear stages" title={content?.headline || "Our project process"}>
        <p className="lead">{content?.intro || "A practical path from the first site conversation through handover, warranty, and support."}</p>
      </PageHero>
      <Section title="The renovation journey"><ProcessSteps showDescriptions steps={steps} /></Section>
      <Section title="What each stage means" tone="muted">
        <ol className="process-details process-details--stage-two">{steps.map((step, index) => <li key={step.title}><span className="process-detail-number">{String(index + 1).padStart(2, "0")}</span><div><h3>{step.title}</h3><p>{step.detail}</p></div></li>)}</ol>
      </Section>
      <Section><WarrantySupport warranty={content?.structuredData?.warranty} /></Section>
      <Section title="Project examples" tone="muted">{projects.length ? <><p className="section-intro">{!process.env.CMS_API_URL ? "Illustrative layout examples only — not completed TORENOVATE work." : "Published TORENOVATE project examples."}</p><div className="card-grid">{projects.slice(0, 3).map((project) => <ProjectCard key={project.slug} project={project} />)}</div></> : <div className="portfolio-empty"><h3>Project portfolio in preparation</h3><p>Verified project content will be added after client approval.</p></div>}<p className="section-link"><Link className="text-link" href="/projects">View all projects <span aria-hidden="true">→</span></Link></p></Section>
      <CTASection title="Start your project conversation" description="Tell us about the property, the scope you are considering, and where you would like to begin." />
    </>
  );
}
