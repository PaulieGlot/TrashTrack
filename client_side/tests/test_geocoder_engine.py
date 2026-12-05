import pytest
import requests
from unittest.mock import MagicMock, patch
from client_side.utils.geocoder_engine import GeocoderEngine
from typing import Any

@pytest.fixture
def engine():
    """mocked GeocoderEngine"""
    return GeocoderEngine()


def test_get_user_lat_long_success_with_token(monkeypatch, engine: GeocoderEngine):
    """
    ensure method parses 'loc' string and appends API token when present.

    args: monkeypatch, engine
    """
    monkeypatch.setenv("IPINFO_TOKEN", "test_token_123")

    mock_response = MagicMock()
    mock_response.json.return_value = {"loc": "41.8781,-87.6298"}

    with patch("client_side.utils.geocoder_engine.requests.get", return_value=mock_response) as mock_get:
        result = engine.get_user_lat_long()

        assert result == (41.8781, -87.6298)
        mock_get.assert_called_once_with("https://ipinfo.io/json?token=test_token_123", timeout=10)
        mock_response.raise_for_status.assert_called_once()


def test_get_user_lat_long_success_without_token(monkeypatch, engine: GeocoderEngine):
    """
    ensure method calls base URL when IPINFO_TOKEN is not set.

    args: monkeypatch, engine
    """
    monkeypatch.delenv("IPINFO_TOKEN", raising=False)

    mock_response = MagicMock()
    mock_response.json.return_value = {"loc": "41.8781,-87.6298"}

    with patch("client_side.utils.geocoder_engine.requests.get", return_value=mock_response) as mock_get:
        result = engine.get_user_lat_long()

        assert result == (41.8781, -87.6298)
        mock_get.assert_called_once_with("https://ipinfo.io/json", timeout=10)


def test_get_user_lat_long_missing_loc(monkeypatch, engine: GeocoderEngine):
    """
    ensure method returns None if 'loc' is missing or empty in JSON response.

    args: monkeypatch, engine
    """
    monkeypatch.delenv("IPINFO_TOKEN", raising=False)

    mock_response = MagicMock()
    mock_response.json.return_value = {"city": "Chicago"}

    with patch("client_side.utils.geocoder_engine.requests.get", return_value=mock_response):
        result = engine.get_user_lat_long()
        assert result is None


def test_get_user_lat_long_request_exception(monkeypatch, engine: GeocoderEngine):
    """ensure method returns None when network or HTTP error occurs"""
    monkeypatch.delenv("IPINFO_TOKEN", raising=False)

    with patch(
        "client_side.utils.geocoder_engine.requests.get",
        side_effect=requests.RequestException("Connection timed out"),
    ):
        result = engine.get_user_lat_long()
        assert result is None


def test_get_user_lat_long_http_status_error(monkeypatch, engine: GeocoderEngine):
    """
    ensure method returns None when raise_for_status raises HTTPError

    args: monkeypatch, engine
    """
    monkeypatch.delenv("IPINFO_TOKEN", raising=False)

    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = requests.HTTPError("429 Too Many Requests")

    with patch("client_side.utils.geocoder_engine.requests.get", return_value=mock_response):
        result = engine.get_user_lat_long()
        assert result is None


@pytest.mark.parametrize("bad_loc", ["41.8781", "not_a_float,-87.6298", "41.8781,-87.6298,100"])
def test_get_user_lat_long_malformed_loc(monkeypatch, engine: GeocoderEngine, bad_loc: Any):
    """
    ensure method returns None if 'loc' cannot be unpacked into two floats

    args: monkeypatch, engine, bad_loc
    """
    monkeypatch.delenv("IPINFO_TOKEN", raising=False)

    mock_response = MagicMock()
    mock_response.json.return_value = {"loc": bad_loc}

    with patch("client_side.utils.geocoder_engine.requests.get", return_value=mock_response):
        result = engine.get_user_lat_long()
        assert result is None
