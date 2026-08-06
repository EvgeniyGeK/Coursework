import pytest
from SRC.geo_sky_client import GeoSkyClient
from SRC.aircraft import Aircraft

@pytest.fixture
def api_client():
    """Фикстура для создания чистого клиента API перед каждым тестом."""
    return GeoSkyClient()

@pytest.fixture
def fast_plane():
    """Фикстура быстрого самолета для тестов сравнения."""
    return Aircraft(callsign="A1", origin_country="France", velocity=300.0, altitude=10000.0)

@pytest.fixture
def slow_plane():
    """Фикстура медленного самолета для тестов сравнения."""
    return Aircraft(callsign="B2", origin_country="Switzerland", velocity=150.0, altitude=12000.0)

