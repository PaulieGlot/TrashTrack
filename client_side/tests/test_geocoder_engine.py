import pytest
from unittest.mock import MagicMock, patch
from client_side.utils.geocoder_engine import GeocoderEngine

@pytest.fixture
def engine():
    """mocked GeocoderEngine"""
    return GeocoderEngine()


# testing geocoder logic
def test_get_user_lat_long_success(monkeypatch, engine):
    """ensure the method returns a lat-long pair when it has one"""
    mock_response = MagicMock()
    mock_response.latlng = [41.8781, -87.6298]
    monkeypatch.setattr("client_side.utils.geocoder_engine.geocoder.ip", lambda ip_addr: mock_response)
    
    result = engine.get_user_lat_long()
    assert result == (41.8781, -87.6298)

def test_get_user_lat_long_failure(monkeypatch, engine):
    """ensure the method returns None if geolocation is unavailable"""
    mock_response = MagicMock()
    mock_response.latlng = None
    monkeypatch.setattr("client_side.utils.geocoder_engine.geocoder.ip", lambda ip_addr: mock_response)
    
    result = engine.get_user_lat_long()
    assert result is None

