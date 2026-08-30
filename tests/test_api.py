from unittest.mock import MagicMock, patch
from SRC.geo_sky_client import GeoSkyClient

import pytest
import requests

from SRC.Base_api import BaseAPIClient


def test_cannot_instantiate_base_abstract_class():
    """Проверяет, что нельзя создать экземпляр абстрактного класса BaseAPIClient."""
    with pytest.raises(TypeError):
        BaseAPIClient()


@patch("requests.get")
def test_connect_success(mock_get, api_client):
    """Тест успешного подключения к API (сервер возвращает статус 200)."""
    fake_response = MagicMock()
    fake_response.status_code = 200
    mock_get.return_value = fake_response

    assert api_client.connect() is True
    mock_get.assert_called_with(
        "https://openstreetmap.org", headers=api_client.headers, timeout=4
    )


@patch("requests.get")
def test_connect_failure(mock_get, api_client):
    """Тест сценария, когда сервер недоступен (выбрасывает ошибку сети)."""
    mock_get.side_effect = requests.RequestException("Сеть недоступна")
    assert api_client.connect() is False


@patch("requests.get")
def test_get_country_coordinates_success(mock_get, api_client):
    """Тест успешного получения координат страны от API Nominatim."""
    fake_response = MagicMock()
    fake_response.json.return_value = [{"boundingbox": ["45.8", "47.8", "5.9", "10.5"]}]
    mock_get.return_value = fake_response

    result = api_client.get_country_coordinates("Switzerland")
    assert result == {"lamin": 45.8, "lamax": 47.8, "lomin": 5.9, "lomax": 10.5}


@patch("requests.get")
def test_get_aircraft_info_success(mock_get, api_client):
    """Тест успешного получения и парсинга информации о самолетах от OpenSky."""
    fake_response = MagicMock()
    fake_response.json.return_value = {
        "states": [
            [
                "4b1813",
                "SWR134J ",
                "Switzerland",
                1704067200,
                1704067200,
                7.5,
                46.5,
                11500.0,
                False,
                250.0,
                0,
                None,
                None,
                None,
                None,
                False,
                0,
            ]
        ]
    }
    mock_get.return_value = fake_response

    fake_bbox = {"lamin": 45.0, "lamax": 48.0, "lomin": 5.0, "lomax": 10.0}
    aircrafts = api_client.get_aircraft_info(fake_bbox)

    assert len(aircrafts) == 1
    assert aircrafts[0]["callsign"] == "SWR134J"
    assert aircrafts[0]["origin_country"] == "Switzerland"


@patch("requests.get")
def test_get_aircraft_info_empty(mock_get, api_client):
    """Тест сценария, когда в указанной зоне нет самолетов (states: None)."""
    fake_response = MagicMock()
    fake_response.json.return_value = {"states": None}
    mock_get.return_value = fake_response

    fake_bbox = {"lamin": 45.0, "lamax": 48.0, "lomin": 5.0, "lomax": 10.0}
    aircrafts = api_client.get_aircraft_info(fake_bbox)
    assert aircrafts == []
