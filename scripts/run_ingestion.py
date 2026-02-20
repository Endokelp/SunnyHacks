"""
Integrated Ingestion Pipeline
Fetches IIIF manifests, parses metadata, geocodes origins, saves to SQLite.
"""
import sys
import os
sys.path.append(os.getcwd())

from src.data.iiif_client import IIIFClient
from src.data.manifest_parser import ManifestParser
from src.data.geocoder import Geocoder
from src.data.storage import DatabaseManager


# Wellcome Collection manuscript IDs (confirmed working in Plan 1.1)
WELLCOME_MANIFESTS = [
    "b18035723",
    "b28462889",
    "b29009194",
]


def main():
    print("="*50)
    print("  MEDIEVAL MARGINALIA — INGESTION PIPELINE")
    print("="*50)

    client = IIIFClient(
        base_url="https://iiif.wellcomecollection.org/presentation/",
        rate_limit_delay=0.5
    )
    parser = ManifestParser()
    geocoder = Geocoder()
    db = DatabaseManager("data/marginalia.db")

    for i, manifest_id in enumerate(WELLCOME_MANIFESTS):
        print(f"\n[{i+1}/{len(WELLCOME_MANIFESTS)}] Fetching: {manifest_id}")

        try:
            raw = client.fetch_manifest(manifest_id)
            metadata = parser.parse_manuscript(raw)

            # Geocode origin
            coords = None
            lat, lon = None, None
            if metadata.origin_place:
                coords = geocoder.geocode(metadata.origin_place)
                if coords:
                    lat, lon = coords

            # Save to DB
            db.upsert_manuscript(manifest_id, metadata, lat=lat, lon=lon)
            db.insert_folios(manifest_id, metadata.folios)

            print(f"  ✅ {metadata.shelfmark}")
            print(f"     Title: {metadata.title}")
            print(f"     Date:  {metadata.date_min}-{metadata.date_max} ({metadata.date_certainty})")
            print(f"     Place: {metadata.origin_place} → {coords}")
            print(f"     Folios: {len(metadata.folios)}")

        except Exception as e:
            print(f"  ❌ Error: {e}")

    # Summary
    print("\n" + "="*50)
    print("  INGESTION COMPLETE")
    print("="*50)
    print(f"  Manuscripts: {db.count_manuscripts()}")
    print(f"  Folios:      {db.count_folios()}")
    print(f"  Geocache:    {geocoder.cache_size()} places resolved")
    print("="*50)

    # Quick DB dump
    print("\n📋 Database Contents:")
    for ms in db.get_all_manuscripts():
        print(f"  [{ms['ark_id']}] {ms['shelfmark']} | lat={ms['lat']}, lon={ms['lon']}")

    db.close()


if __name__ == "__main__":
    main()
