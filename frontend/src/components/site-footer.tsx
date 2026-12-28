import Link from "next/link";
import Image from "next/image";

import { getPageContent, getServices } from "@/lib/content";
import { ContactDetails } from "@/components/contact-details";

export async function SiteFooter() {
  const [services, contact] = await Promise.all([getServices(), getPageContent("contact")]);
  return (
    <footer className="site-footer">
      <div className="container footer-grid">
        <div>
          <Link className="brand-link brand-link--footer" href="/" aria-label="TORENOVATE home">
            <Image src="/brand/torenovate-logo-full.png" alt="TORENOVATE — Premium Build & Renovate" width={2171} height={724} />
          </Link>
          <p>Professional residential general contracting, construction and renovations across Toronto and the GTA.</p>
          <ContactDetails details={contact?.structuredData?.contact} />
        </div>
        <div><h2>Company</h2><Link href="/about">About</Link><Link href="/process">Our Process</Link><Link href="/contact">Contact</Link></div>
        <div><h2>Services</h2>{services.map((service) => <Link key={service.slug} href={`/services/${service.slug}`}>{service.title}</Link>)}</div>
        <div><h2>Portfolio</h2><Link href="/projects">Projects</Link><h2>Start a project</h2><Link href="/contact">Request a Quote</Link></div>
        <div><h2>Legal</h2><Link href="/privacy">Privacy Policy</Link></div>
      </div>
    </footer>
  );
}
