"use client";

/* eslint-disable @next/next/no-img-element */
import { useCallback, useEffect, useId, useMemo, useRef, useState } from "react";

import { PlaceholderImage } from "@/components/ui";
import type { NormalizedProject, ProjectImage, ProjectImageStage } from "@/types/content";

const stageTitles: Record<ProjectImageStage, string> = {
  before: "Before",
  during: "During construction",
  after: "After",
  final: "Final project photography",
};

const layoutTitles = {
  "before-during-after": "Before / During / After",
  "before-after": "Before / After",
  "final-only": "Final photography only",
} as const;

type GallerySection = { stage: ProjectImageStage; title: string; images: ProjectImage[] };

function projectSections(project: NormalizedProject): GallerySection[] {
  const orderedStages: ProjectImageStage[] = ["before", "during", "after", "final"];
  return orderedStages
    .map((stage) => ({
      stage,
      title: stageTitles[stage],
      images: project.images.filter((image) => image.stage === stage),
    }))
    .filter((section) => section.images.length > 0);
}

export function ProjectGallery({ project }: { project: NormalizedProject }) {
  const sections = useMemo(() => projectSections(project), [project]);
  const viewableImages = useMemo(
    () => sections.flatMap((section) => section.images).filter((image) => image.url),
    [sections],
  );
  const [activeIndex, setActiveIndex] = useState<number | null>(null);
  const closeButtonRef = useRef<HTMLButtonElement>(null);
  const dialogRef = useRef<HTMLDivElement>(null);
  const previousFocusRef = useRef<HTMLElement | null>(null);
  const titleId = useId();
  const activeImage = activeIndex === null ? undefined : viewableImages[activeIndex];
  const isOpen = activeIndex !== null;

  const close = useCallback(() => setActiveIndex(null), []);
  const previous = useCallback(() => {
    setActiveIndex((index) => index === null ? null : (index - 1 + viewableImages.length) % viewableImages.length);
  }, [viewableImages.length]);
  const next = useCallback(() => {
    setActiveIndex((index) => index === null ? null : (index + 1) % viewableImages.length);
  }, [viewableImages.length]);

  useEffect(() => {
    if (!isOpen) return;
    previousFocusRef.current = document.activeElement as HTMLElement | null;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    closeButtonRef.current?.focus();

    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") close();
      if (event.key === "ArrowLeft" && viewableImages.length > 1) previous();
      if (event.key === "ArrowRight" && viewableImages.length > 1) next();
      if (event.key === "Tab" && dialogRef.current) {
        const focusable = Array.from(
          dialogRef.current.querySelectorAll<HTMLElement>("button:not([disabled])"),
        );
        const first = focusable[0];
        const last = focusable.at(-1);
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last?.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first?.focus();
        }
      }
    }

    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("keydown", onKeyDown);
      document.body.style.overflow = previousOverflow;
      previousFocusRef.current?.focus();
    };
  }, [isOpen, close, next, previous, viewableImages.length]);

  function open(image: ProjectImage) {
    const index = viewableImages.findIndex((candidate) => candidate.id === image.id);
    if (index >= 0) setActiveIndex(index);
  }

  if (!sections.length) {
    return (
      <div className="gallery-empty">
        <p>Approved project photography will be added here.</p>
      </div>
    );
  }

  return (
    <>
      <div className="gallery-intro">
        <p className="eyebrow">Gallery format: {layoutTitles[project.galleryLayout]}</p>
        {project.images.some((image) => image.illustrative) && (
          <p className="temporary-note">Illustrative gallery preview - actual TORENOVATE project photography required (Client confirmation required).</p>
        )}
      </div>
      <div className="project-gallery" data-gallery-layout={project.galleryLayout}>
        {sections.map((section) => (
          <section className="gallery-stage" key={section.stage} aria-labelledby={`${titleId}-${section.stage}`}>
            <div className="gallery-stage__heading">
              <p className="eyebrow">{section.images.length} {section.images.length === 1 ? "image" : "images"}</p>
              <h3 id={`${titleId}-${section.stage}`}>{section.title}</h3>
            </div>
            <div className={section.images.length === 1 ? "gallery-grid gallery-grid--single" : "gallery-grid"}>
              {section.images.map((image) => (
                <figure className="gallery-item" key={image.id ?? `${section.stage}-${image.label}`}>
                  {image.url ? (
                    <button className="gallery-item__open" type="button" onClick={() => open(image)} aria-label={`Enlarge ${image.alt ?? image.label}`}>
                      <img src={image.url} alt={image.alt ?? image.label} width={image.width} height={image.height} loading="lazy" decoding="async" />
                      <span aria-hidden="true">View larger</span>
                    </button>
                  ) : (
                    <PlaceholderImage label={image.label} tall />
                  )}
                  {image.caption && <figcaption>{image.caption}</figcaption>}
                </figure>
              ))}
            </div>
          </section>
        ))}
      </div>

      {activeImage?.url && activeIndex !== null && (
        <div className="lightbox" role="presentation" onMouseDown={(event) => event.target === event.currentTarget && close()}>
          <div className="lightbox__dialog" ref={dialogRef} role="dialog" aria-modal="true" aria-labelledby={`${titleId}-lightbox-title`}>
            <div className="lightbox__toolbar">
              <p id={`${titleId}-lightbox-title`}>{activeImage.label}</p>
              <button ref={closeButtonRef} type="button" onClick={close} aria-label="Close enlarged image">Close</button>
            </div>
            <div className="lightbox__image-wrap">
              <img src={activeImage.url} alt={activeImage.alt ?? activeImage.label} width={activeImage.width} height={activeImage.height} />
            </div>
            <div className="lightbox__footer">
              <p aria-live="polite">Image {activeIndex + 1} of {viewableImages.length}</p>
              {viewableImages.length > 1 && (
                <div className="lightbox__controls">
                  <button type="button" onClick={previous} aria-label="View previous image">Previous</button>
                  <button type="button" onClick={next} aria-label="View next image">Next</button>
                </div>
              )}
            </div>
            {activeImage.caption && <p className="lightbox__caption">{activeImage.caption}</p>}
          </div>
        </div>
      )}
    </>
  );
}
