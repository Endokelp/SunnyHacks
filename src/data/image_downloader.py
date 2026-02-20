import os
import time
import logging
import requests
from typing import List, Optional
from src.data.manifest_parser import FolioMetadata

logger = logging.getLogger("ImageDownloader")


class ImageDownloader:
    """
    Downloads folio images from IIIF image servers.
    Supports resume (skip existing) and rate limiting.
    """

    def __init__(self, output_dir: str = "data/images", rate_limit: float = 0.5, max_width: int = 1024):
        self.output_dir = output_dir
        self.rate_limit = rate_limit
        self.max_width = max_width
        self.session = requests.Session()
        os.makedirs(output_dir, exist_ok=True)

    def download_folios(self, ark_id: str, folios: List[FolioMetadata]) -> int:
        """
        Download all folio images for a manuscript.
        Returns count of newly downloaded images.
        """
        ms_dir = os.path.join(self.output_dir, ark_id.replace("/", "_").replace(":", "_"))
        os.makedirs(ms_dir, exist_ok=True)

        downloaded = 0
        for i, folio in enumerate(folios):
            filename = f"{folio.folio_number.replace(' ', '_').replace('.', '')}.jpg"
            filepath = os.path.join(ms_dir, filename)

            # Resume support: skip if already exists
            if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                logger.debug(f"  Skip (exists): {filename}")
                continue

            # Build IIIF Image API URL for resized version
            image_url = self._build_resized_url(folio.image_url)

            try:
                time.sleep(self.rate_limit)
                response = self.session.get(image_url, timeout=30)
                response.raise_for_status()

                with open(filepath, "wb") as f:
                    f.write(response.content)

                downloaded += 1
                logger.info(f"  [{i+1}/{len(folios)}] Downloaded: {filename} ({len(response.content)} bytes)")

            except Exception as e:
                logger.warning(f"  [{i+1}/{len(folios)}] Failed: {filename} — {e}")

        return downloaded

    def _build_resized_url(self, original_url: str) -> str:
        """
        Convert a full IIIF image URL to request a max-width version.
        IIIF Image API pattern: {base}/{region}/{size}/{rotation}/{quality}.{format}
        We want: /full/{max_width},/0/default.jpg
        """
        # If it's already a full IIIF Image API URL, replace the size parameter
        if "/full/full/" in original_url:
            return original_url.replace("/full/full/", f"/full/{self.max_width},/")
        if "/full/max/" in original_url:
            return original_url.replace("/full/max/", f"/full/{self.max_width},/")

        # If it's just a plain image URL, return as-is
        return original_url
