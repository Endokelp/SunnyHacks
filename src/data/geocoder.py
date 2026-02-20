import time
import logging
from typing import Optional, Tuple, Dict
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError

logger = logging.getLogger("Geocoder")


class Geocoder:
    """
    Geocodes place name strings to (lat, lon) with local caching.
    Uses Nominatim (OpenStreetMap) — enforces 1s delay per policy.
    """

    def __init__(self, user_agent: str = "medieval-marginalia-explorer/1.0"):
        self._geolocator = Nominatim(user_agent=user_agent, timeout=10)
        self._cache: Dict[str, Optional[Tuple[float, float]]] = {}

    def geocode(self, place_name: str) -> Optional[Tuple[float, float]]:
        """
        Returns (lat, lon) for a place name string, or None if unresolvable.
        Results are cached locally to prevent redundant API calls.
        """
        if not place_name or not place_name.strip():
            return None

        key = place_name.strip().lower()

        # Cache hit
        if key in self._cache:
            logger.debug(f"Cache hit: {place_name}")
            return self._cache[key]

        # Cache miss — call Nominatim
        logger.info(f"Geocoding: {place_name}")
        time.sleep(1.0)  # Nominatim usage policy

        try:
            location = self._geolocator.geocode(place_name)
            if location:
                coords = (location.latitude, location.longitude)
                self._cache[key] = coords
                logger.info(f"  → {coords}")
                return coords
            else:
                self._cache[key] = None
                logger.warning(f"  → No result for '{place_name}'")
                return None
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.error(f"Geocoding error for '{place_name}': {e}")
            self._cache[key] = None
            return None

    def cache_size(self) -> int:
        return len(self._cache)
