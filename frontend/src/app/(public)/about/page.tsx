import type { Metadata } from "next";
import { pageMetadata } from "@/lib/seo";
import Link from "next/link";

import { getPageContent, getProjects } from "@/lib/content";
import { CTASection, PageHero, ProjectCard, Section } from "@/components/ui";

export async function generateMetadata(): Promise<Metadata> {
  const content = await getPageContent("about");
  return pageMetadata("/about", "About Our Renovation Company",
    "Learn about TORENOVATE and our approach to general contracting and renovations.", content);
}

export default async function AboutPage() {
  const projects = await getProjects();
  const content = await getPageContent("about");
  return <><PageHero title={content?.headline || "About TORENOVATE"}><p className="lead">{content?.intro || "Learn about TORENOVATE."}</p></PageHero><Section title="Company story / background"><p className="lead">TORENOVATE is presented here as a professional general contractor and renovation partner for homeowners planning connected improvement projects.</p></Section><Section title="General contractor positioning" tone="muted"><p>We coordinate project scopes, trades, timing, and the details needed to move a renovation from early planning to a completed space.</p></Section><Section title="Our working approach"><div className="feature-grid"><div><h3>Clear scope</h3><p>Start with a shared understanding of the project.</p></div><div><h3>Connected delivery</h3><p>Coordinate the work as one renovation, not a collection of tasks.</p></div><div><h3>Practical communication</h3><p>Keep the client journey understandable at every stage.</p></div></div></Section><Section title="Selected project examples" tone="muted"><div className="card-grid">{projects.filter((project) => project.featured).slice(0, 3).map((project) => <ProjectCard key={project.slug} project={project} />)}</div><p className="section-link"><Link href="/projects">View all projects →</Link></p></Section><Section title="Explore how we work"><Link href="/process">View our process →</Link></Section><CTASection title="Discuss your renovation" description="Tell us what you are planning for your home." /></>;
}
