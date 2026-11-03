import type { Project, ProjectImage, ProjectImageStage } from "@/types/content";

const provisionalLocation = "Toronto & GTA (Client confirmation required)";
const galleryNotice =
  "Illustrative gallery preview - actual TORENOVATE project photography required (Client confirmation required).";

function placeholder(id: string, label: string, stage: ProjectImageStage, order: number): ProjectImage {
  return { id, label, alt: label, stage, order, caption: galleryNotice, illustrative: true };
}

function illustrative(
  id: string,
  label: string,
  stage: ProjectImageStage,
  order: number,
  url: string,
): ProjectImage {
  return { id, label, alt: label, stage, order, url, caption: galleryNotice, illustrative: true };
}

export const projects: Project[] = [
  {
    slug: "willowdale-full-home-refresh",
    title: "Whole-Home Coordination Preview",
    category: "General Contracting",
    categorySlug: "general-contracting",
    serviceSlug: "general-contracting",
    location: provisionalLocation,
    summary: "A layout demonstration for a project documented before, during, and after construction.",
    description: "This illustrative case-study configuration demonstrates how a coordinated residential scope can be explained when photography is available across all three project stages.",
    objectives: ["Show the connected scope clearly", "Demonstrate construction-stage documentation"],
    scope: ["Planning", "Construction coordination", "Trade sequencing", "Finishing details"],
    featured: true,
    status: "Illustrative example",
    galleryLayout: "before-during-after",
    coverImageId: "whole-home-after",
    images: [
      placeholder("whole-home-before", "Before - neutral layout placeholder", "before", 10),
      placeholder("whole-home-during", "During construction - neutral layout placeholder", "during", 20),
      illustrative("whole-home-after", "Illustrative completed residential interior", "after", 30, "/images/illustrative-general-contracting.png"),
    ],
  },
  {
    slug: "modern-basement-richmond-hill",
    title: "Basement Renovation Preview",
    category: "Basement Renovations",
    categorySlug: "basement-renovation",
    serviceSlug: "basement-renovation",
    location: provisionalLocation,
    summary: "A before-and-after case-study layout for a project without construction-progress photography.",
    description: "This illustrative configuration shows how a basement project can remain complete and credible when only before and completed-work photography is available.",
    objectives: ["Present the transformation without an empty progress section", "Keep the final result visually prominent"],
    scope: ["Existing-condition review", "Framing and insulation", "Drywall and flooring", "Finishing work"],
    featured: true,
    status: "Illustrative example",
    galleryLayout: "before-after",
    coverImageId: "basement-after",
    images: [
      placeholder("basement-before", "Before - neutral layout placeholder", "before", 10),
      illustrative("basement-after", "Illustrative completed basement interior", "after", 20, "/images/illustrative-basement.png"),
    ],
  },
  {
    slug: "calm-ensuite-markham",
    title: "Ensuite Final Photography Preview",
    category: "Bathroom Renovations",
    categorySlug: "bathroom-renovation",
    serviceSlug: "bathroom-renovation",
    location: provisionalLocation,
    summary: "A polished final-only project presentation for cases without earlier-stage photographs.",
    description: "This illustrative configuration demonstrates that a project with only completed-work photography can still support a useful, premium case study.",
    objectives: ["Prioritize craftsmanship details", "Keep the final-only gallery intentional"],
    scope: ["Waterproofing", "Tile coordination", "Fixture installation", "Finishing details"],
    featured: true,
    status: "Illustrative example",
    galleryLayout: "final-only",
    coverImageId: "ensuite-final",
    images: [
      illustrative("ensuite-final", "Illustrative completed ensuite interior", "final", 10, "/images/illustrative-ensuite.png"),
    ],
  },
  {
    slug: "family-kitchen-north-york",
    title: "Kitchen Final Photography Preview",
    category: "Kitchen Renovations",
    categorySlug: "kitchen-renovation",
    serviceSlug: "kitchen-renovation",
    location: provisionalLocation,
    summary: "An illustrative final-only kitchen case-study configuration for design review.",
    description: "This fixture demonstrates a concise case study supported by a single final illustrative image and a clear scope summary.",
    scope: ["Cabinetry coordination", "Surfaces", "Lighting coordination", "Finish carpentry"],
    featured: false,
    status: "Illustrative example",
    galleryLayout: "final-only",
    coverImageId: "kitchen-final",
    images: [
      illustrative("kitchen-final", "Illustrative completed kitchen interior", "final", 10, "/images/illustrative-kitchen.png"),
    ],
  },
  {
    slug: "bright-main-floor-vaughan",
    title: "Main-Floor Coordination Preview",
    category: "General Contracting",
    categorySlug: "general-contracting",
    serviceSlug: "general-contracting",
    summary: "A metadata-light example that verifies optional project details can be omitted safely.",
    description: "This illustrative fixture intentionally omits location, objectives, and status to verify that the case-study layout only displays meaningful information.",
    scope: ["Connected-space planning", "Trade coordination", "Flooring", "Finishing"],
    featured: false,
    galleryLayout: "final-only",
    coverImageId: "missing-configured-cover",
    images: [
      illustrative("main-floor-fallback", "Illustrative completed main-floor interior", "final", 10, "/images/hero-illustrative-kitchen.png"),
    ],
  },
  {
    slug: "cedar-deck-aurora",
    title: "Deck & Exterior Preview",
    category: "Decks & Exterior",
    categorySlug: "exterior-decks",
    serviceSlug: "exterior-decks",
    location: provisionalLocation,
    summary: "An image-free project record that verifies the approved-photography fallback state.",
    description: "This fixture intentionally contains no images so missing photography remains usable without broken media or empty gallery sections.",
    scope: ["Site preparation", "Deck framing", "Decking", "Railings and final details"],
    featured: false,
    status: "Illustrative example",
    galleryLayout: "final-only",
    coverImageId: "missing-deck-cover",
    images: [],
  },
];
