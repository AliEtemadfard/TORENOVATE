import Link from "next/link";

import { getServices } from "@/lib/content";

export async function SiteFooter() {
  const services = await getServices();
  return (
    <footer className="site-footer">
      <div className="container footer-grid">
        <div>
          <Link className="wordmark" href="/"><span>TORENOVATE</span></Link>
          <p className="footer-motto">Premium Build &amp; Renovate</p>
          <p>Residential general contracting and renovation positioning for review. <span className="temporary-note">(Client confirmation required)</span></p>
        </div>
        <div><h2>Company</h2><Link href="/about">About</Link><Link href="/process">Our Process</Link></div>
        <div><h2>Services</h2>{services.map((service) => <Link key={service.slug} href={`/services/${service.slug}`}>{service.title}</Link>)}</div>
        <div><h2>Portfolio</h2><Link href="/projects">Projects</Link><h2>Contact</h2><Link href="/contact">Request a Quote</Link></div>
        <div><h2>Legal</h2><Link href="/privacy">Privacy Policy</Link></div>
      </div>
    </footer>
  );
}
