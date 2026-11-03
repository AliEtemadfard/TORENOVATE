import Image from "next/image";
import type { Metadata } from "next";
import Link from "next/link";

import { ReviewsRecognition, TrustSignals, WarrantySupport } from "@/components/trust-sections";
import { CTASection, ProcessSteps, ProjectCard, Section, ServiceCard } from "@/components/ui";
import { getProjects, getServices } from "@/lib/content";
import { pageMetadata, withServiceArea } from "@/lib/seo";

const illustrativeProjects = [
  { src: "/images/illustrative-kitchen.png", alt: "Illustrative kitchen renovation interior" },
  { src: "/images/illustrative-basement.png", alt: "Illustrative renovated lower-level family room" },
  { src: "/images/illustrative-ensuite.png", alt: "Illustrative ensuite bathroom renovation" },
];

export const metadata: Metadata = pageMetadata(
  "/",
  withServiceArea("Premium Build & Renovate"),
  "Professional Residential General Contracting, Construction & Renovations Across Toronto and the GTA.",
);

export default async function HomePage() {
  const [projects, services] = await Promise.all([getProjects(), getServices()]);
  const featuredProjects = projects.filter((project) => project.featured).slice(0, 3);

  return (
    <>
      <section className="home-hero" aria-labelledby="home-hero-heading">
        <Image
          className="home-hero__image"
          src="/images/hero-illustrative-kitchen.png"
          alt="Illustrative contemporary residential kitchen interior"
          fill
          priority
          sizes="100vw"
        />
        <div className="home-hero__scrim" />
        <div className="container home-hero__content">
          <p className="eyebrow eyebrow--light">Toronto &amp; GTA residential contracting</p>
          <h1 id="home-hero-heading">Premium Build &amp; Renovate</h1>
          <p className="home-hero__lead">Professional Residential General Contracting, Construction &amp; Renovations Across Toronto and the GTA.</p>
          <div className="button-row">
            <Link className="button button--warm" href="/contact">Request a Quote</Link>
            <Link className="button button--ghost" href="/projects">Explore Our Projects</Link>
          </div>
          <p className="illustrative-note">Illustrative image — approved TORENOVATE photography required.</p>
        </div>
      </section>

      <Section>
        <div className="intro-split">
          <div>
            <p className="eyebrow">A connected approach</p>
            <h2>General contracting for the renovation as a whole.</h2>
          </div>
          <div className="intro-split__copy">
            <p className="lead">TORENOVATE is positioned for homeowners planning complete, coordinated residential renovation work rather than isolated handyman tasks.</p>
            <p className="temporary-note">(Client confirmation required)</p>
            <Link className="text-link" href="/about">About TORENOVATE <span aria-hidden="true">→</span></Link>
          </div>
        </div>
      </Section>

      <Section title="Services for a connected scope" tone="muted">
        <p className="section-intro">Explore the current service structure. Final service descriptions remain subject to client confirmation.</p>
        <div className="card-grid card-grid--three services-grid">{services.map((service) => <ServiceCard key={service.slug} service={service} />)}</div>
        <p className="section-link"><Link className="text-link" href="/services">Explore all services <span aria-hidden="true">→</span></Link></p>
      </Section>

      <Section>
        <div className="section-heading-row">
          <div><p className="eyebrow">Portfolio direction</p><h2>Featured project examples</h2></div>
          <Link className="text-link" href="/projects">Explore our projects <span aria-hidden="true">→</span></Link>
        </div>
        <p className="section-intro">Conceptual project examples and imagery for design review only — not completed TORENOVATE work.</p>
        <div className="card-grid project-grid">
          {featuredProjects.map((project, index) => <ProjectCard key={project.slug} project={project} illustrativeImage={illustrativeProjects[index]} />)}
        </div>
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
        <TrustSignals />
      </Section>

      <Section title="Customer reviews & recognition" tone="muted"><ReviewsRecognition /></Section>

      <Section><WarrantySupport /></Section>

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
