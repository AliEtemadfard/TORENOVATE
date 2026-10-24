import type { Metadata } from "next";
import { pageMetadata } from "@/lib/seo";
import Link from "next/link";

import { getPageContent, getProjects } from "@/lib/content";
import { CTASection, PageHero, ProcessSteps, ProjectCard, Section } from "@/components/ui";

const details = [
  ["Consultation", "Discuss goals, current conditions, priorities, and the intended scope."],
  ["Estimate", "Review a clear preliminary project scope and budget direction."],
  ["Contract", "Confirm the agreed scope, schedule approach, and next steps."],
  ["Construction", "Coordinate the renovation work, trades, and site progress."],
  ["Handover", "Review the completed work and transition the space back to you."],
];

export async function generateMetadata(): Promise<Metadata> {
  const content = await getPageContent("process");
  return pageMetadata("/process", "Our Renovation Process",
    "Understand the renovation process from consultation through construction and handover.", content);
}

export default async function ProcessPage() {
  const projects = await getProjects();
  const content = await getPageContent("process");
  return <><PageHero title={content?.headline || "Our process"}><p className="lead">{content?.intro || "The path from consultation to handover."}</p></PageHero><Section title="The renovation journey"><ProcessSteps /></Section><Section title="What each step means" tone="muted"><ol className="process-details">{details.map(([title, description]) => <li key={title}><h3>{title}</h3><p>{description}</p></li>)}</ol></Section><Section title="Project examples"><div className="card-grid">{projects.slice(0, 3).map((project) => <ProjectCard key={project.slug} project={project} />)}</div><p className="section-link"><Link href="/projects">View all projects →</Link></p></Section><CTASection title="Start your project" description="Tell us what you are planning and where you would like to start." /></>;
}
