import sys

from SRC.aircraft import Aircraft

# ПРАВИЛЬНЫЕ ИМПОРТЫ С УЧЕТОМ ПАПКИ SRC:
from SRC.bd_table import init_database
from SRC.db_manager import DBManager
from SRC.geo_sky_client import GeoSkyClient
from SRC.json_storage import JSONStorage
from SRC.postgres_storage import PostgresStorage


def print_menu():
    """Выводит красивое меню в консоль."""
    print("\n" + "=" * 45)
    print(" СИСТЕМА МОНИТОРИНГА АВИАСУДОВ (CLI) ")
    print("=" * 45)
    print("1. Запросить самолеты в воздушном пространстве страны")
    print("2. Показать ТОП-N самолетов по высоте полета (из хранилища)")
    print("3. Найти самолеты по стране их регистрации (из хранилища)")
    print("4. Показать абсолютно все сохраненные самолеты")
    print("5. Очистить текущее хранилище данных")

    # Добавляем новые аналитические пункты из ТЗ, если подключена БД
    print("6. [БД] Показать количество самолетов по всем странам")
    print("7. [БД] Показать самолеты со скоростью выше средней")
    print("8. [БД] Поиск самолетов по ключевому слову в позывном")

    print("0. Выход из программы")
    print("=" * 45)


def get_db_config() -> dict:
    """
    Интерактивно запрашивает у пользователя параметры подключения к PostgreSQL.
    Для удобства подставляет стандартные значения по умолчанию при нажатии Enter.
    """
    print("\n--- НАСТРОЙКА ПОДКЛЮЧЕНИЯ К POSTGRESQL ---")

    host = (
        input("Введите хост базы данных [по умолчанию: localhost]: ").strip()
        or "localhost"
    )
    database = (
        input("Введите имя базы данных [по умолчанию: opensky_db]: ").strip()
        or "opensky_db"
    )
    user = (
        input("Введите имя пользователя СУБД [по умолчанию: postgres]: ").strip()
        or "postgres"
    )

    # Пароль запрашиваем всегда, так как он уникален у каждого пользователя
    password = input("Введите пароль от вашей СУБД PostgreSQL: ").strip()

    port_input = input("Введите порт СУБД [по умолчанию: 5432]: ").strip() or "5432"
    try:
        port = int(port_input)
    except ValueError:
        print("[Предупреждение] Некорректный порт. Установлен дефолтный 5432.")
        port = 5432

    return {
        "host": host,
        "database": database,
        "user": user,
        "password": password,
        "port": port,
    }


def user_interaction():
    """Основная функция для взаимодействия с пользователем через консоль."""
    client = GeoSkyClient()

    # Список стран для массового сбора данных (ТЗ требует не менее 4 стран)
    tracked_countries = ["France", "Switzerland", "Russia", "Germany"]

    print("=== НАСТРОЙКА СИСТЕМЫ ===")
    print("Выберете тип хранилища данных:")
    print("1. Локальное JSON-хранилище (Файл)")
    print("2. Реляционная база данных PostgreSQL")

    storage_choice = input("Ваш выбор (1 или 2): ").strip()

    if storage_choice == "2":
        db_config = get_db_config()
        print("\nИнициализация PostgreSQL...")
        try:
            init_database(db_config)
            storage = PostgresStorage(db_config)
            db_manager = DBManager(db_config)
            is_postgres = True
            print("Режим: PostgreSQL успешно подключен.")
        except Exception as e:
            print(
                f"Ошибка подключения к PostgreSQL: {e}. Переключаемся на JSON-резерв."
            )
            storage = JSONStorage()
            db_manager = None
            is_postgres = False
    else:
        storage = JSONStorage()
        db_manager = None
        is_postgres = False
        print("\nРежим: Выбрано стандартное JSON-хранилище.")

    print("\nПроверка подключения к API сервисам...")
    if not client.connect():
        print(
            "Внимание: Не удалось подключиться к API. Работаем в режиме офлайн-чтения."
        )
    else:
        print("Статус: API успешно подключены и готовы к работе!")

    while True:
        print_menu()
        choice = input("Выберите пункт меню: ").strip()

        if choice == "1":
            # --- НОВАЯ ЛОГИКА: МАССОВОЕ НАПОЛНЕНИЕ БД ИЗ API ---
            print(
                f"\n[API] Запуск массового сбора данных по странам: "
                f"{', '.join(tracked_countries)}..."
            )

            # Если это Postgres, мы можем сначала полностью очистить таблицу самолетов
            # перед созданием абсолютно свежего глобального снимка неба
            if is_postgres:
                storage.clear_all_aircrafts()

            total_saved = 0
            for country_name in tracked_countries:
                print(
                    f" -> Запрос координат и сканирование неба над: {country_name}..."
                )
                try:
                    bbox = client.get_country_coordinates(country_name)
                    raw_flights = client.get_aircraft_info(bbox)

                    if not raw_flights:
                        print(f"    В небе над {country_name} сейчас пусто.")
                        continue

                    if is_postgres:
                        # Сохраняем порцию самолетов этой страны в базу данных
                        storage.save_aircrafts(raw_flights, country_name)
                    else:
                        # Логика для JSON-файла (добавление объектов)
                        for f in raw_flights:
                            plane = Aircraft(
                                callsign=f["callsign"],
                                origin_country=f["origin_country"],
                                velocity=f["velocity"],
                                altitude=f["altitude"],
                            )
                            storage.add_aircraft(plane)

                    total_saved += len(raw_flights)
                    print(f"    Успешно сохранено самолетов: {len(raw_flights)}")
                except Exception as e:
                    print(
                        f"    [Ошибка] Не удалось собрать данные для "
                        f" {country_name}: {e}"
                    )

            print(
                f"\n[Успех] База данных успешно наполнена! Всего в хранилище: "
                f" {total_saved} ВС."
            )

        elif choice == "2":
            # Показать ТОП-N самолетов по высоте полета (из хранилища)
            n_input = input("Введите количество самолетов (N): ").strip()
            try:
                n = int(n_input)
                if n <= 0:
                    print("Число N должно быть больше нуля.")
                    continue
            except ValueError:
                print("Ошибка: Введите корректное целое число.")
                continue

            if is_postgres:
                all_planes = db_manager.get_all_aeroplanes()
                if not all_planes:
                    print("База данных пуста. Сначала выполните сбор данных.")
                    continue
                # Сортируем по высоте (индекс 4 в кортеже из DBManager: altitude)
                sorted_planes = sorted(
                    all_planes,
                    key=lambda x: x[4] if x[4] is not None else 0.0,
                    reverse=True,
                )
                print(
                    f"\n--- ТОП "
                    f"{min(n, len(sorted_planes))} САМОЛЕТОВ ПО ВЫСОТЕ ПОЛЕТА ИЗ БД ---"
                )
                for i, p in enumerate(sorted_planes[:n], 1):
                    print(
                        f"{i}. Позывной: {p[1]} | Высота: {p[4]} м "
                        f"| Скорость: {p[3]} м/с"
                    )
            else:
                all_planes = storage.get_aircraft({})
                if not all_planes:
                    print("База данных пуста. Сначала выполните пункт 1.")
                    continue
                sorted_planes = sorted(
                    all_planes, key=lambda x: x.altitude, reverse=True
                )
                for i, plane in enumerate(sorted_planes[:n], 1):
                    print(
                        f"{i}. Позывной: {plane.callsign} | "
                        f"Высота: {plane.altitude} м | "
                        f"Скорость: {plane.velocity} м/с"
                    )

        elif choice == "3":

            search_country = input(
                "Введите страну для поиска В БАЗЕ ДАННЫХ (например, France): "
            ).strip()

            if not search_country:
                print("Название страны не может быть пустым.")
                continue

            if is_postgres:
                print(
                    f"\n[DB] Извлечение данных из PostgreSQL для неба над"
                    f"{search_country}..."
                )

                # Вызываем наш новый точный метод поиска по воздушному пространству

                filtered = db_manager.get_aircrafts_by_monitored_country(search_country)

                if not filtered:
                    print(
                        f"В базе данных не найдено самолетов, летящих над страной: "
                        f"{search_country}"
                    )
                else:
                    print(
                        f"\n--- Найдено в небе над {search_country}: "
                        f"{len(filtered)} самолетов ---"
                    )
                    for p in filtered:
                        print(
                            f"- Позывной: {p[1] or 'N/A'} | ICAO: {p[0]} "
                            f"| Страна регистрации борта: {p[2]} | Скорость: {p[3]} м/с"
                        )
            else:
                filtered_planes = storage.get_aircraft(
                    {"origin_country": search_country}
                )
                if not filtered_planes:

                    print(f"В файле не найдено самолетов страны: {search_country}")

                else:

                    print(
                        f"\n--- Найдено в файле самолетов страны {search_country}: "
                        f"{len(filtered_planes)} ---"
                    )

                    for plane in filtered_planes:
                        print(f"- {plane}")

        elif choice == "4":
            if is_postgres:
                all_planes = db_manager.get_all_aeroplanes()
                print(
                    f"\n--- ВСЕ СОХРАНЕННЫЕ САМОЛЕТЫ В ПОСТГРЕСЕ "
                    f"({len(all_planes)}) ---"
                )
                for p in all_planes:
                    print(
                        f"ICAO: {p[0]} | Позывной: {p[1]} "
                        f"| Страна: {p[2]}"
                        f"| Скорость: {p[3]} м/с"
                    )
            else:
                all_planes = storage.get_aircraft({})
                if not all_planes:
                    print("База данных пуста.")
                else:
                    print(
                        f"\n--- ВСЕ СОХРАНЕННЫЕ САМОЛЕТЫ В JSON ({len(all_planes)}) ---"
                    )
                    for plane in all_planes:
                        print(plane)

        elif choice == "5":
            confirm = (
                input("Вы уверены, что хотите очистить хранилище? (y/n): ")
                .strip()
                .lower()
            )
            if confirm == "y":
                if is_postgres:
                    storage.clear_all_aircrafts()
                    print("Таблица самолетов в PostgreSQL успешно очищена.")
                else:
                    storage.delete_aircraft({})
                    print("Локальное JSON-хранилище успешно очищено.")
            else:
                print("Очистка отменена.")

        # --- АНАЛИТИЧЕСКИЕ МЕТОДЫ DBMANAGER ДЛЯ ВЫПОЛНЕНИЯ ТЗ ---
        elif choice == "6" and is_postgres:
            print("\n--- Сводный отчет по странам покрытия из БД ---")
            for c_name, count in db_manager.get_countries_and_aeroplanes_count():
                print(f" - {c_name}: {count} самолетов зафиксировано")

        elif choice == "7" and is_postgres:
            avg_s = db_manager.get_avg_speed()
            print(f"\nСредняя скорость самолетов в БД: {avg_s:.2f} м/с")
            print("--- Самолеты, летящие быстрее средней скорости ---")
            for icao, callsign, speed in db_manager.get_aeroplanes_with_higher_speed():
                print(f" - {callsign} (ICAO: {icao}) -> Скорость: {speed} м/с")

        elif choice == "8" and is_postgres:
            kw = input("Введите символы для поиска в позывном: ").strip()
            res = db_manager.get_aeroplanes_with_keyword(kw)
            print(f"\nНайдено совпадений в БД: {len(res)}")
            for icao, callsign, origin in res:
                print(f" - Позывной: {callsign} | Страна регистрации: {origin}")

        elif choice == "0":
            print("\nЗавершение работы программы. До свидания!")
            sys.exit(0)
        else:
            print("Неверный пункт меню или данный пункт недоступен в текущем режиме.")


if __name__ == "__main__":

    user_interaction()
