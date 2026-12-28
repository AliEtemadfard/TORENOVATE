/* eslint-disable @next/next/no-img-element */
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { ProjectGallery } from "@/components/project-gallery";
import { Breadcrumbs, CTASection, PlaceholderImage, ProjectCard, Section } from "@/components/ui";
import { getProject, getProjects, getService, getServices } from "@/lib/content";
import { quoteHref } from "@/lib/navigation";
import { selectProjectCover } from "@/lib/projects";
import { projectMetadata } from "@/lib/seo";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const project = await getProject(slug);
  if (!project) notFound();
  return projectMetadata(project);
}

export default async function ProjectDetailPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const project = await getProject(slug);
  if (!project) notFound();

  const service = await getService(project.serviceSlug);
  const allProjects = (await getProjects()).filter((item) => item.slug !== project.slug);
  const serviceProjects = allProjects.filter((item) => item.serviceSlug === project.serviceSlug);
  const relatedProjects = Array.isArray(project.relatedProjectSlugs)
    ? project.relatedProjectSlugs.flatMap((slug) => allProjects.filter((item) => item.slug === slug)).slice(0, 3)
    : serviceProjects.slice(0, 3);
  const relatedServices = (await getServices()).filter((item) => item.slug !== project.serviceSlug && project.relatedServiceSlugs?.includes(item.slug));
  const cover = selectProjectCover(project);

  return (
    <>
      <Breadcrumbs items={[{ label: "Home", href: "/" }, { label: "Projects", href: "/projects" }, { label: project.title }]} />
      <section className="project-hero">
        <div className="container project-hero__layout">
          <div className="project-hero__content">
            <p className="eyebrow">{project.serviceTitle}</p>
            <h1>{project.title}</h1>
            {project.summary && <p className="lead">{project.summary}</p>}
            <div className="button-row">
              <Link className="button" href={quoteHref({ project: project.slug })}>Request a Similar Project</Link>
              {service && <Link className="button button--secondary" href={`/services/${service.slug}`}>Explore {service.title}</Link>}
            </div>
          </div>
          <figure className="project-hero__visual">
            {cover?.url ? (
              <img src={cover.url} alt={cover.alt ?? cover.label} width={cover.width} height={cover.height} />
            ) : (
              <PlaceholderImage label={`${project.title} cover image`} tall />
            )}
          </figure>
        </div>
      </section>

      <Section>
        <div className="case-study-overview">
          <div>
            <p className="eyebrow">Project overview</p>
            <h2>The work at a glance.</h2>
          </div>
          <div className="case-study-overview__copy">
            {project.description && <p className="lead">{project.description}</p>}
            {project.objectives?.length ? (
              <div className="case-study-objectives">
                <h3>Project objectives</h3>
                <ul>{project.objectives.map((objective) => <li key={objective}>{objective}</li>)}</ul>
              </div>
            ) : null}
          </div>
        </div>
      </Section>

      {project.scope.length > 0 && (
        <Section title="Scope of work" tone="muted">
          <ul className="check-list">{project.scope.map((item) => <li key={item}>{item}</li>)}</ul>
        </Section>
      )}

      {!!project.details?.length && <Section title="Additional project details"><ul>{project.details.map((item, index) => <li key={index}>{item}</li>)}</ul></Section>}
      {!!relatedServices.length && <Section title="Related services"><ul>{relatedServices.map((item) => <li key={item.slug}><Link href={`/services/${item.slug}`}>{item.title}</Link></li>)}</ul></Section>}

      <Section title="Project photography">
        <ProjectGallery project={project} />
      </Section>

      {(service || project.location) && (
        <Section title="Project details" tone="muted">
          <dl className="project-details">
            {service && <div><dt>Primary service</dt><dd><Link href={`/services/${service.slug}`}>{service.title}</Link></dd></div>}
            {project.location && <div><dt>Approximate location</dt><dd>{project.location}</dd></div>}
          </dl>
        </Section>
      )}

      {relatedProjects.length > 0 && (
        <Section title="Related projects">
          <div className="project-portfolio-grid project-portfolio-grid--related">
            {relatedProjects.map((item) => <ProjectCard key={item.slug} project={item} />)}
          </div>
          <p className="section-link"><Link className="text-link" href="/projects">View all projects <span aria-hidden="true">→</span></Link></p>
        </Section>
      )}

      <CTASection title="Request a similar project" description="Tell us which elements you would like to explore for your home." href={quoteHref({ project: project.slug })} label="Request a Similar Project" />
    </>
  );
}
