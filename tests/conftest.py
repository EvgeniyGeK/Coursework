import psycopg2
import pytest

from SRC.geo_sky_client import GeoSkyClient
from SRC.aircraft import Aircraft
from SRC.bd_table import init_database
from SRC.db_manager import DBManager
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


TEST_DB_CONFIG = {
    "host": "localhost",
    "database": "opensky_db",
    "user": "postgres",
    "password": "Doom707",
    "port": 5432,
}


@pytest.fixture(scope="session")
def db_config():
    """Фикстура, которая просто отдает словарь с настройками БД всем тестам."""
    return TEST_DB_CONFIG


@pytest.fixture(scope="function")
def db_connection(db_config):
    """Фикстура для автоматического закрытия соединений
    и очистки таблиц после каждого теста."""
    conn = psycopg2.connect(**db_config)
    yield conn

    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS aircrafts CASCADE;")
        cur.execute("DROP TABLE IF EXISTS countries CASCADE;")
    conn.commit()
    conn.close()


@pytest.fixture(scope="function")
def seed_data(db_config, db_connection):
    """Фикстура для наполнения тестовой БД
    демонстрационными данными перед каждым тестом."""

    init_database(db_config)

    with db_connection.cursor() as cur:
        # 1. Заполняем тестовые страны
        cur.execute("""
            INSERT INTO countries (id, name, lamin, lomin, lamax, lomax) VALUES
            (1, 'France', 41.3, -5.1, 51.1, 9.6),
            (2, 'Switzerland', 45.8, 5.9, 47.8, 10.5);
        """)

        # 2. Заполняем тестовые самолеты
        cur.execute("""
            INSERT INTO aircrafts (icao24, callsign, origin_country, 
            longitude, latitude, velocity, country_id)
            VALUES
            ('aaaa11', 'AFR123  ', 'France', 2.0, 45.0, 250.00, 1),
            ('bbbb22', 'SWR789  ', 'Switzerland', 8.0, 46.0, 150.00, 2),
            ('cccc33', 'AFR999  ', 'France', 3.0, 47.0, 200.00, 1);
        """)
    db_connection.commit()
