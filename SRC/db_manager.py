from typing import Any, Dict, List, Tuple

import psycopg2


class DBManager:
    """
    Класс для подключения к БД PostgreSQL и выполнения аналитических выборок.
    Реализует все обязательные методы из технического задания курсовой работы.
    """

    def __init__(self, db_config: Dict[str, Any]):
        """
        Инициализирует менеджер базы данных.
        Стандартный словарь с параметрами подключения
        (host, dbname, user, password, port)
        """
        self.config = db_config

    def _execute_select(self, query: str, params: Tuple[Any, ...] = None) -> List:
        """
        Метод для безопасного выполнения запросов.
        """
        with psycopg2.connect(**self.config) as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                return cur.fetchall()

    def get_countries_and_aeroplanes_count(self) -> list:
        """Получает список всех стран и количество самолетов
        в их воздушных пространствах."""
        query = """
            SELECT c.name, COUNT(a.icao24) as aeroplane_count
            FROM countries c
            LEFT JOIN aircrafts a ON c.id = a.country_id
            GROUP BY c.id, c.name
            ORDER BY aeroplane_count DESC, c.name ASC;
        """
        return self._execute_select(query)

    def get_all_aeroplanes(self) -> List[Tuple[str, str, str, float, float, float]]:
        """
        Получает список всех воздушных судов, находящихся в базе данных.
        """
        query = """
            SELECT icao24, callsign, origin_country, velocity, latitude, longitude
            FROM aircrafts;
        """
        return self._execute_select(query)

    def get_avg_speed(self) -> float:
        """
        Получает среднюю скорость по всем самолетам в базе данных.
        Если данных нет, возвращает 0.0.
        """
        query = "SELECT AVG(velocity) FROM aircrafts WHERE velocity IS NOT NULL;"
        result = self._execute_select(query)

        if result and result[0][0] is not None:
            return float(result[0][0])
        return 0.0

    def get_aeroplanes_with_higher_speed(self) -> List[Tuple[str, str, float]]:
        """
        Получает список всех самолетов, у которых скорость выше средней по базе данных.
        Сортирует результат по убыванию скорости.
        """
        query = """
            SELECT icao24, callsign, velocity
            FROM aircrafts
            WHERE velocity > (SELECT AVG(velocity) FROM aircrafts
            WHERE velocity IS NOT NULL)
            ORDER BY velocity DESC;
            """
        return self._execute_select(query)

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Tuple[str, str, str]]:
        """
        Получает список всех самолетов,
        в позывном которых содержатся переданные символы.
        """
        query = """
            SELECT icao24, callsign, origin_country
            FROM aircrafts
            WHERE callsign ILIKE %s;
            """
        search_param = f"%{keyword}%"
        return self._execute_select(query, (search_param,))

    def get_aircrafts_by_monitored_country(self, country_name: str) -> list:
        """Получает список всех самолетов,
        находящихся в воздушном пространстве конкретной страны."""
        query = """
               SELECT a.icao24, a.callsign, a.origin_country, a.velocity
               FROM aircrafts a
               JOIN countries c ON a.country_id = c.id
               WHERE c.name ILIKE %s;
           """
        return self._execute_select(query, (country_name.strip(),))
