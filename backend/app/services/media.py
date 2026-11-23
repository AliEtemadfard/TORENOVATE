"""Validated, bounded image optimization for CMS-managed media."""

import io
import uuid
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError
from starlette.datastructures import Headers, UploadFile
from starlette.requests import Request
from starlette.responses import Response
from starlette_admin.storage import LocalStorage
from starlette_admin.storage.base import FileInfo

MAX_UPLOAD_BYTES = 12 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000
MAX_IMAGE_DIMENSION = 2_560
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
ALLOWED_MEDIA_FOLDERS = {"projects", "services", "pages"}
# Do not depend on OS MIME registrations; WebP is missing on some Windows hosts.
IMAGE_MEDIA_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


class ImageValidationError(ValueError):
    """A safe message that can be shown to a CMS user."""


async def optimize_image_upload(upload: UploadFile) -> tuple[bytes, int, int]:
    if upload.size is not None and upload.size > MAX_UPLOAD_BYTES:
        raise ImageValidationError("Image exceeds the 12 MB upload limit.")

    await upload.seek(0)
    content = await upload.read(MAX_UPLOAD_BYTES + 1)
    await upload.seek(0)
    if len(content) > MAX_UPLOAD_BYTES:
        raise ImageValidationError("Image exceeds the 12 MB upload limit.")

    try:
        with Image.open(io.BytesIO(content)) as source:
            source_format = (source.format or "").upper()
            if source_format not in ALLOWED_IMAGE_FORMATS:
                raise ImageValidationError("Only JPEG, PNG, and WebP images are accepted.")
            width, height = source.size
            if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
                raise ImageValidationError("Image dimensions exceed the 40 megapixel limit.")
            source.load()
            image = ImageOps.exif_transpose(source)
            image.thumbnail((MAX_IMAGE_DIMENSION, MAX_IMAGE_DIMENSION), Image.Resampling.LANCZOS)
            if "A" in image.getbands():
                image = image.convert("RGBA")
            else:
                image = image.convert("RGB")
            output = io.BytesIO()
            image.save(output, format="WEBP", quality=84, method=6)
            optimized = output.getvalue()
            return optimized, image.width, image.height
    except ImageValidationError:
        raise
    except (Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError):
        raise ImageValidationError("Upload is not a safe, supported image.") from None


class OptimizedImageStorage(LocalStorage):
    """Convert accepted uploads to uniquely named, metadata-free WebP files."""

    async def serve(self, request: Request, key: str) -> Response:
        response = await super().serve(request, key)
        content_type = IMAGE_MEDIA_TYPES.get(Path(key).suffix.lower())
        if content_type:
            response.headers["content-type"] = content_type
        return response

    async def save(self, upload: UploadFile, dest: str) -> FileInfo:
        folder = Path(dest.replace("\\", "/")).parts[0] if dest else ""
        if folder not in ALLOWED_MEDIA_FOLDERS:
            raise ImageValidationError("Invalid media destination.")

        content, width, height = await optimize_image_upload(upload)
        filename = f"{uuid.uuid4().hex}.webp"
        safe_dest = f"{folder}/{filename}"
        upload.file = io.BytesIO(content)
        upload.filename = filename
        upload.size = len(content)
        upload.headers = Headers({"content-type": "image/webp"})
        info = await super().save(upload, safe_dest)
        return FileInfo(
            filename=info.filename,
            content_type="image/webp",
            size=info.size,
            storage=info.storage,
            key=info.key,
            uploaded_at=info.uploaded_at,
            width=width,
            height=height,
        )


async def remove_stored_file(storage: LocalStorage, metadata: dict | None) -> None:
    if not isinstance(metadata, dict):
        return
    key = metadata.get("key")
    if isinstance(key, str) and key.startswith(("projects/", "services/")):
        await storage.delete(key)
