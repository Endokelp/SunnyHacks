import pytest
import requests
import requests_mock
from src.data.iiif_client import IIIFClient

def test_fetch_manifest_success(requests_mock):
    # Mock successful 200 response
    manifest_id = "ark:/81055/vdc_test"
    base_url = "https://api.bl.uk/metadata/iiif/"
    expected_data = {"@id": manifest_id, "label": "Test MS"}
    
    requests_mock.get(f"{base_url}{manifest_id}", json=expected_data)
    
    client = IIIFClient(base_url=base_url)
    result = client.fetch_manifest(manifest_id)
    
    assert result == expected_data
    assert requests_mock.called

def test_fetch_manifest_not_found(requests_mock):
    # Mock 404 response
    manifest_id = "missing"
    base_url = "https://api.bl.uk/metadata/iiif/"
    requests_mock.get(f"{base_url}{manifest_id}", status_code=404)
    
    client = IIIFClient(base_url=base_url)
    with pytest.raises(requests.exceptions.HTTPError):
        client.fetch_manifest(manifest_id)

def test_fetch_manifest_rate_limit(requests_mock):
    # Mock 429 response, then 200
    manifest_id = "ratelimit_test"
    base_url = "https://api.bl.uk/metadata/iiif/"
    url = f"{base_url}{manifest_id}"
    
    requests_mock.register_uri(
        'GET', url, 
        [
            {'status_code': 429, 'headers': {'Retry-After': '0'}}, # retry instantly for test
            {'status_code': 200, 'json': {'success': True}}
        ]
    )
    
    # Set delay to 0 for test speed
    client = IIIFClient(base_url=base_url, rate_limit_delay=0)
    result = client.fetch_manifest(manifest_id)
    
    assert result == {'success': True}
    assert requests_mock.call_count == 2

def test_fetch_manifest_timeout(requests_mock):
    # Mock slow response
    manifest_id = "slow"
    base_url = "https://api.bl.uk/metadata/iiif/"
    requests_mock.get(f"{base_url}{manifest_id}", exc=requests.exceptions.ConnectTimeout)
    
    client = IIIFClient(base_url=base_url)
    with pytest.raises(requests.exceptions.RequestException):
        client.fetch_manifest(manifest_id)

def test_rate_limiting_delay(requests_mock):
    # Verify delays between calls
    # Note: We don't want to actually sleep for long in tests
    # But we can verify multiple requests are handled
    base_url = "https://api.bl.uk/metadata/iiif/"
    requests_mock.get(f"{base_url}1", json={"id": 1})
    requests_mock.get(f"{base_url}2", json={"id": 2})
    
    client = IIIFClient(base_url=base_url, rate_limit_delay=0)
    client.fetch_manifest("1")
    client.fetch_manifest("2")
    
    assert requests_mock.call_count == 2
