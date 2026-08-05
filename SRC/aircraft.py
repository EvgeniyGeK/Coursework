class Aircraft:
    """
    Класс, представляющий информацию о воздушном судне.
    Содержит валидацию данных и методы сравнения.
    """

    def __init__(self, callsign: str, origin_country: str, velocity: float, altitude: float):
        # Используем сеттеры для автоматической валидации при инициализации
        self.callsign = callsign
        self.origin_country = origin_country
        self.velocity = velocity
        self.altitude = altitude

    @property
    def callsign(self) -> str:
        return self._callsign

    @callsign.setter
    def callsign(self, value: str):
        if not isinstance(value, str):
            raise TypeError("Позывной (callsign) должен быть строкой")
        # Удаляем лишние пробелы, если прилетели от API
        self._callsign = value.strip() if value else "N/A"

    @property
    def origin_country(self) -> str:
        return self._origin_country

    @origin_country.setter
    def origin_country(self, value: str):
        if not isinstance(value, str):
            raise TypeError("Страна регистрации должна быть строкой")
        self._origin_country = value.strip() if value else "Unknown"

    @property
    def velocity(self) -> float:
        return self._velocity

    @velocity.setter
    def velocity(self, value: float):
        # OpenSky может присылать None, если датчики не зафиксировали скорость
        if value is None:
            self._velocity = 0.0
            return
        if not isinstance(value, (int, float)):
            raise TypeError("Скорость полета должна быть числом")
        if value < 0:
            raise ValueError("Скорость полета не может быть отрицательной")
        self._velocity = float(value)

    @property
    def altitude(self) -> float:
        return self._altitude

    @altitude.setter
    def altitude(self, value: float):
        if value is None:
            self._altitude = 0.0
            return
        if not isinstance(value, (int, float)):
            raise TypeError("Высота полета должна быть числом")
        # Высота теоретически может быть чуть ниже уровня моря в редких гео-точках,
        # но отрицательной в рамках разумного (например, ниже -500м) быть не должна
        if value < -500:
            raise ValueError("Указана некорректная отрицательная высота")
        self._altitude = float(value)

    @staticmethod
    def _verify_type(other):
        """Вспомогательный метод для проверки, что мы сравниваем самолет с самолетом."""
        if not isinstance(other, Aircraft):
            raise TypeError(f"Невозможно сравнить объект Aircraft с объектом типа {type(other)}")


    def __eq__(self, other) -> bool:
        """Проверка на равенство скоростей."""
        self._verify_type(other)
        return self.velocity == other.velocity

    def __lt__(self, other) -> bool:
        """Предикат 'меньше' по скорости."""
        self._verify_type(other)
        return self.velocity < other.velocity

    def __le__(self, other) -> bool:
        """Предикат 'меньше или равно' по скорости."""
        self._verify_type(other)
        return self.velocity <= other.velocity

        # Сравнение по высоте (вынесены в отдельные именованные методы, так как знаки < > уже заняты скоростью)
    def is_higher_than(self, other: 'Aircraft') -> bool:
        """Возвращает True, если текущий самолет летит выше, чем other."""
        self._verify_type(other)
        return self.altitude > other.altitude

    def is_lower_than(self, other: 'Aircraft') -> bool:
        """Возвращает True, если текущий самолет летит ниже, чем other."""
        self._verify_type(other)
        return self.altitude < other.altitude

    def __repr__(self) -> str:
        """Красивое отображение объекта в консоли при выводе списка."""
        return (
            f"Aircraft(Callsign: {self.callsign}, "
            f"Country: {self.origin_country}, "
            f"Speed: {self.velocity} m/s, "
            f"Alt: {self.altitude} m)"
            )
