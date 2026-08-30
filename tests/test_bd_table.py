import pytest

from SRC.bd_table import init_database

TEST_DB_CONFIG = {
    "host": "localhost",
    "database": "opensky_db",
    "user": "postgres",
    "password": "Doom707",
    "port": 5432,
}


def test_init_database_creates_tables(db_connection):
    """Тестирует, что функция init_database
    успешно создает таблицы без ошибок синтаксиса."""
    init_database(TEST_DB_CONFIG)

    with db_connection.cursor() as cur:
        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public' AND table_name IN ('countries', 'aircrafts');
        """)
        created_tables = [row[0] for row in cur.fetchall()]

    assert "countries" in created_tables, "Таблица 'countries' не была создана"
    assert "aircrafts" in created_tables, "Таблица 'aircrafts' не была создана"


def test_init_database_handles_exception():
    """Тестирует устойчивость функции: если конфигурация неверна,
    должно вызываться исключение."""
    bad_config = {
        "host": "localhost",
        "database": "not_exist_db_123",
        "password": "wrong",
    }

    with pytest.raises(Exception):
        init_database(bad_config)
