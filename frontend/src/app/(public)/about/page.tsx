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
  const [projects, content, homeContent] = await Promise.all([
    getProjects(), getPageContent("about"), getPageContent("home"),
  ]);
  const managed = content?.structuredData;
  const recognition = homeContent?.structuredData;
  const copy = managed?.about;
  const values = managed?.workingApproach?.items?.filter((item) => item.title || item.text) ?? [];
  const featuredProjects = projects.filter((project) => project.featured).slice(0, 3);
  return (
    <>
      <PageHero eyebrow={copy?.heroLabel ?? "About TORENOVATE"} title={content?.headline || "About TORENOVATE"}>
        <p className="lead">{content?.intro ?? "Learn about our approach to residential renovation."}</p>
      </PageHero>
      {content?.body && <Section><p className="lead" style={{ whiteSpace: "pre-line" }}>{content.body}</p></Section>}
      {managed?.nameRoots?.text && <Section>
        <div className="about-intro">
          <div><p className="eyebrow">{copy?.storyLabel ?? "Company background"}</p><h2>{managed.nameRoots.title ?? "Our company"}</h2></div>
          <p className="lead" style={{ whiteSpace: "pre-line" }}>{managed.nameRoots.text}</p>
        </div>
      </Section>}
      {(managed?.positioning?.text || managed?.mission?.text) && <Section title={managed?.positioning?.title ?? "Our approach"} tone="muted">
        <div className="content-measure">
          {managed?.positioning?.text && <p className="lead" style={{ whiteSpace: "pre-line" }}>{managed.positioning.text}</p>}
          {managed?.mission?.text && <><h3>{managed.mission.title ?? "Our mission"}</h3><p style={{ whiteSpace: "pre-line" }}>{managed.mission.text}</p></>}
        </div>
      </Section>}
      {values.length > 0 && <Section>
        <div className="section-heading-row"><div><p className="eyebrow">{managed?.workingApproach?.label ?? "Working approach"}</p><h2>{managed?.workingApproach?.title ?? "Our values"}</h2></div></div>
        <div className="feature-grid feature-grid--compact">
          {values.map((value, index) => <div key={index}><span className="feature-number">{String(index + 1).padStart(2, "0")}</span><h3>{value.title}</h3><p style={{ whiteSpace: "pre-line" }}>{value.text}</p></div>)}
        </div>
      </Section>}
      {(copy?.credibilityText || managed?.credibility?.length) ? <Section title={copy?.credibilityTitle ?? "Professional background & credibility"} tone="muted">
        {copy?.credibilityText && <p className="section-intro" style={{ whiteSpace: "pre-line" }}>{copy.credibilityText}</p>}
        {!!managed?.credibility?.length && <TrustSignals signals={managed.credibility} />}
      </Section> : null}
      <Section title={copy?.reviewsTitle ?? "Reviews & recognition"}><ReviewsRecognition reviews={recognition?.reviews} awards={recognition?.awards} profiles={recognition?.profiles} /></Section>
      {managed?.warranty?.text && <Section tone="muted"><WarrantySupport warranty={{ title: managed.warranty.title || "Warranty & support", text: managed.warranty.text }} /></Section>}
      <Section title={copy?.projectsTitle ?? "Selected projects"} tone="muted">
        {featuredProjects.length ? (
          <div className="card-grid">{featuredProjects.map((project) => <ProjectCard key={project.slug} project={project} />)}</div>
        ) : (
          <div className="portfolio-empty"><h3>{copy?.projectsEmptyTitle ?? "No projects to display yet"}</h3><p>{copy?.projectsEmptyText ?? ""}</p></div>
        )}
        {copy?.projectsLinkText !== "" && <p className="section-link"><Link className="text-link" href="/projects">{copy?.projectsLinkText ?? "View all projects"} <span aria-hidden="true">→</span></Link></p>}
      </Section>
      <CTASection title={copy?.ctaTitle ?? "Discuss your renovation"} description={copy?.ctaText ?? "Tell us what you are planning for your home."} label={copy?.ctaLabel ?? "Request a Quote"} />
    </>
  );
}
