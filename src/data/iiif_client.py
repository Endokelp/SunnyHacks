import requests
import time
import logging
from typing import Dict, List, Optional, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("IIIFClient")

class IIIFClient:
    """
    client to fetch and parse IIIF manifests from British Library API.
    """
    def __init__(
        self, 
        base_url: str = "https://api.bl.uk/metadata/iiif/", 
        timeout: int = 30, 
        rate_limit_delay: float = 1.0
    ):
        self.base_url = base_url.rstrip('/') + '/'
        self.timeout = timeout
        self.rate_limit_delay = rate_limit_delay
        self.session = requests.Session()

    def fetch_manifest(self, manifest_id: str) -> Dict[str, Any]:
        """
        Fetches a single IIIF manifest by its ID.
        """
        url = f"{self.base_url}{manifest_id}"
        if manifest_id.startswith("http"):
            url = manifest_id

        logger.info(f"Fetching manifest: {manifest_id}")
        
        try:
            response = self._make_request(url)
            return response.json()
        except Exception as e:
            logger.error(f"Failed to fetch manifest {manifest_id}: {str(e)}")
            raise

    def fetch_collection(self, collection_id: str) -> List[Dict[str, Any]]:
        """
        Fetches a IIIF collection and returns a list of its members/manifests.
        Note: Simplified for initial implementation.
        """
        url = f"{self.base_url}{collection_id}"
        if collection_id.startswith("http"):
            url = collection_id

        logger.info(f"Fetching collection: {collection_id}")
        
        try:
            response = self._make_request(url)
            data = response.json()
            # IIIF collections usually have 'manifests' or 'members'
            return data.get('manifests', data.get('members', []))
        except Exception as e:
            logger.error(f"Failed to fetch collection {collection_id}: {str(e)}")
            raise

    def _make_request(self, url: str, retries: int = 3) -> requests.Response:
        """
        Internal helper for making requests with rate limiting and retry logic.
        """
        for attempt in range(retries):
            try:
                # Basic rate limiting
                time.sleep(self.rate_limit_delay)
                
                response = self.session.get(url, timeout=self.timeout)
                
                # Handle Rate Limiting (429)
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 5))
                    logger.warning(f"Rate limited (429). Retrying after {retry_after}s...")
                    time.sleep(retry_after)
                    continue
                
                # Check for other errors
                response.raise_for_status()
                return response
                
            except requests.exceptions.HTTPError as e:
                if response.status_code == 404:
                    logger.error(f"Resource not found (404): {url}")
                if attempt == retries - 1:
                    raise
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request attempt {attempt + 1} failed: {str(e)}")
                if attempt == retries - 1:
                    raise
                time.sleep(2 ** attempt)  # Exponential backoff
        
        raise Exception(f"Max retries exceeded for {url}")

if __name__ == "__main__":
    # Quick sanity check for manual run
    client = IIIFClient()
    print("IIIFClient initialized.")
