import type { Metadata } from "next";
import { pageMetadata } from "@/lib/seo";
import Link from "next/link";

import { QuoteForm } from "@/components/quote-form";
import { ContactDetails } from "@/components/contact-details";
import { PageHero, Section } from "@/components/ui";
import { getPageContent, getProject, getService, getServices } from "@/lib/content";
import { getQueryValue } from "@/lib/navigation";
import type { SearchParams } from "@/types/content";

export async function generateMetadata({ searchParams }: { searchParams: Promise<SearchParams> }): Promise<Metadata> {
  const content = await getPageContent("contact");
  const query = await searchParams;
  return pageMetadata("/contact", "Request a Renovation Quote",
    "Contact TORENOVATE to discuss your renovation plans and request a quote.",
    content, Object.keys(query).length > 0);
}

export default async function ContactPage({ searchParams }: { searchParams: Promise<SearchParams> }) {
  const params = await searchParams;
  const project = await getProject(getQueryValue(params.project) ?? "");
  // A selected project determines its own service if both query values exist.
  const service = await getService(project?.serviceSlug ?? getQueryValue(params.service) ?? "");

  const content = await getPageContent("contact");
  return (
    <>
      <PageHero title={content?.headline || "Request a quote"}>
        <p className="lead">{content?.intro ?? "Share a few details about your renovation."}</p>
        <p>Submit the project details below and the TORENOVATE team will follow up.</p>
      </PageHero>
      <Section title="Start the conversation">
        <div className="contact-layout">
          <div>
            <h3>Your renovation plans</h3>
            <p>Tell us what you would like to change, where the project is located, and when you hope to get started.</p>
            {project && <p className="context-note">Inspired by: <Link href={`/projects/${project.slug}`}>{project.title}</Link></p>}
            {service && <p className="context-note">Selected service: <strong>{service.title}</strong></p>}
            <p><Link href="/services">Explore services</Link> · <Link href="/process">See our process</Link></p>
            {content?.body && <p style={{ whiteSpace: "pre-line" }}>{content.body}</p>}
            <ContactDetails details={content?.structuredData?.contact} />
          </div>
          <div>
            <h3>Quote request form</h3>
            <QuoteForm
              key={`${service?.slug ?? ""}:${project?.slug ?? ""}`}
              services={(await getServices()).map(({ slug, title }) => ({ slug, title }))}
              selectedService={service?.slug}
              selectedProject={project?.slug}
            />
          </div>
        </div>
      </Section>
    </>
  );
}
