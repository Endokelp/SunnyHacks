import pytest
from src.data.storage import DatabaseManager
from src.data.manifest_parser import ManuscriptMetadata, FolioMetadata


def test_upsert_and_retrieve_manuscript():
    db = DatabaseManager(":memory:")

    metadata = ManuscriptMetadata(
        shelfmark="Royal MS 10 E IV",
        title="Smithfield Decretals",
        date_min=1335,
        date_max=1345,
        date_certainty="circa",
        origin_place="Toulouse, France",
        language="Latin",
        folios=[]
    )

    db.upsert_manuscript("ark:/test/001", metadata, lat=43.60, lon=1.44)

    result = db.get_manuscript("ark:/test/001")
    assert result is not None
    assert result["shelfmark"] == "Royal MS 10 E IV"
    assert result["lat"] == 43.60
    assert result["lon"] == 1.44
    assert db.count_manuscripts() == 1

    db.close()


def test_insert_and_retrieve_folios():
    db = DatabaseManager(":memory:")

    metadata = ManuscriptMetadata(
        shelfmark="Test MS",
        title="Test",
        folios=[]
    )
    db.upsert_manuscript("ark:/test/002", metadata)

    folios = [
        FolioMetadata(folio_number="f. 1r", image_url="https://example.com/1r.jpg", width=1000, height=1500),
        FolioMetadata(folio_number="f. 1v", image_url="https://example.com/1v.jpg", width=1000, height=1500),
    ]
    db.insert_folios("ark:/test/002", folios)

    result = db.get_folios("ark:/test/002")
    assert len(result) == 2
    assert result[0]["folio_number"] == "f. 1r"
    assert db.count_folios() == 2

    db.close()


def test_upsert_is_idempotent():
    db = DatabaseManager(":memory:")

    metadata = ManuscriptMetadata(shelfmark="MS A", title="First")
    db.upsert_manuscript("ark:/test/003", metadata)

    metadata_updated = ManuscriptMetadata(shelfmark="MS A", title="Updated Title")
    db.upsert_manuscript("ark:/test/003", metadata_updated)

    assert db.count_manuscripts() == 1
    result = db.get_manuscript("ark:/test/003")
    assert result["title"] == "Updated Title"

    db.close()
