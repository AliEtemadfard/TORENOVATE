import Image from "next/image";
import type { Metadata } from "next";
import Link from "next/link";

import { ReviewsRecognition, TrustSignals, WarrantySupport } from "@/components/trust-sections";
import { CTASection, ProcessSteps, ProjectCard, Section, ServiceCard } from "@/components/ui";
import { getPageContent, getProjects, getServices } from "@/lib/content";
import { pageMetadata, withServiceArea } from "@/lib/seo";
import { safeContentLink } from "@/lib/links";

export const metadata: Metadata = pageMetadata(
  "/",
  withServiceArea("Premium Build & Renovate"),
  "Professional Residential General Contracting, Construction & Renovations Across Toronto and the GTA.",
);

export default async function HomePage() {
  const [projects, services, content] = await Promise.all([getProjects(), getServices(), getPageContent("home")]);
  const featuredProjects = projects.filter((project) => project.featured).slice(0, 3);
  const managed = content?.structuredData;
  const usingIllustrativeFixtures = !process.env.CMS_API_URL;
  const hero = managed?.hero;
  const introduction = managed?.introduction;
  const introductionUrl = safeContentLink(introduction?.link_url ?? "/about", true);
  const introductionExternal = introductionUrl?.startsWith("http");

  return (
    <>
      <section className="home-hero" aria-labelledby="home-hero-heading">
        <Image
          className="home-hero__image"
          src={hero?.imageUrl || "/images/hero-illustrative-kitchen.png"}
          alt={hero?.imageUrl ? hero.alt || "TORENOVATE residential renovation" : "Illustrative contemporary residential kitchen interior"}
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
          <p className="home-hero__lead">{content?.intro || "Professional Residential General Contracting, Construction & Renovations Across Toronto and the GTA."}</p>
          <div className="button-row">
            <Link className="button" href="/contact">Request a Quote</Link>
            <Link className="button button--ghost" href="/projects">Explore Our Projects</Link>
          </div>
          {(!hero?.imageUrl || hero.illustrative !== false) && <p className="illustrative-note">Illustrative image — approved TORENOVATE photography required.</p>}
        </div>
      </section>

      <Section>
        <div className="intro-split">
          <div>
            <p className="eyebrow">{introduction?.label ?? "A connected approach"}</p>
            <h2>{introduction?.heading ?? "General contracting for the renovation as a whole."}</h2>
          </div>
          <div className="intro-split__copy">
            <p className="lead">{introduction?.description ?? "TORENOVATE is positioned for homeowners planning complete, coordinated residential renovation work rather than isolated handyman tasks."}</p>
            {introductionUrl && (introduction?.link_text ?? "About TORENOVATE") && <Link className="text-link" href={introductionUrl} target={introductionExternal ? "_blank" : undefined} rel={introductionExternal ? "noopener noreferrer" : undefined}>{introduction?.link_text ?? "About TORENOVATE"} <span aria-hidden="true">→</span></Link>}
          </div>
        </div>
      </Section>

      <Section title="Services for a connected scope" tone="muted">
        <p className="section-intro">Explore five connected services, with General Contracting as the primary project-delivery service.</p>
        <div className="card-grid card-grid--three services-grid">{services.map((service) => <ServiceCard key={service.slug} service={service} />)}</div>
        <p className="section-link"><Link className="text-link" href="/services">Explore all services <span aria-hidden="true">→</span></Link></p>
      </Section>

      <Section>
        <div className="section-heading-row">
          <div><p className="eyebrow">Portfolio direction</p><h2>Featured project examples</h2></div>
          <Link className="text-link" href="/projects">Explore our projects <span aria-hidden="true">→</span></Link>
        </div>
        {featuredProjects.length ? (
          <><p className="section-intro">{usingIllustrativeFixtures ? "Illustrative layout examples for development review — not completed TORENOVATE work." : "Published TORENOVATE projects selected for the homepage."}</p><div className="card-grid project-grid">{featuredProjects.map((project) => <ProjectCard key={project.slug} project={project} />)}</div></>
        ) : (
          <div className="portfolio-empty"><h3>Project portfolio in preparation</h3><p>Verified TORENOVATE project photographs and descriptions will be published here after client approval.</p></div>
        )}
      </Section>

      <Section tone="muted">
        <div className="why-layout">
          <div><p className="eyebrow">Why TORENOVATE</p><h2>A practical, project-led client experience.</h2><p className="temporary-note">Positioning statements below require client confirmation.</p></div>
          <div className="feature-grid feature-grid--compact">
            <div><span className="feature-number">01</span><h3>One renovation conversation</h3><p>Plan the overall scope before breaking it into individual tasks.</p></div>
            <div><span className="feature-number">02</span><h3>Clearer project path</h3><p>Use an understandable sequence from first discussion to handover.</p></div>
            <div><span className="feature-number">03</span><h3>Built around the home</h3><p>Keep connected spaces, trades, and finishing decisions in view.</p></div>
          </div>
        </div>
      </Section>

      <Section>
        <div className="section-heading-row"><div><p className="eyebrow">Trust &amp; credibility</p><h2>Evidence-led, with verification before launch.</h2></div></div>
        <p className="section-intro">The client has identified the following credibility topics. Exact credentials, coverage, and supporting documentation remain pending.</p>
        <TrustSignals signals={managed?.credibility} />
      </Section>

      <Section title="Customer reviews & recognition" tone="muted"><ReviewsRecognition reviews={managed?.reviews} awards={managed?.awards} profiles={managed?.profiles} /></Section>

      <Section><WarrantySupport warranty={managed?.warranty} /></Section>

      <Section>
        <div className="process-preview">
          <div><p className="eyebrow">How we work</p><h2>A clear six-stage process.</h2><p className="lead">From Site Visit &amp; Consultation through project-specific Warranty &amp; Support.</p><Link className="text-link" href="/process">View our process <span aria-hidden="true">→</span></Link></div>
          <ProcessSteps />
        </div>
      </Section>

      <CTASection title="Planning a residential renovation?" description="Tell us about the scope you are considering and begin with a project conversation." />
    </>
  );
}
