import sys
from SRC.geo_sky_client import GeoSkyClient
from SRC.aircraft import Aircraft
from SRC.json_storage import JSONStorage


def print_menu():
    """Выводит красивое меню в консоль."""
    print("\n" + "=" * 45)
    print("      СИСТЕМА МОНИТОРИНГА АВИАСУДОВ (CLI)     ")
    print("=" * 45)
    print("1. Запросить самолеты в воздушном пространстве страны")
    print("2. Показать ТОП-N самолетов по высоте полета (из файла)")
    print("3. Найти самолеты по стране их регистрации (из файла)")
    print("4. Показать абсолютно все сохраненные самолеты")
    print("5. Очистить базу данных (удалить JSON)")
    print("0. Выход из программы")
    print("=" * 45)


def user_interaction():
    """Основная функция для взаимодействия с пользователем через консоль."""
    # Инициализируем компоненты из Шагов 1, 2 и 3
    client = GeoSkyClient()
    storage = JSONStorage()

    print("Проверка подключения к API сервисам...")
    if not client.connect():
        print("Внимание: Не удалось подключиться к API Nominatim или OpenSky.")
        print("Работа с живыми данными может быть ограничена, но вы можете читать локальный файл.")
    else:
        print("Статус: API успешно подключены и готовы к работе!")

    while True:
        print_menu()
        choice = input("Выберите пункт меню: ").strip()

        if choice == "1":
            country_name = input("Введите название страны на английском (например, Switzerland, France): ").strip()
            if not country_name:
                print("Название страны не может быть пустым.")
                continue

            print(f"Поиск координат для '{country_name}'...")
            try:
                # 1. Получаем координаты (Шаг 1)
                bbox = client.get_country_coordinates(country_name)
                print(f"Зона покрытия (Bounding Box): {bbox}")

                # 2. Получаем самолеты (Шаг 1)
                print("Запрашиваем данные о самолетах из OpenSky Network...")
                raw_flights = client.get_aircraft_info(bbox)

                if not raw_flights:
                    print(f"В данный момент в воздушном пространстве {country_name} нет самолетов.")
                    continue

                print(f"\nНайдено самолетов в небе: {len(raw_flights)}")

                # 3. Валидируем и сохраняем в файл (Шаг 2 и 3)
                saved_count = 0
                for f in raw_flights:
                    try:
                        plane = Aircraft(
                            callsign=f["callsign"],
                            origin_country=f["origin_country"],
                            velocity=f["velocity"],
                            altitude=f["altitude"]
                        )
                        storage.add_aircraft(plane)  # Кэшируем в JSON
                        saved_count += 1
                        # Выведем первые 10 для наглядности в консоли
                        if saved_count <= 10:
                            print(f"  [В небе] {plane}")
                    except (TypeError, ValueError) as e:
                        continue  # Пропускаем некорректные данные, если API прислал брак

                if saved_count > 10:
                    print(f"  ...и еще {saved_count - 10} самолетов сохранены в файл.")
                print(f"Данные успешно обновлены и кэшированы в локальном файле.")

            except Exception as e:
                print(f"Ошибка при обработке запроса: {e}")

        elif choice == "2":
            # Топ N самолетов по высоте
            try:
                n_input = input("Введите количество самолетов (N): ").strip()
                n = int(n_input)
                if n <= 0:
                    print("Число N должно быть больше нуля.")
                    continue
            except ValueError:
                print("Ошибка: Введите корректное целое число.")
                continue

            # Извлекаем все самолеты из базы (передаем пустой фильтр)
            all_planes = storage.get_aircraft({})
            if not all_planes:
                print("База данных пуста. Сначала выполните запрос под пунктом 1.")
                continue


            sorted_planes = sorted(all_planes, key=lambda x: x.altitude, reverse=True)

            print(f"\n--- ТОП {min(n, len(sorted_planes))} САМОЛЕТОВ ПО ВЫСОТЕ ПОЛЕТА ---")
            for i, plane in enumerate(sorted_planes[:n], 1):
                print(f"{i}. Позывной: {plane.callsign} | Высота: {plane.altitude} м | Скорость: {plane.velocity} м/с")

        elif choice == "3":
            # Получить самолеты по стране регистрации
            search_country = input("Введите страну регистрации для поиска в базе (например, Switzerland): ").strip()
            if not search_country:
                print("Название страны не может быть пустым.")
                continue

            # Используем фильтрацию по критериям из Шага 3
            filtered_planes = storage.get_aircraft({"origin_country": search_country})

            if not filtered_planes:
                print(f"В базе данных не найдено самолетов, зарегистрированных в стране: {search_country}")
            else:
                print(f"\n--- Найдено самолетов страны {search_country}: {len(filtered_planes)} ---")
                for plane in filtered_planes:
                    print(f"- {plane}")

        elif choice == "4":
            # Дополнительная функция: Показать всё
            all_planes = storage.get_aircraft({})
            if not all_planes:
                print("База данных пуста.")
            else:
                print(f"\n--- ВСЕ СОХРАНЕННЫЕ САМОЛЕТЫ В БАЗЕ ({len(all_planes)}) ---")
                for plane in all_planes:
                    print(plane)

        elif choice == "5":
            # Дополнительная функция: Полная очистка
            confirm = input("Вы уверены, что хотите удалить ВСЕ данные из файла? (y/n): ").strip().lower()
            if confirm == 'y':
                storage.delete_aircraft({})  # Удаление без критериев очистит всё
                print("Локальное хранилище успешно очищено.")
            else:
                print("Очистка отменена.")

        elif choice == "0":
            print("\nЗавершение работы программы. До свидания!")
            sys.exit(0)

        else:
            print("Неверный пункт меню. Пожалуйста, выберите число от 0 до 5.")


if __name__ == "__main__":
    # Запуск интерфейса взаимодействия
    user_interaction()





