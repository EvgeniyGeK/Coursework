import pytest

from SRC.bd_table import init_database
from SRC.postgres_storage import PostgresStorage


def test_save_aircrafts_auto_creates_country_and_inserts_planes(
    db_config, db_connection
):
    """
    Тестирует метод save_aircrafts: автоматическое создание записи о новой стране
    в таблице countries и корректную пакетную вставку самолетов со связью.
    """
    # 1. Перед тестом инициализируем пустые таблицы
    init_database(db_config)

    storage = PostgresStorage(db_config)

    # Имитируем данные, которые возвращает ваш GeoSkyClient (список словарей)
    mock_aircrafts = [
        {
            "icao24": "fr1111",
            "callsign": "AFR456  ",
            "origin_country": "France",
            "longitude": 2.35,
            "latitude": 48.85,
            "velocity": 240.50,
        },
        {
            "icao24": "fr2222",
            "callsign": "N/A",  # Будет преобразован в None в БД (NULL)
            "origin_country": "Germany",
            "longitude": 2.50,
            "latitude": 48.90,
            "velocity": 190.00,
        },
    ]

    storage.save_aircrafts(mock_aircrafts, "france")

    with db_connection.cursor() as cur:
        cur.execute("SELECT id, name FROM countries;")
        countries = cur.fetchall()
        assert len(countries) == 1
        assert countries[0][1] == "France"
        country_id = countries[0][0]

        cur.execute(
            "SELECT icao24, callsign, velocity, country_id"
            " FROM aircrafts ORDER BY icao24;"
        )
        aircrafts = cur.fetchall()
        assert len(aircrafts) == 2

        # Проверяем первого (с позывным и скоростью)
        assert aircrafts[0][0] == "fr1111"
        assert aircrafts[0][1] == "AFR456"  # strip() должен убрать пробелы
        assert float(aircrafts[0][2]) == pytest.approx(240.50)
        assert aircrafts[0][3] == country_id  # Жесткая привязка Foreign Key

        # Проверяем второго (где был "N/A" -> в БД должен быть NULL/None)
        assert aircrafts[1][0] == "fr2222"
        assert aircrafts[1][1] is None
        assert aircrafts[1][3] == country_id


def test_save_aircrafts_clears_old_data_of_same_country(db_config, db_connection):
    """Тестирует точечное удаление:
       перед записью новых стираются только старые самолеты ЭТОЙ страны."""
    init_database(db_config)
    storage = PostgresStorage(db_config)

    # Сначала записываем Францию
    france_planes = [
        {
            "icao24": "fr9999",
            "callsign": "AFR1",
            "origin_country": "France",
            "longitude": 1.0,
            "latitude": 45.0,
            "velocity": 200.0,
        }
    ]
    storage.save_aircrafts(france_planes, "France")

    # Записываем Швейцарию
    swiss_planes = [
        {
            "icao24": "ch8888",
            "callsign": "SWR2",
            "origin_country": "Switzerland",
            "longitude": 8.0,
            "latitude": 46.0,
            "velocity": 150.0,
        }
    ]
    storage.save_aircrafts(swiss_planes, "Switzerland")

    # Перезаписываем Францию новым списком
    new_france_planes = [
        {
            "icao24": "fr1111",
            "callsign": "AFR2",
            "origin_country": "France",
            "longitude": 2.0,
            "latitude": 45.0,
            "velocity": 210.0,
        }
    ]
    storage.save_aircrafts(new_france_planes, "France")

    with db_connection.cursor() as cur:
        # Проверяем, что старый французский самолет (fr9999) удалился, а новый записался
        cur.execute("SELECT icao24 FROM aircrafts WHERE origin_country = 'France';")
        france_rows = cur.fetchall()
        assert len(france_rows) == 1
        assert france_rows[0][0] == "fr1111"

        # Главное: швейцарский самолет (ch8888) должен был выжить и остаться в базе!
        cur.execute(
            "SELECT icao24 FROM aircrafts WHERE origin_country = 'Switzerland';"
        )
        swiss_rows = cur.fetchall()
        assert len(swiss_rows) == 1
        assert swiss_rows[0][0] == "ch8888"
