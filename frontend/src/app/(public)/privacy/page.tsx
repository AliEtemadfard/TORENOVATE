import type { Metadata } from "next";
import { pageMetadata } from "@/lib/seo";
import { PageHero, Section } from "@/components/ui";

export async function generateMetadata(): Promise<Metadata> {
  return pageMetadata("/privacy", "Privacy Policy",
    "TORENOVATE privacy information.", null, true);
}

export default function PrivacyPage() {
  return <>
    <PageHero title="Privacy Notice">
      <p className="lead">How information submitted through this website is handled.</p>
      <p className="temporary-note">Final legal wording, business contact details, retention period, and effective date require client approval before launch.</p>
    </PageHero>
    <Section title="Quote requests">
      <div className="content-measure">
        <p>The quote form may collect your name, email address, phone number, project location, timing, budget range, and project description. TORENOVATE uses this information to review and respond to your renovation inquiry.</p>
        <p>Requests are stored in the private owner administration system. They are not available through a public read API. This website does not currently provide customer accounts, marketing subscriptions, online payments, or a CRM.</p>
        <p>Do not submit confidential documents or sensitive personal information in the project-description field.</p>
      </div>
    </Section>
    <Section title="Access, retention, and questions" tone="muted">
      <div className="content-measure">
        <p>Access is limited to the configured site administrator. Production hosting, backups, and service providers may process stored data only as required to operate the website.</p>
        <p>The approved retention and deletion procedure, privacy contact, hosting providers, cookie statement, and any legally required notices must be added before public launch.</p>
        <p className="temporary-note">(Client confirmation required)</p>
      </div>
    </Section>
  </>;
}
