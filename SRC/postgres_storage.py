from typing import Any, Dict, List

import psycopg2
from psycopg2.extras import execute_values


class PostgresStorage:
    """
    Конкретная реализация хранилища BaseStorage для базы данных PostgreSQL.
    Отвечает за сохранение и обновление данных о странах и самолетах.
    """

    def __init__(self, db_config: Dict[str, Any]):
        """
        Инициализирует хранилище.
        Словарь с параметрами подключения к PostgreSQL.
        """
        self.config = db_config

    def _get_connection(self):
        return psycopg2.connect(**self.config)

    def bootstrap_countries(self, countries_data: List[Dict[str, Any]]) -> None:
        """
        Заполняет таблицу стран их bounding box координатами.
        """
        query = """
            INSERT INTO countries (name, lamin, lomin, lamax, lomax)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (name) DO UPDATE
            SET lamin = EXCLUDED.lamin,
                lomin = EXCLUDED.lomin,
                lamax = EXCLUDED.lamax,
                lomax = EXCLUDED.lomax;
                """
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                for country in countries_data:
                    cur.execute(
                        query,
                        (
                            country["name"],
                            country["lamin"],
                            country["lomin"],
                            country["lamax"],
                            country["lomax"],
                        ),
                    )
            conn.commit()

    def save_aircrafts(self, aircrafts_list: list, monitored_country_name: str) -> None:
        delete_query = "DELETE FROM aircrafts WHERE country_id = %s;"

        insert_query = """
               INSERT INTO aircrafts (icao24, callsign, origin_country,
               longitude, latitude, velocity, country_id)
               VALUES %s
               ON CONFLICT (icao24) DO UPDATE SET
                   callsign = EXCLUDED.callsign,
                   longitude = EXCLUDED.longitude,
                   latitude = EXCLUDED.latitude,
                   velocity = EXCLUDED.velocity,
                   country_id = EXCLUDED.country_id,
                   updated_at = CURRENT_TIMESTAMP;
           """

        normalized_country_name = monitored_country_name.strip().capitalize()

        with self._get_connection() as conn:
            with conn.cursor() as cur:
                # Находим или создаем ID страны
                cur.execute(
                    """
                       INSERT INTO countries (name, lamin, lomin, lamax, lomax)
                       VALUES (%s, 0.0, 0.0, 0.0, 0.0)
                       ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                       RETURNING id;
                   """,
                    (normalized_country_name,),
                )

                row = cur.fetchone()
                if row:
                    country_id = row[0]
                else:
                    cur.execute(
                        "SELECT id FROM countries WHERE name = %s;",
                        (normalized_country_name,),
                    )
                    row = cur.fetchone()
                    country_id = row[0] if row else None

                value_tuples = []
                for a in aircrafts_list:
                    callsign = a.get("callsign")
                    if callsign:
                        callsign = callsign.strip()  # Очищаем от пробелов OpenSky API
                    if callsign == "N/A" or not callsign:
                        callsign = None

                    value_tuples.append(
                        (
                            a.get("icao24"),
                            callsign,
                            a.get("origin_country"),
                            a.get("longitude"),
                            a.get("latitude"),
                            a.get("velocity"),
                            country_id,
                        )
                    )

                # 2. Передаем country_id в запрос удаления
                cur.execute(delete_query, (country_id,))
                if value_tuples:
                    execute_values(cur, insert_query, value_tuples)

            conn.commit()

    def clear_all_aircrafts(self) -> None:
        """Публичный метод для безопасной очистки таблицы самолетов."""
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE aircrafts CASCADE;")
            conn.commit()
