import json
import pytest
from pydantic import ValidationError
from src.data.manifest_parser import ManifestParser

def load_fixture(name):
    with open(f"tests/fixtures/{name}", 'r', encoding='utf-8') as f:
        return json.load(f)

def test_parse_manuscript_complete():
    parser = ManifestParser()
    manifest_data = load_fixture("sample_manifest.json")
    
    metadata = parser.parse_manuscript(manifest_data)
    
    assert metadata.shelfmark == "Royal MS 10 E IV"
    assert "Decretals" in metadata.title
    assert metadata.date_min == 1335
    assert metadata.date_max == 1345
    assert metadata.date_certainty == "circa"
    assert metadata.origin_place == "Toulouse, France"
    assert len(metadata.folios) == 2
    assert metadata.folios[0].folio_number == "f. 1r"

def test_extract_date_range_formats():
    parser = ManifestParser()
    
    # Range
    assert parser.extract_date_range("1450-1475") == (1450, 1475, "range")
    
    # Circa
    assert parser.extract_date_range("c. 1340") == (1335, 1345, "circa")
    
    # Exact
    assert parser.extract_date_range("1400") == (1400, 1400, "exact")
    
    # Unknown
    assert parser.extract_date_range("Late 14th century") == (None, None, "unknown")

def test_extract_folios():
    parser = ManifestParser()
    manifest_data = load_fixture("sample_manifest.json")
    
    folios = parser.extract_folios(manifest_data)
    
    assert len(folios) == 2
    assert folios[0].image_url == "https://api.bl.uk/image/iiif/ark:/81055/vdc_100000000357.0x000002/full/full/0/default.jpg"
    assert folios[0].width == 1000

def test_missing_required_fields():
    parser = ManifestParser()
    # Pydantic validation check
    # Note: parse_manuscript itself doesn't crash but returns an object. 
    # Let's test ManuscriptMetadata directly for required fields if we had any.
    from src.data.manifest_parser import ManuscriptMetadata
    
    with pytest.raises(ValidationError):
        # Missing required 'shelfmark' or 'title'
        ManuscriptMetadata(shelfmark=None, title=None)
