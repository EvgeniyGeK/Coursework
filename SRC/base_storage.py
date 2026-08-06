from abc import ABC, abstractmethod

from SRC.aircraft import Aircraft


class BaseStorage(ABC):
    """Абстрактный класс для управления хранилищем данных о самолетах."""

    @abstractmethod
    def add_aircraft(self, aircraft: Aircraft) -> None:
        """Добавить информацию о самолете в хранилище."""
        pass

    @abstractmethod
    def get_aircraft(self, criteria: dict) -> list[Aircraft]:
        """Получить список самолетов, соответствующих критериям"""
        pass

    @abstractmethod
    def delete_aircraft(self, criteria: dict) -> None:
        """Удалить информацию о самолетах по заданным критериям."""
        pass
