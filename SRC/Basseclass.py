from abc import ABC, abstractmethod



class BaseAPIClient(ABC):
    """
    Абстрактный класс для работы с внешними API сервисами.
    Определяет обязательный интерфейс для всех наследников.
    """

    @abstractmethod
    def connect(self) -> bool:
        """Проверка доступности API сервиса."""
        pass

    @abstractmethod
    def get_country_coordinates(self, country_name: str) -> dict:
        """Получение географических координат страны."""
        pass

    @abstractmethod
    def get_aircraft_info(self, bbox: dict) -> list:
        """Получение информации о самолетах в заданных координатах."""
        pass

