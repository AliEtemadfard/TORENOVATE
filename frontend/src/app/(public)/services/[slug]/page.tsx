import Image from "next/image";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { Breadcrumbs, CTASection, PageHero, ProjectCard, Section } from "@/components/ui";
import { getProjectsForService, getService } from "@/lib/content";
import { quoteHref } from "@/lib/navigation";
import { serviceMetadata } from "@/lib/seo";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const service = await getService(slug);
  if (!service) notFound();
  return serviceMetadata(service);
}

export default async function ServiceDetailPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const service = await getService(slug);
  if (!service) notFound();
  const relatedProjects = await getProjectsForService(service.slug);
  // CMS uploads are already optimized WebP files. Serve them directly, as the
  // homepage hero does, without tying Next's image loader to a deployment host.
  const managedImage = Boolean(process.env.CMS_API_URL && /^https?:\/\//.test(service.image ?? ""));
  const expectations = service.expectations ?? [];
  const paragraphs = service.description.split(/\r\n|\n|\r/).map((text) => text.trim()).filter(Boolean);
  const overviewHeading = service.overviewHeading?.trim() || `About ${service.title}`;
  const caption = service.imageCaption?.trim();

  return (
    <>
      <Breadcrumbs items={[{ label: "Home", href: "/" }, { label: "Services", href: "/services" }, { label: service.title }]} />
      <PageHero eyebrow={service.primary ? "Primary service" : "Residential renovation service"} title={service.title}>
        <p className="lead">{service.shortDescription}</p>
        <div className="button-row"><Link className="button" href={quoteHref({ service: service.slug })}>Request a Quote</Link><Link className="button button--secondary" href={`/projects?service=${encodeURIComponent(service.slug)}`}>Related Projects</Link></div>
      </PageHero>
      {(paragraphs.length > 0 || service.image) && <Section>
        <div className="service-overview">
          <div>
            <p className="eyebrow">Service overview</p>
            <h2>{overviewHeading}</h2>
            {paragraphs.map((paragraph, index) => <p className="lead" key={index}>{paragraph}</p>)}
          </div>
          {service.image && (
            <figure className="service-photo">
              <div className="service-visual">
                <Image src={service.image} alt={(service.imageAlt || service.title).replace(/^Illustrative\s+/i, "")} fill unoptimized={managedImage} sizes="(max-width: 760px) 100vw, 50vw" />
              </div>
              {caption && <figcaption>{caption}</figcaption>}
            </figure>
          )}
        </div>
      </Section>}
      {service.scopeGroups?.length ? (
        <Section title={`${service.title} scope`} tone="muted"><div className="scope-groups">{service.scopeGroups.map((group) => <article key={group.title}><h3>{group.title}</h3><ul>{group.items.map((item) => <li key={item}>{item}</li>)}</ul></article>)}</div></Section>
      ) : (
        service.includes.length > 0 && <Section title="Typical project activities" tone="muted"><ul className="check-list">{service.includes.map((item) => <li key={item}>{item}</li>)}</ul></Section>
      )}
      {service.capabilities.length > 0 && <Section title="Project capabilities"><div className="feature-grid">{service.capabilities.map((item) => <div key={item}><h3>{item}</h3></div>)}</div></Section>}
      {expectations.length > 0 && <Section title="What clients can expect" tone="muted"><ol className="expectation-list">{expectations.map((item, index) => <li key={item}><span>{String(index + 1).padStart(2, "0")}</span><p>{item}</p></li>)}</ol></Section>}
      <Section title="Related projects">
        {relatedProjects.length ? <div className="card-grid">{relatedProjects.map((project) => <ProjectCard key={project.slug} project={project} />)}</div> : <div className="context-note"><p>No projects to display for this service yet.</p></div>}
        <p className="section-link"><Link className="text-link" href={`/projects?service=${encodeURIComponent(service.slug)}`}>Browse projects for this service <span aria-hidden="true">→</span></Link></p>
      </Section>
      <Section title="Understand the renovation process" tone="muted"><p>See the six-stage path from site visit and consultation through warranty and support.</p><Link className="text-link" href="/process">Learn about our process <span aria-hidden="true">→</span></Link></Section>
      <CTASection title="Discuss your project" description={`Request a quote for ${service.title.toLowerCase()}.`} href={quoteHref({ service: service.slug })} />
    </>
  );
}
