import type { ManagedContact } from "@/lib/content";

export function ContactDetails({ details }: { details?: ManagedContact }) {
  if (!details) return null;
  const phone = details.phone?.replace(/[^+\d]/g, "");
  const email = details.email && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(details.email) ? details.email : undefined;
  return <div className="contact-details">
    {email && <p><a href={`mailto:${email}`}>{email}</a></p>}
    {phone && <p><a href={`tel:${phone}`}>{details.phone}</a></p>}
    {details.address && <p style={{ whiteSpace: "pre-line" }}>{details.address}</p>}
    {details.hours && <p style={{ whiteSpace: "pre-line" }}>{details.hours}</p>}
  </div>;
}
