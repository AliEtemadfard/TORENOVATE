import Link from "next/link";

import { clientConfirmation, trustSignals, warrantyCopy } from "@/lib/trust";

export type Review = {
  reviewer: string;
  text: string;
  source: string;
  date?: string;
  href?: string;
};

export function TrustSignals() {
  return (
    <div className="trust-grid">
      {trustSignals.map((signal, index) => (
        <article className="trust-item" key={signal.title}>
          <span className="feature-number">{String(index + 1).padStart(2, "0")}</span>
          <h3>{signal.title}</h3>
          <p>{signal.description}</p>
          <p className="temporary-note">{clientConfirmation}</p>
        </article>
      ))}
    </div>
  );
}

export function ReviewsRecognition({ reviews = [] }: { reviews?: Review[] }) {
  return (
    <div className="recognition-layout">
      <section className="recognition-panel" aria-labelledby="reviews-title">
        <p className="eyebrow">Customer reviews</p>
        <h3 id="reviews-title">Client-approved testimonials will appear here.</h3>
        {reviews.length ? (
          <div className="review-list">
            {reviews.map((review) => (
              <figure className="review" key={`${review.source}-${review.reviewer}-${review.date ?? ""}`}>
                <blockquote>{review.text}</blockquote>
                <figcaption>
                  {review.reviewer} · {review.source}{review.date ? ` · ${review.date}` : ""}
                  {review.href ? <> · <Link href={review.href}>Original review</Link></> : null}
                </figcaption>
              </figure>
            ))}
          </div>
        ) : (
          <div className="review-empty">
            <p>No customer quotation is displayed in this prototype.</p>
            <p className="temporary-note">Sample review — Client-approved testimonial required</p>
            <p className="temporary-note">Google Reviews profile URL required · {clientConfirmation}</p>
          </div>
        )}
      </section>
      <section className="recognition-panel" aria-labelledby="recognition-title">
        <p className="eyebrow">HomeStars recognition</p>
        <h3 id="recognition-title">Official award details and profile link pending.</h3>
        <p>The client has indicated HomeStars Best of Award recognition beginning in 2024. The exact award name, confirmed year or years, permitted badge, and official profile URL must be verified before publication.</p>
        <p className="temporary-note">{clientConfirmation}</p>
      </section>
    </div>
  );
}

export function WarrantySupport() {
  return (
    <aside className="warranty-panel" aria-labelledby="warranty-title">
      <div>
        <p className="eyebrow">Warranty &amp; support</p>
        <h3 id="warranty-title">{warrantyCopy.title}</h3>
      </div>
      <div>
        <p>{warrantyCopy.description}</p>
        <p className="temporary-note">{clientConfirmation}</p>
      </div>
    </aside>
  );
}
