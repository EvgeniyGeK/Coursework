from typing import Any, Dict

import psycopg2

# Создаем таблицы в базе данных
CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS countries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    lamin NUMERIC(8, 4) NOT NULL,
    lomin NUMERIC(8, 4) NOT NULL,
    lamax NUMERIC(8, 4) NOT NULL,
    lomax NUMERIC(8, 4) NOT NULL
);

CREATE TABLE IF NOT EXISTS aircrafts (
    icao24 VARCHAR(6) PRIMARY KEY,
    callsign VARCHAR(8),
    origin_country VARCHAR(100),
    longitude NUMERIC(7, 4),
    latitude NUMERIC(7, 4),
    velocity NUMERIC(6, 2), -- Скорость в м/с
    country_id INT REFERENCES countries(id) ON DELETE SET NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


# Многострочная строка с чистым SQL-скриптом создания таблиц
CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS countries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    lamin NUMERIC(8, 4) NOT NULL,
    lomin NUMERIC(8, 4) NOT NULL,
    lamax NUMERIC(8, 4) NOT NULL,
    lomax NUMERIC(8, 4) NOT NULL
);

CREATE TABLE IF NOT EXISTS aircrafts (
    icao24 VARCHAR(6) PRIMARY KEY,
    callsign VARCHAR(8),
    origin_country VARCHAR(100),
    longitude NUMERIC(7, 4),
    latitude NUMERIC(7, 4),
    velocity NUMERIC(6, 2), -- Скорость в м/с
    country_id INT REFERENCES countries(id) ON DELETE SET NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


def init_database(db_config: Dict[str, Any]) -> None:
    """
    Автоматически создает таблицы в базе данных PostgreSQL при старте приложения,
    если они еще не созданы."""
    try:
        # Подключаемся к СУБД с переданными настройками
        with psycopg2.connect(**db_config) as conn:
            with conn.cursor() as cur:

                cur.execute(CREATE_TABLES_SQL)

            print("[DB] Таблицы успешно проверены/созданы в PostgreSQL.")
    except Exception as e:
        print(f"[ERROR] Не удалось инициализировать базу данных: {e}")
        raise e
