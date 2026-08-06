import pytest
import json
from SRC.json_storage import JSONStorage
from SRC.aircraft import Aircraft


def test_storage_creates_file_if_not_exists(tmp_path):
    """Проверяет, что класс автоматически создает пустой JSON-файл при инициализации."""
    file_path = tmp_path / "new_storage.json"


    assert not file_path.exists()


    storage = JSONStorage(file_path=str(file_path))


    assert file_path.exists()
    with open(file_path, "r", encoding="utf-8") as f:
        assert json.load(f) == []


def test_storage_handles_corrupted_json(tmp_path, fast_plane):
    """Проверяет, что при поврежденном JSON-файле хранилище не падает, а возвращает пустой список."""
    file_path = tmp_path / "corrupted.json"


    with open(file_path, "w", encoding="utf-8") as f:
        f.write("это не json формат, тут синтаксическая ошибка")

    storage = JSONStorage(file_path=str(file_path))


    assert storage.get_aircraft({}) == []


    storage.add_aircraft(fast_plane)
    assert len(storage.get_aircraft({})) == 1


def test_storage_saves_utf8_correctly(test_storage):
    """Проверяет, что кириллица (например, название страны) корректно сохраняется в UTF-8 без кодоввроде \u0430."""
    russian_plane = Aircraft(
        callsign="SU100",
        origin_country="Россия",
        velocity=250.0,
        altitude=11000.0
    )

    test_storage.add_aircraft(russian_plane)


    with open(test_storage.file_path, "r", encoding="utf-8") as f:
        file_content = f.read()


    assert "Россия" in file_content

