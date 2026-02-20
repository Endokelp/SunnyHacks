import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from src.api.dependencies import get_db
from src.data.storage import DatabaseManager
import os

# Use a test database for verification
TEST_DB = "data/marginalia_test_api.db"

@pytest.fixture(scope="module")
def test_db():
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    db = DatabaseManager(TEST_DB)
    
    # Add some dummy data
    from src.data.manifest_parser import ManuscriptMetadata, FolioMetadata
    
    ms = ManuscriptMetadata(
        shelfmark="Test MS 1",
        title="Medieval Doodles",
        date_min=1350,
        date_max=1400,
        origin_place="Paris, France",
        language="Latin"
    )
    db.upsert_manuscript("ark:/123/test1", ms, lat=48.8566, lon=2.3522)
    
    folio_id = 1
    db.insert_folios("ark:/123/test1", [
        FolioMetadata(folio_number="f.1r", image_url="http://example.com/1r", width=1000, height=1000)
    ])
    
    # Insert marginalia
    mid = db.insert_marginalia(folio_id, 100, 100, 50, 50, confidence=0.9, crop_path="crops/test.jpg")
    db.insert_label(mid, "dragon", confidence=0.85)
    
    yield db
    db.close()
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

@pytest.fixture(scope="module")
def client(test_db):
    app.dependency_overrides[get_db] = lambda: test_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Medieval Marginalia Explorer API" in response.json()["message"]

def test_stats(client):
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["manuscripts"] == 1
    assert data["marginalia"] == 1

def test_list_marginalia(client):
    response = client.get("/api/v1/marginalia")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["motif_type"] == "dragon"
    assert data[0]["ms_id"] == "ark:/123/test1"

def test_timeline(client):
    response = client.get("/api/v1/analytics/timeline")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["century"] == 1300
    assert data[0]["count"] == 1

def test_geographic(client):
    response = client.get("/api/v1/analytics/geographic")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["origin_place"] == "Paris, France"
    assert data[0]["lat"] == 48.8566
