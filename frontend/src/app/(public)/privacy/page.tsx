import type { Metadata } from "next";
import Link from "next/link";

import { pageMetadata } from "@/lib/seo";
import { PageHero, Section } from "@/components/ui";
import { getPageContent } from "@/lib/content";

const privacySummary = "How TORENOVATE collects, uses and protects information submitted through torenovate.ca.";

export async function generateMetadata(): Promise<Metadata> {
  return pageMetadata("/privacy", "Privacy Policy", privacySummary, await getPageContent("privacy"), true);
}

export default async function PrivacyPage() {
  const content = await getPageContent("privacy");
  return <>
    <PageHero title={content?.headline?.trim() || "Privacy Policy"}>
      <p className="lead">{content?.intro?.trim() || privacySummary}</p>
    </PageHero>
    {content?.body?.trim() ? (
      <Section><div className="content-measure" style={{ whiteSpace: "pre-line" }}>{content.body}</div></Section>
    ) : (
      <>
        <Section title="Information you provide">
          <div className="content-measure">
            <p>The inquiry form asks for your name, email address and a description of your request. For renovation inquiries, you can also provide a phone number, project location, service, timing and budget range. If you open the form from a project page, the form may include a reference to that project.</p>
            <p>Share only the information needed for your inquiry. A city or neighbourhood is enough for an initial quote request. Please leave out payment details, government identification and sensitive documents.</p>
          </div>
        </Section>
        <Section title="How we use and protect information" tone="muted">
          <div className="content-measure">
            <p>TORENOVATE uses inquiry details to review your request, contact you, and discuss the scope, timing or pricing of a proposed project. Requests are stored in a private administration system with access restricted to authorized users.</p>
            <p>Hosting and backup providers may process information to operate and protect the site. We may also disclose information when required by law. Technical information, such as an IP address, may be processed to protect the site and limit abusive submissions. The administration area uses a session cookie to keep authorized users signed in.</p>
          </div>
        </Section>
        <Section title="Retention and privacy requests">
          <div className="content-measure">
            <p>We keep personal information as needed to respond to your inquiry, maintain records related to any resulting project, and meet applicable legal obligations.</p>
            <p>To ask about our privacy practices, request access to or correction of your information, or raise a concern, use the <Link href="/contact">contact form</Link>. Write “Privacy request” in the description and include an email address where we can reply. We may ask for information to verify your identity before providing access or making changes.</p>
          </div>
        </Section>
      </>
    )}
  </>;
}
