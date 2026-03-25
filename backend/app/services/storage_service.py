from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import UploadFile


class StorageService:
    """Local storage for development; can be swapped with Firebase Storage."""

    def __init__(self, media_root: str = "media", base_url: str = "/media") -> None:
        self.media_root = Path(media_root)
        self.base_url = base_url.rstrip("/")
        self.media_root.mkdir(parents=True, exist_ok=True)

    async def save_listing_images(self, listing_id: str, files: list[UploadFile]) -> list[str]:
        if not files:
            return []

        listing_dir = self.media_root / "listings" / listing_id
        listing_dir.mkdir(parents=True, exist_ok=True)

        urls: list[str] = []
        for file in files:
            extension = Path(file.filename or "").suffix.lower() or ".jpg"
            safe_ext = extension if extension in {".jpg", ".jpeg", ".png", ".webp"} else ".jpg"
            file_name = f"{uuid.uuid4().hex}{safe_ext}"
            destination = listing_dir / file_name

            content = await file.read()
            with destination.open("wb") as stream:
                stream.write(content)
            await file.close()

            normalized = str(destination).replace("\\", "/")
            relative = normalized[normalized.find("media") :]
            urls.append(f"{self.base_url}/{relative.replace('media/', '')}")
        return urls

    async def delete_listing_images(self, urls: list[str]) -> None:
        for url in urls:
            relative = url.replace(f"{self.base_url}/", "")
            path = self.media_root / relative
            if path.exists():
                try:
                    path.unlink()
                except OSError:
                    continue
