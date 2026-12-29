import type {
  NormalizedProject,
  Project,
  ProjectGalleryLayout,
  ProjectImage,
  ProjectImageStage,
} from "@/types/content";

const stageRank: Record<ProjectImageStage, number> = {
  before: 0,
  during: 1,
  after: 2,
  final: 2,
};

function normalizeImage(
  image: ProjectImage,
  stage: ProjectImageStage,
  index: number,
): ProjectImage {
  return {
    ...image,
    label: image.label.replace(/^Illustrative\s+/i, ""),
    id: image.id ?? `${stage}-${index + 1}`,
    alt: (image.alt || image.label).replace(/^Illustrative\s+/i, ""),
    caption: /(?:actual|approved) TORENOVATE (?:project )?photography required/i.test(image.caption ?? "") ? "" : image.caption,
    stage: image.stage ?? stage,
    order: Number.isFinite(image.order) ? image.order : index,
    illustrative: image.illustrative ?? false,
  };
}

export function orderProjectImages(images: ProjectImage[]): ProjectImage[] {
  return images
    .map((image, index) => ({ image, index }))
    .sort((a, b) => {
      const stageDifference =
        stageRank[a.image.stage ?? "final"] - stageRank[b.image.stage ?? "final"];
      return stageDifference || (a.image.order ?? a.index) - (b.image.order ?? b.index) || a.index - b.index;
    })
    .map(({ image }) => image);
}

export function inferGalleryLayout(images: ProjectImage[]): ProjectGalleryLayout {
  const stages = new Set(images.map((image) => image.stage));
  if (stages.has("during")) return "before-during-after";
  if (stages.has("before") && (stages.has("after") || stages.has("final"))) return "before-after";
  return "final-only";
}

export function normalizeProject(
  project: Project,
  resolveImageUrl?: (url: string) => string,
): NormalizedProject {
  const unifiedImages = Array.isArray(project.images)
    ? project.images.map((image, index) => normalizeImage(image, image.stage ?? "final", index))
    : [
        ...(project.beforeImages ?? []).map((image, index) => normalizeImage(image, "before", index)),
        ...(project.duringImages ?? []).map((image, index) => normalizeImage(image, "during", index)),
        ...(project.afterImages ?? []).map((image, index) => normalizeImage(image, "after", index)),
      ];
  const images = orderProjectImages(unifiedImages).map((image) =>
    resolveImageUrl && image.url ? { ...image, url: resolveImageUrl(image.url) } : image,
  );

  return {
    ...project,
    category: project.serviceTitle,
    categorySlug: project.serviceSlug,
    images,
    beforeImages: images.filter((image) => image.stage === "before"),
    duringImages: images.filter((image) => image.stage === "during"),
    afterImages: images.filter((image) => image.stage === "after" || image.stage === "final"),
    galleryLayout: project.galleryLayout ?? inferGalleryLayout(images),
  };
}

export function normalizeProjects(
  projects: Project[],
  resolveImageUrl?: (url: string) => string,
): NormalizedProject[] {
  return projects.map((project) => normalizeProject(project, resolveImageUrl));
}

export function selectProjectCover(project: NormalizedProject): ProjectImage | undefined {
  const selected = project.coverImageId
    ? project.images.find((image) => image.id === project.coverImageId && image.url)
    : undefined;
  if (selected) return selected;

  return (
    project.images.find((image) => (image.stage === "final" || image.stage === "after") && image.url) ??
    project.images.find((image) => Boolean(image.url))
  );
}
