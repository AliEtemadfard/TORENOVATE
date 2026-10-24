import type { Metadata } from "next";
import { pageMetadata } from "@/lib/seo";
import { PageHero, Section } from "@/components/ui";

export async function generateMetadata(): Promise<Metadata> {
  return pageMetadata("/privacy", "Privacy Policy",
    "TORENOVATE privacy information.", null, true);
}

export default function PrivacyPage() {
  return <><PageHero title="Privacy Policy"><p className="lead">Placeholder page for the future TORENOVATE privacy policy.</p></PageHero><Section title="Privacy information coming later"><p>Final privacy language has intentionally not been drafted for this information architecture prototype.</p></Section></>;
}
