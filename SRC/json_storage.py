import json
import os

from SRC.aircraft import Aircraft
from SRC.base_storage import BaseStorage


class JSONStorage(BaseStorage):
    """Класс для сохранения и управления информацией о самолетах в JSON-файле."""

    def __init__(self, file_path: str = "data/aircrafts.json"):
        self.file_path = file_path

        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            self._save_to_file([])

    def _read_file(self) -> list:
        """Вспомогательный метод для чтения сырых данных из файла."""
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def _save_to_file(self, data: list) -> None:
        """Вспомогательный метод для записи данных в файл."""
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def add_aircraft(self, aircraft: Aircraft) -> None:
        """Добавляет самолет в JSON-файл, избегая дубликатов по позывному."""
        data = self._read_file()

        aircraft_dict = {
            "callsign": aircraft.callsign,
            "origin_country": aircraft.origin_country,
            "velocity": aircraft.velocity,
            "altitude": aircraft.altitude,
        }

        data = [item for item in data if item["callsign"] != aircraft.callsign]
        data.append(aircraft_dict)

        self._save_to_file(data)

    def get_aircraft(self, criteria: dict) -> list[Aircraft]:
        """Ищет самолеты по критериям."""
        data = self._read_file()
        filtered_aircrafts = []

        for item in data:
            match = True
            for key, value in criteria.items():
                if item.get(key) != value:
                    match = False
                    break

            if match:

                filtered_aircrafts.append(
                    Aircraft(
                        callsign=item["callsign"],
                        origin_country=item["origin_country"],
                        velocity=item["velocity"],
                        altitude=item["altitude"],
                    )
                )
        return filtered_aircrafts

    def delete_aircraft(self, criteria: dict) -> None:
        """Удаляет из файла все самолеты, подходящие под критерии."""
        data = self._read_file()

        new_data = [
            item
            for item in data
            if not all(item.get(key) == value for key, value in criteria.items())
        ]

        self._save_to_file(new_data)
