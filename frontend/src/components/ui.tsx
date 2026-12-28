/* eslint-disable @next/next/no-img-element */
import Link from "next/link";
import type { ReactNode } from "react";

import { projectProcess } from "@/lib/process";
import type { ProcessStep } from "@/lib/process";
import { selectProjectCover } from "@/lib/projects";
import type { NormalizedProject, Service } from "@/types/content";

export function Breadcrumbs({ items }: { items: { label: string; href?: string }[] }) {
  return (
    <nav className="breadcrumbs container" aria-label="Breadcrumb">
      <ol>{items.map((item, index) => (
        <li key={index}>{item.href ? <Link href={item.href}>{item.label}</Link> : <span aria-current="page">{item.label}</span>}</li>
      ))}</ol>
    </nav>
  );
}

export function PageHero({ eyebrow, title, children }: { eyebrow?: string; title: string; children?: ReactNode }) {
  return <section className="page-hero"><div className="container"><p className="eyebrow">{eyebrow ?? "TORENOVATE"}</p><h1>{title}</h1>{children}</div></section>;
}

export function Section({ title, children, tone = "default" }: { title?: string; children: ReactNode; tone?: "default" | "muted" }) {
  return <section className={tone === "muted" ? "section section--muted" : "section"}><div className="container">{title && <h2>{title}</h2>}{children}</div></section>;
}

export function CTASection({ title, description, href = "/contact", label = "Request a Quote" }: { title: string; description: string; href?: string; label?: string }) {
  if (!title && !description && !label) return null;
  return <section className="section section--dark"><div className="container cta"><div>{title && <h2>{title}</h2>}{description && <p>{description}</p>}</div>{label && <Link className="button button--light" href={href}>{label}</Link>}</div></section>;
}

export function PlaceholderImage({ label, tall = false }: { label: string; tall?: boolean }) {
  return <div className={tall ? "placeholder-image placeholder-image--tall" : "placeholder-image"} role="img" aria-label={`${label}: photo unavailable`}>Photo unavailable</div>;
}

export function ServiceCard({ service }: { service: Service }) {
  return <article className={service.primary ? "card service-card service-card--primary" : "card service-card"}><p className="eyebrow">{service.primary ? "Primary service" : "Service"}</p><h3><Link href={`/services/${service.slug}`}>{service.title} <span aria-hidden="true">→</span></Link></h3>{service.shortDescription && <p>{service.shortDescription}</p>}</article>;
}

export function ProjectCard({
  project,
}: {
  project: NormalizedProject;
}) {
  const cover = selectProjectCover(project);

  return (
    <article className="card project-card">
      <Link className="project-card__image" href={`/projects/${project.slug}`} aria-label={`View ${project.title}`}>
        {cover?.url ? (
          <img src={cover.url} alt={cover.alt ?? cover.label} width={cover.width} height={cover.height} loading="lazy" decoding="async" />
        ) : (
          <PlaceholderImage label={`${project.title} cover image`} />
        )}
      </Link>
      <p className="eyebrow">Project · {project.serviceTitle}</p>
      <h3><Link href={`/projects/${project.slug}`}>{project.title} <span aria-hidden="true">→</span></Link></h3>
      {project.location && <p className="project-location">{project.location}</p>}
      <p>{project.summary}</p>
    </article>
  );
}

export function ProcessSteps({ showDescriptions = false, steps = projectProcess }: { showDescriptions?: boolean; steps?: ProcessStep[] }) {
  return <ol className={showDescriptions ? "process-steps process-steps--detailed" : "process-steps"}>{steps.map((step, index) => <li key={step.title}><span>{index + 1}</span><strong>{step.title}</strong>{showDescriptions && <p>{step.summary}</p>}</li>)}</ol>;
}
