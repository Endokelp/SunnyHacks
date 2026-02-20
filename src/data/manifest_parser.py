import re
import logging
from typing import List, Optional, Tuple, Any, Dict
from pydantic import BaseModel, Field

# Configure logging
logger = logging.getLogger("ManifestParser")

class Coordinates(BaseModel):
    lat: float
    lon: float

class FolioMetadata(BaseModel):
    folio_number: str
    image_url: str
    width: Optional[int] = None
    height: Optional[int] = None

class ManuscriptMetadata(BaseModel):
    shelfmark: str
    title: str
    date_min: Optional[int] = None
    date_max: Optional[int] = None
    date_certainty: str = "unknown"  # exact, range, circa, unknown
    origin_place: Optional[str] = None
    origin_coords: Optional[Coordinates] = None
    language: Optional[str] = None
    folios: List[FolioMetadata] = []

class ManifestParser:
    """
    Parser to extract structured data from IIIF manifest JSON.
    """
    
    def parse_manuscript(self, manifest: Dict[str, Any]) -> ManuscriptMetadata:
        """
        Main entry point for parsing a manifest dictionary.
        """
        shelfmark = self.extract_shelfmark(manifest)
        
        # Extract metadata fields
        metadata_list = manifest.get("metadata", [])
        metadata_dict = self._flatten_metadata(metadata_list)
        
        # Prioritize metadata 'Title' field for the descriptive title
        title = metadata_dict.get("Title", metadata_dict.get("title", self._resolve_value(manifest.get("label", "Untitled Manuscript"))))
        
        # Date parsing
        date_str = metadata_dict.get("Date", metadata_dict.get("date", ""))
        d_min, d_max, certainty = self.extract_date_range(date_str)
        
        # Origin (Geocoding is placeholder for Phase 1.2)
        origin_str = metadata_dict.get("Origin", metadata_dict.get("Place of origin", ""))
        
        # Language
        lang = metadata_dict.get("Language", "")

        # Extract Folios
        folios = self.extract_folios(manifest)

        return ManuscriptMetadata(
            shelfmark=shelfmark,
            title=title,
            date_min=d_min,
            date_max=d_max,
            date_certainty=certainty,
            origin_place=origin_str,
            language=lang,
            folios=folios
        )

    def extract_shelfmark(self, manifest: Dict[str, Any]) -> str:
        """
        Extracts the shelfmark from label or metadata.
        """
        label = self._resolve_value(manifest.get("label", ""))
        return str(label)

    def extract_date_range(self, date_str: str) -> Tuple[Optional[int], Optional[int], str]:
        """
        Parses dates like '1450-1475', 'c. 1340', or '1400'.
        """
        if not date_str:
            return None, None, "unknown"

        date_str = str(date_str).strip()

        # Exact: 1400
        if re.fullmatch(r"(\d{4})", date_str):
            val = int(date_str)
            return val, val, "exact"

        # Range: 1450-1475
        range_match = re.search(r"(\d{4})\s*-\s*(\d{4})", date_str)
        if range_match:
            return int(range_match.group(1)), int(range_match.group(2)), "range"

        # Circa: c. 1340 or approx 1340
        circa_match = re.search(r"(?:c\.|circa|approx)\s*(\d{4})", date_str, re.I)
        if circa_match:
            val = int(circa_match.group(1))
            return val - 5, val + 5, "circa"

        return None, None, "unknown"

    def extract_folios(self, manifest: Dict[str, Any]) -> List[FolioMetadata]:
        """
        Extracts image URLs and folio IDs.
        Supports IIIF v2 (sequences/canvases) and v3 (items/body).
        """
        # Try v2 first
        folios = self._extract_folios_v2(manifest)
        if folios:
            return folios

        # Fall back to v3
        return self._extract_folios_v3(manifest)

    def _extract_folios_v2(self, manifest: Dict[str, Any]) -> List[FolioMetadata]:
        """IIIF Presentation API v2: sequences → canvases → images → resource"""
        folios = []
        sequences = manifest.get("sequences", [])
        for seq in sequences:
            canvases = seq.get("canvases", [])
            for canvas in canvases:
                label = canvas.get("label", "Unknown Folio")
                images = canvas.get("images", [])
                for img in images:
                    resource = img.get("resource", {})
                    image_url = resource.get("@id")
                    if image_url:
                        folios.append(FolioMetadata(
                            folio_number=self._resolve_value(label),
                            image_url=image_url,
                            width=resource.get("width"),
                            height=resource.get("height")
                        ))
        return folios

    def _extract_folios_v3(self, manifest: Dict[str, Any]) -> List[FolioMetadata]:
        """IIIF Presentation API v3: items → items → body"""
        folios = []
        items = manifest.get("items", [])
        for canvas in items:
            label = self._resolve_value(canvas.get("label", "Unknown Folio"))
            # v3 canvases have nested items (annotation pages)
            anno_pages = canvas.get("items", [])
            for anno_page in anno_pages:
                annotations = anno_page.get("items", [])
                for anno in annotations:
                    body = anno.get("body", {})
                    image_url = body.get("id", "")
                    if image_url:
                        folios.append(FolioMetadata(
                            folio_number=label,
                            image_url=image_url,
                            width=body.get("width"),
                            height=body.get("height")
                        ))
        return folios

    def _flatten_metadata(self, metadata_list: List[Dict[str, Any]]) -> Dict[str, str]:
        """
        Converts IIIF metadata list into a flat dictionary.
        Handles both simple strings and IIIF Language Maps.
        """
        flat = {}
        for item in metadata_list:
            label = self._resolve_value(item.get("label"))
            value = self._resolve_value(item.get("value"))
            if label:
                flat[label] = value
        return flat

    def _resolve_value(self, val: Any) -> str:
        """
        Resolves IIIF values which can be strings, lists of strings, 
        or language maps (dict with lang keys).
        """
        if val is None:
            return ""
        if isinstance(val, str):
            return val
        if isinstance(val, list):
            return str(val[0]) if val else ""
        if isinstance(val, dict):
            # Try to get English or the first available language
            langs = list(val.values())
            if "en" in val:
                return self._resolve_value(val["en"])
            return self._resolve_value(langs[0]) if langs else ""
        return str(val)
