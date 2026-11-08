import Link from "next/link";

import { ProjectCard } from "@/components/ui";
import type { NormalizedProject, Service } from "@/types/content";

export function ProjectBrowser({ projects, services, serviceSlug }: {
  projects: NormalizedProject[];
  services: Service[];
  serviceSlug?: string;
}) {
  if (!projects.length) {
    return (
      <div className="portfolio-empty">
        <h3>Published projects will appear here</h3>
        <p>The gallery is intentionally empty until genuine TORENOVATE project photographs and descriptions are approved.</p>
      </div>
    );
  }
  const validService = services.some((service) => service.slug === serviceSlug);
  const selected = validService ? serviceSlug : undefined;
  const shownProjects = selected ? projects.filter((project) => project.serviceSlug === selected) : projects;
  const filters = [{ slug: "", title: "All projects" }, ...services];

  return (
    <>
      <nav className="filter-bar" aria-label="Project services">
        {filters.map(({ slug, title }) => (
          <Link
            key={slug}
            className={!selected && !slug || selected === slug ? "filter-button filter-button--active" : "filter-button"}
            aria-current={!selected && !slug || selected === slug ? "true" : undefined}
            href={slug ? `/projects?service=${encodeURIComponent(slug)}` : "/projects"}
            scroll={false}
          >{title}</Link>
        ))}
      </nav>
      {serviceSlug && !validService && serviceSlug !== "all" && <p className="context-note">Service not found. Showing all projects.</p>}
      <p className="results-count">{shownProjects.length} {shownProjects.length === 1 ? "project" : "projects"}</p>
      {shownProjects.length ? (
        <div className="project-portfolio-grid">{shownProjects.map((project) => <ProjectCard key={project.slug} project={project} />)}</div>
      ) : (
        <div className="context-note"><p>Project examples for this service will be added here.</p><Link href="/projects">Browse all projects</Link></div>
      )}
    </>
  );
}
