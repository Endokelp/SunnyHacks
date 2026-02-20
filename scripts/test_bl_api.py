import sys
import os
# Add root to path
sys.path.append(os.getcwd())

from src.data.iiif_client import IIIFClient
from src.data.manifest_parser import ManifestParser

def main():
    # Pivot: Using Wellcome Collection as BL is currently behind WAF/Offline
    client = IIIFClient(base_url="https://iiif.wellcomecollection.org/presentation/")
    parser = ManifestParser()
    
    # Wellcome Manuscript (A medieval medical recipe book)
    ark_id = "b18035723"
    
    print(f"Connecting to British Library API...")
    try:
        manifest = client.fetch_manifest(ark_id)
        metadata = parser.parse_manuscript(manifest)
        
        print("\n" + "="*30)
        print("MANUSCRIPT DATA RETRIEVED")
        print("="*30)
        print(f"Shelfmark: {metadata.shelfmark}")
        print(f"Title:     {metadata.title}")
        print(f"Date:      {metadata.date_min} to {metadata.date_max} ({metadata.date_certainty})")
        print(f"Place:     {metadata.origin_place}")
        print(f"Language:  {metadata.language}")
        print(f"Folios:    {len(metadata.folios)}")
        print("="*30)
        
        if len(metadata.folios) > 0:
            print(f"Sample Folio [0]: {metadata.folios[0].folio_number}")
            print(f"Image URL: {metadata.folios[0].image_url[:100]}...")
            
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    main()
