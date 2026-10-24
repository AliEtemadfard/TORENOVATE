// Shared public view types. Independent from the backend ORM models.
export type Service = {
  slug: string;
  title: string;
  shortDescription: string;
  description: string;
  includes: string[];
  capabilities: string[];
  seoTitle?: string;
  seoDescription?: string;
};

export type ProjectImage = { label: string; url?: string };

export type Project = {
  slug: string;
  title: string;
  category: string;
  categorySlug: string;
  serviceSlug: string;
  location: string;
  summary: string;
  description: string;
  scope: string[];
  featured: boolean;
  seoTitle?: string;
  seoDescription?: string;
  beforeImages: ProjectImage[];
  duringImages: ProjectImage[];
  afterImages: ProjectImage[];
};

export type SearchParams = Record<string, string | string[] | undefined>;
