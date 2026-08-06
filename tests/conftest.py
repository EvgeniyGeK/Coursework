import os

import pytest

from SRC.aircraft import Aircraft
from SRC.geo_sky_client import GeoSkyClient
from SRC.json_storage import JSONStorage


@pytest.fixture
def api_client():
    """Фикстура для создания чистого клиента API перед каждым тестом."""
    return GeoSkyClient()


@pytest.fixture
def fast_plane():
    """Фикстура быстрого самолета для тестов сравнения."""
    return Aircraft(
        callsign="A1", origin_country="France", velocity=300.0, altitude=15000.0
    )


@pytest.fixture
def slow_plane():
    """Фикстура медленного самолета для тестов сравнения."""
    return Aircraft(
        callsign="B2", origin_country="Switzerland", velocity=150.0, altitude=12000.0
    )


@pytest.fixture
def test_storage(tmp_path):
    """Фикстура для создания временного JSON-хранилища."""
    # Создаем путь к временному файлу в изолированной папке
    file_path = tmp_path / "test_aircrafts.json"
    storage = JSONStorage(file_path=str(file_path))
    return storage
