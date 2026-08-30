import pytest
import psycopg2

from SRC.bd_table import init_database
from SRC.db_manager import DBManager


def test_get_countries_and_aeroplanes_count(db_config, seed_data):
    """Тестирует метод подсчета самолетов в воздушном пространстве стран."""
    manager = DBManager(db_config)
    result = manager.get_countries_and_aeroplanes_count()

    # Должно вернуться два элемента: Франция (2 самолета) и Швейцария (1 самолет)
    assert len(result) == 2
    assert result[0] == ("France", 2)
    assert result[1] == ("Switzerland", 1)


def test_get_all_aeroplanes(db_config, seed_data):
    """Тестирует получение списка абсолютно всех воздушных судов из базы."""
    manager = DBManager(db_config)
    result = manager.get_all_aeroplanes()

    # В базе должно быть ровно 3 самолета
    assert len(result) == 3


def test_get_avg_speed(db_config, seed_data):
    """Тестирует расчет средней скорости полета (250 + 150 + 200) / 3 = 200."""
    manager = DBManager(db_config)
    avg_speed = manager.get_avg_speed()

    assert avg_speed == pytest.approx(200.0)


def test_get_aeroplanes_with_higher_speed(db_config, seed_data):
    """Тестирует выборку самолетов со скоростью строго выше средней (> 200)."""
    manager = DBManager(db_config)
    # Выше средней (200) летит только один борт со скоростью 250
    result = manager.get_aeroplanes_with_higher_speed()

    assert len(result) == 1
    assert result[0][0] == "aaaa11"  # Проверяем ICAO


def test_get_aeroplanes_with_keyword(db_config, seed_data):
    """Тестирует регистронезависимый поиск самолетов по ключевому слову в позывном."""
    manager = DBManager(db_config)

    # Ищем по ключевому слову 'swr' (в базе записано как SWR789)
    result_swr = manager.get_aeroplanes_with_keyword("swr")
    assert len(result_swr) == 1
    assert result_swr[0][1].strip() == "SWR789"

    # Ищем по ключевому слову 'AFR' (должно найти два французских позывных)
    result_afr = manager.get_aeroplanes_with_keyword("AFR")
    assert len(result_afr) == 2
