import Image from "next/image";
import type { Metadata } from "next";
import Link from "next/link";

import { ReviewsRecognition, TrustSignals, WarrantySupport } from "@/components/trust-sections";
import { CTASection, ProcessSteps, ProjectCard, Section, ServiceCard } from "@/components/ui";
import { getPageContent, getProjects, getServices, resolveContentLink } from "@/lib/content";
import { buildMetadata, searchIndexingEnabled, SITE_NAME, siteOrigin, withServiceArea } from "@/lib/seo";
import { resolveProcessSteps } from "@/lib/process";

export async function generateMetadata(): Promise<Metadata> {
  const content = await getPageContent("home");
  return buildMetadata({
    path: "/",
    fallbackTitle: withServiceArea("Home Renovation & General Contracting"),
    fallbackDescription: "TORENOVATE provides residential general contracting, kitchen, bathroom and basement renovations, and deck and exterior work across Toronto and the GTA.",
    seoTitle: content?.seoTitle,
    seoDescription: content?.seoDescription,
    imageUrl: content?.structuredData?.hero?.imageUrl || undefined,
    imageAlt: content?.structuredData?.hero?.alt,
  });
}

export default async function HomePage() {
  const [projects, services, content, about, process] = await Promise.all([
    getProjects(), getServices(), getPageContent("home"), getPageContent("about"), getPageContent("process"),
  ]);
  const featuredProjects = projects.filter((project) => project.featured).slice(0, 3);
  const managed = content?.structuredData;
  const company = about?.structuredData;
  const values = company?.workingApproach?.items?.filter((item) => item.title || item.text) ?? [];
  const steps = resolveProcessSteps(process?.structuredData?.process);
  const hero = managed?.hero;
  const introduction = managed?.introduction;
  const introductionLabel = introduction?.label ?? "A connected approach";
  const introductionHeading = introduction?.heading ?? "General contracting for the renovation as a whole.";
  const introductionDescription = introduction?.description ?? "TORENOVATE is positioned for homeowners planning complete, coordinated residential renovation work rather than isolated handyman tasks.";
  const introductionUrl = await resolveContentLink(introduction?.link_url ?? "/about");
  const introductionExternal = introductionUrl?.startsWith("http");

  return (
    <>
      {searchIndexingEnabled && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify({
        "@context": "https://schema.org",
        "@type": "WebSite",
        name: SITE_NAME,
        url: new URL("/", siteOrigin).href,
      }).replace(/</g, "\\u003c") }} />}
      <section className="home-hero" aria-labelledby="home-hero-heading">
        <Image
          className="home-hero__image"
          src={hero?.imageUrl || "/images/hero-illustrative-kitchen.png"}
          alt={(hero?.imageUrl ? hero.alt || "TORENOVATE residential renovation" : "Contemporary residential kitchen interior").replace(/^Illustrative\s+/i, "")}
          unoptimized={Boolean(hero?.imageUrl)}
          fill
          priority
          sizes="100vw"
        />
        <div className="home-hero__scrim" />
        <div className="container home-hero__content">
          <Image className="home-hero__brand" src="/brand/torenovate-logo-full.png" alt="TORENOVATE — Premium Build & Renovate" width={2171} height={724} priority />
          <p className="eyebrow eyebrow--light">Toronto &amp; GTA residential contracting</p>
          <h1 id="home-hero-heading">{content?.headline || "Premium Build & Renovate"}</h1>
          {(content?.intro ?? "Professional Residential General Contracting, Construction & Renovations Across Toronto and the GTA.") && <p className="home-hero__lead">{content?.intro ?? "Professional Residential General Contracting, Construction & Renovations Across Toronto and the GTA."}</p>}
          <div className="button-row">
            <Link className="button" href="/contact">Request a Quote</Link>
            <Link className="button button--ghost" href="/projects">Explore Our Projects</Link>
          </div>
        </div>
      </section>

      {(introductionLabel || introductionHeading || introductionDescription || (introductionUrl && introduction?.link_text)) && <Section>
        <div className="intro-split">
          <div>
            {introductionLabel && <p className="eyebrow">{introductionLabel}</p>}
            {introductionHeading && <h2>{introductionHeading}</h2>}
          </div>
          <div className="intro-split__copy">
            {introductionDescription && <p className="lead">{introductionDescription}</p>}
            {introductionUrl && (introduction?.link_text ?? "About TORENOVATE") && <Link className="text-link" href={introductionUrl} target={introductionExternal ? "_blank" : undefined} rel={introductionExternal ? "noopener noreferrer" : undefined}>{introduction?.link_text ?? "About TORENOVATE"} <span aria-hidden="true">→</span></Link>}
          </div>
        </div>
      </Section>}

      {content?.body && <Section><p className="lead" style={{ whiteSpace: "pre-line" }}>{content.body}</p></Section>}

      {services.length > 0 && <Section title="Services for your renovation" tone="muted">
        <div className="card-grid card-grid--three services-grid">{services.map((service) => <ServiceCard key={service.slug} service={service} />)}</div>
        <p className="section-link"><Link className="text-link" href="/services">Explore all services <span aria-hidden="true">→</span></Link></p>
      </Section>}

      <Section>
        <div className="section-heading-row">
          <div><p className="eyebrow">Our work</p><h2>Featured projects</h2></div>
          <Link className="text-link" href="/projects">Explore our projects <span aria-hidden="true">→</span></Link>
        </div>
        {featuredProjects.length ? (
          <div className="card-grid project-grid">{featuredProjects.map((project) => <ProjectCard key={project.slug} project={project} />)}</div>
        ) : (
          <div className="portfolio-empty"><h3>No projects to display yet</h3></div>
        )}
      </Section>

      {values.length > 0 && <Section tone="muted">
        <div className="why-layout">
          <div><p className="eyebrow">{company?.workingApproach?.label ?? "Why TORENOVATE"}</p><h2>{company?.workingApproach?.title ?? "Our approach"}</h2></div>
          <div className="feature-grid feature-grid--compact">
            {values.map((value, index) => <div key={index}><span className="feature-number">{String(index + 1).padStart(2, "0")}</span><h3>{value.title}</h3><p style={{ whiteSpace: "pre-line" }}>{value.text}</p></div>)}
          </div>
        </div>
      </Section>}

      {(company?.about?.credibilityText || company?.credibility?.length) ? <Section title={company?.about?.credibilityTitle ?? "Professional background"}>
        {company?.about?.credibilityText && <p className="section-intro" style={{ whiteSpace: "pre-line" }}>{company.about.credibilityText}</p>}
        <TrustSignals signals={company?.credibility} />
      </Section> : null}

      <Section title="Customer reviews & recognition" tone="muted"><ReviewsRecognition reviews={managed?.reviews} awards={managed?.awards} profiles={managed?.profiles} /></Section>

      {company?.warranty?.text && <Section><WarrantySupport warranty={company.warranty} /></Section>}

      {steps.length > 0 && <Section>
        <div className="process-preview">
          <div><p className="eyebrow">How we work</p><h2>{process?.headline || "Our project process"}</h2>{process?.intro && <p className="lead">{process.intro}</p>}<Link className="text-link" href="/process">View our process <span aria-hidden="true">→</span></Link></div>
          <ProcessSteps steps={steps} />
        </div>
      </Section>}

      <CTASection title="Planning a residential renovation?" description="Tell us about the scope you are considering and begin with a project conversation." />
    </>
  );
}
