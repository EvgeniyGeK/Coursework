import pytest

from SRC.aircraft import Aircraft


def test_aircraft_initialization_success(fast_plane):
    """Проверяет успешную инициализацию объекта и работу геттеров."""
    assert fast_plane.callsign == "A1"
    assert fast_plane.origin_country == "France"
    assert fast_plane.velocity == 300.0
    assert fast_plane.altitude == 15000.0


def test_aircraft_invalid_types():
    """Проверяет, что сеттеры выбрасывают TypeError при неверных типах данных."""
    with pytest.raises(TypeError, match="Позывной.*должен быть строкой"):
        Aircraft(callsign=123, origin_country="Russia", velocity=200.0, altitude=5000.0)

    with pytest.raises(TypeError, match="Скорость.*должна быть числом"):
        Aircraft(
            callsign="SU100", origin_country="Russia", velocity="fast", altitude=5000.0
        )


def test_aircraft_invalid_values():
    """Проверяет, что сеттеры выбрасывают ValueError при некорректных значениях."""
    with pytest.raises(ValueError, match="Скорость полета не может быть отрицательной"):
        Aircraft(
            callsign="SU100", origin_country="Russia", velocity=-50.0, altitude=5000.0
        )

    with pytest.raises(ValueError, match="Указана некорректная отрицательная высота"):
        Aircraft(
            callsign="SU100", origin_country="Russia", velocity=200.0, altitude=-999.0
        )


def test_aircraft_none_handling():
    """Проверяет, что пустые значения от API (None) безопасно заменяются дефолтными."""
    plane = Aircraft(callsign=None, origin_country=None, velocity=None, altitude=None)
    assert plane.callsign == "N/A"
    assert plane.origin_country == "Unknown"
    assert plane.velocity == 0.0
    assert plane.altitude == 0.0


def test_aircraft_comparison_by_speed(fast_plane, slow_plane):
    """Тест встроенных магических методов сравнения (по скорости)."""
    assert fast_plane > slow_plane
    assert slow_plane < fast_plane
    assert not (fast_plane == slow_plane)

    plane_same_speed = Aircraft("C3", "Germany", 300.0, 1000.0)
    assert fast_plane == plane_same_speed


def test_aircraft_comparison_by_altitude(fast_plane, slow_plane):
    """Тест кастомных методов сравнения самолетов по высоте полета."""
    assert fast_plane.is_higher_than(slow_plane) is True
    assert slow_plane.is_lower_than(fast_plane) is True


def test_comparison_invalid_type_error(fast_plane):
    """Проверяет, что при попытке сравнить самолет
    с другим типом данных падает ошибка."""
    with pytest.raises(TypeError, match="not supported between instances"):
        _ = fast_plane > "какая-то строка вместо самолета"
