import pytest

from SRC.aircraft import Aircraft
from SRC.base_storage import BaseStorage


def test_cannot_instantiate_base_storage():
    """Проверяет, что нельзя создать экземпляр абстрактного класса BaseStorage."""
    with pytest.raises(TypeError):
        BaseStorage()


def test_add_and_get_aircraft(test_storage, fast_plane):
    """Тест успешного добавления самолета в хранилище и его последующего поиска."""

    test_storage.add_aircraft(fast_plane)

    found_planes = test_storage.get_aircraft({"origin_country": "France"})

    assert len(found_planes) == 1
    assert found_planes[0].callsign == "A1"
    assert found_planes[0].velocity == 300.0


def test_get_aircraft_by_multiple_criteria(test_storage, fast_plane, slow_plane):
    """Тест поиска самолетов по нескольким критериям одновременно."""
    test_storage.add_aircraft(fast_plane)
    test_storage.add_aircraft(slow_plane)

    criteria = {"origin_country": "France", "callsign": "A1"}
    results = test_storage.get_aircraft(criteria)

    assert len(results) == 1
    assert results[0].callsign == "A1"


def test_delete_aircraft_by_criteria(test_storage, fast_plane, slow_plane):
    """Тест успешного удаления самолетов из хранилища по заданным критериям."""
    test_storage.add_aircraft(fast_plane)
    test_storage.add_aircraft(slow_plane)

    assert len(test_storage.get_aircraft({})) == 2

    test_storage.delete_aircraft({"origin_country": "France"})

    remaining = test_storage.get_aircraft({})
    assert len(remaining) == 1
    assert remaining[0].origin_country == "Switzerland"


def test_add_aircraft_overwrites_duplicate(test_storage, fast_plane):
    """Проверяет, что при добавлении самолета с уже существующим позывным
       данные обновляются, а не дублируются."""
    test_storage.add_aircraft(fast_plane)

    updated_plane = Aircraft(
        callsign="A1", origin_country="France", velocity=500.0, altitude=15000.0
    )
    test_storage.add_aircraft(updated_plane)

    all_planes = test_storage.get_aircraft({})
    assert len(all_planes) == 1
    assert all_planes[0].velocity == 500.0
