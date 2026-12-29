// Shared public view types. Independent from the backend ORM models.
export type Service = {
  slug: string;
  title: string;
  shortDescription: string;
  overviewHeading?: string;
  description: string;
  includes: string[];
  capabilities: string[];
  scopeGroups?: { title: string; items: string[] }[];
  expectations?: string[];
  image?: string;
  imageAlt?: string;
  imageCaption?: string;
  primary?: boolean;
  seoTitle?: string;
  seoDescription?: string;
};

export type ProjectImageStage = "before" | "during" | "after" | "final";

export type ProjectGalleryLayout =
  | "before-during-after"
  | "before-after"
  | "final-only";

export type ProjectImage = {
  id?: string;
  label: string;
  alt?: string;
  url?: string;
  stage?: ProjectImageStage;
  order?: number;
  caption?: string;
  illustrative?: boolean;
  width?: number;
  height?: number;
};

export type Project = {
  id?: string | number;
  slug: string;
  title: string;
  serviceTitle: string;
  // Compatibility aliases derived from the selected service.
  category?: string;
  categorySlug?: string;
  serviceSlug: string;
  location?: string;
  summary: string;
  description: string;
  objectives?: string[];
  scope: string[];
  details?: string[];
  featured: boolean;
  status?: string;
  galleryLayout?: ProjectGalleryLayout;
  images?: ProjectImage[];
  coverImageId?: string;
  relatedServiceSlugs?: string[];
  relatedProjectSlugs?: string[];
  seoTitle?: string;
  seoDescription?: string;
  // Legacy CMS fields remain accepted until the Stage 4 contract is introduced.
  beforeImages?: ProjectImage[];
  duringImages?: ProjectImage[];
  afterImages?: ProjectImage[];
};

export type NormalizedProject = Omit<
  Project,
  "images" | "beforeImages" | "duringImages" | "afterImages" | "galleryLayout"
> & {
  category: string;
  categorySlug: string;
  images: ProjectImage[];
  beforeImages: ProjectImage[];
  duringImages: ProjectImage[];
  afterImages: ProjectImage[];
  galleryLayout: ProjectGalleryLayout;
};

export type SearchParams = Record<string, string | string[] | undefined>;
