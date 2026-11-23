import Link from "next/link";

import { clientConfirmation, trustSignals, warrantyCopy } from "@/lib/trust";
import { safeContentLink } from "@/lib/links";
import type { ManagedAward, ManagedCredibility, ManagedProfileLinks, ManagedReview, ManagedWarranty } from "@/lib/content";

export type Review = {
  reviewer: string;
  text: string;
  source: string;
  rating?: number;
  date?: string;
  href?: string;
};

export function TrustSignals({ signals }: { signals?: ManagedCredibility[] }) {
  const items = signals?.length
    ? signals.map((signal) => ({ title: signal.title, description: signal.text }))
    : trustSignals;
  return (
    <div className="trust-grid">
      {items.map((signal, index) => (
        <article className="trust-item" key={signal.title}>
          <span className="feature-number">{String(index + 1).padStart(2, "0")}</span>
          <h3>{signal.title}</h3>
          <p>{signal.description}</p>
          {!signals?.length && <p className="temporary-note">{clientConfirmation}</p>}
        </article>
      ))}
    </div>
  );
}

export function ReviewsRecognition({
  reviews = [],
  awards = [],
  profiles,
}: {
  reviews?: Review[] | ManagedReview[];
  awards?: ManagedAward[];
  profiles?: ManagedProfileLinks;
}) {
  const publishedReviews = reviews.filter((review) => "approved" in review && review.approved === true);
  const award = awards[0];
  const profileLinks = {
    googleReviews: safeContentLink(profiles?.googleReviews),
    homeStars: safeContentLink(profiles?.homeStars),
  };
  return (
    <div className={award ? "recognition-layout" : "recognition-layout recognition-layout--single"}>
      <section className="recognition-panel" aria-labelledby="reviews-title">
        <p className="eyebrow">Customer reviews</p>
        <h3 id="reviews-title">Verified customer feedback.</h3>
        <div className="review-list">
          {publishedReviews.map((review, index) => (
            <figure className="review" key={`${review.source}-${review.reviewer}-${index}`}>
              {review.rating && Number.isInteger(review.rating) && review.rating >= 1 && review.rating <= 5 ? <p className="review__rating" aria-label={`${review.rating} out of 5 stars`}>{"★".repeat(review.rating)}</p> : null}
              <blockquote>{review.text}</blockquote>
              <figcaption>
                {review.reviewer} · {review.source}{review.date ? ` · ${review.date}` : ""}
                {safeContentLink(review.href) ? <> · <Link href={safeContentLink(review.href)!} target="_blank" rel="noopener noreferrer" aria-label={`Read ${review.reviewer}'s review on ${review.source} (opens in a new tab)`}>Original review</Link></> : null}
              </figcaption>
            </figure>
          ))}
        </div>
        {!publishedReviews.length && <p className="reviews-empty">Approved customer reviews will appear here when available.</p>}
        <div className="profile-links" aria-label="External review profiles">
          {profileLinks.googleReviews && <Link href={profileLinks.googleReviews} target="_blank" rel="noopener noreferrer" aria-label="View TORENOVATE on Google Reviews (opens in a new tab)">Google Reviews</Link>}
          {profileLinks.homeStars && <Link href={profileLinks.homeStars} target="_blank" rel="noopener noreferrer" aria-label="View TORENOVATE on HomeStars (opens in a new tab)">HomeStars profile</Link>}
        </div>
      </section>
      {award ? (
        <section className="recognition-panel" aria-labelledby="recognition-title">
          <p className="eyebrow">HomeStars recognition</p>
          <h3 id="recognition-title">{award.title}</h3>
          <p>{award.text}</p>
          {award.href ? (
            <p><Link href={award.href} target="_blank" rel="noopener noreferrer">Official award information</Link></p>
          ) : null}
        </section>
      ) : null}
    </div>
  );
}

export function WarrantySupport({ warranty }: { warranty?: ManagedWarranty }) {
  return (
    <aside className="warranty-panel" aria-labelledby="warranty-title">
      <div>
        <p className="eyebrow">Warranty &amp; support</p>
        <h3 id="warranty-title">{warranty?.title || warrantyCopy.title}</h3>
      </div>
      <div>
        <p>{warranty?.text || warrantyCopy.description}</p>
      </div>
    </aside>
  );
}
