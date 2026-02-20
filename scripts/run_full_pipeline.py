"""
Full End-to-End Pipeline — Phase 1 Proof of Work
Fetch → Parse → Geocode → Store → Download Images → Validate
"""
import sys
import os
import logging
sys.path.append(os.getcwd())
logging.basicConfig(level=logging.INFO, format="%(name)s - %(message)s")

from src.data.iiif_client import IIIFClient
from src.data.manifest_parser import ManifestParser
from src.data.geocoder import Geocoder
from src.data.storage import DatabaseManager
from src.data.image_downloader import ImageDownloader
from src.data.validator import DataValidator


# Wellcome Collection manuscripts (confirmed working, IIIF v3)
MANIFESTS = [
    "b18035723",
    "b28462889",
    "b29009194",
]

IMAGES_PER_MANUSCRIPT = 2


def main():
    print("=" * 55)
    print("  GSD PHASE 1 — END-TO-END PIPELINE TEST")
    print("=" * 55)

    # Fresh database for clean test
    db_path = "data/marginalia_e2e.db"
    if os.path.exists(db_path):
        os.remove(db_path)

    client = IIIFClient(base_url="https://iiif.wellcomecollection.org/presentation/", rate_limit_delay=0.5)
    parser = ManifestParser()
    geocoder = Geocoder()
    db = DatabaseManager(db_path)
    downloader = ImageDownloader(output_dir="data/images_e2e")
    validator = DataValidator()

    for i, mid in enumerate(MANIFESTS):
        print(f"\n── [{i+1}/{len(MANIFESTS)}] {mid} ──")

        # Step 1: Fetch
        print("  1. Fetch...", end=" ")
        raw = client.fetch_manifest(mid)
        print("OK")

        # Step 2: Parse
        print("  2. Parse...", end=" ")
        metadata = parser.parse_manuscript(raw)
        print(f"OK — {metadata.shelfmark[:40]}, {len(metadata.folios)} folios")

        # Step 3: Geocode
        print("  3. Geocode...", end=" ")
        lat, lon = None, None
        if metadata.origin_place:
            coords = geocoder.geocode(metadata.origin_place)
            if coords:
                lat, lon = coords
                print(f"OK — ({lat:.2f}, {lon:.2f})")
            else:
                print(f"No result for '{metadata.origin_place}'")
        else:
            print("N/A (no origin)")

        # Step 4: Store
        print("  4. Store...", end=" ")
        db.upsert_manuscript(mid, metadata, lat=lat, lon=lon)
        db.insert_folios(mid, metadata.folios)
        print("OK")

        # Step 5: Download images
        print(f"  5. Download (max {IMAGES_PER_MANUSCRIPT})...", end=" ")
        count = downloader.download_folios(mid, metadata.folios[:IMAGES_PER_MANUSCRIPT])
        print(f"OK — {count} new images")

    # Step 6: Validate
    print("\n── VALIDATION ──")
    report = validator.validate_all(db)
    validator.print_report(report)

    db.close()
    print("\n✅ Phase 1 pipeline test complete.")


if __name__ == "__main__":
    main()
