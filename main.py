from SRC.geo_sky_client import GeoSkyClient
from SRC.geo_sky_client import GeoSkyClient
from SRC.aircraft import Aircraft

if __name__ == "__main__":
    client = GeoSkyClient()

    if client.connect():
        print("API успешно подключены.")

        try:
            # 1. Получаем координаты Швейцарии
            bbox = client.get_country_coordinates("Switzerland")

            # 2. Получаем сырые данные из API OpenSky
            raw_flights = client.get_aircraft_info(bbox)

            # 3. Переводим сырые списки/словари в объекты класса Aircraft
            aircraft_objects = []
            for f in raw_flights:
                try:
                    # Создаем объект. На этом этапе автоматически сработает валидация атрибутов!
                    plane = Aircraft(
                        callsign=f["callsign"],
                        origin_country=f["origin_country"],
                        velocity=f["velocity"],
                        altitude=f["altitude"]
                    )
                    aircraft_objects.append(plane)
                except (TypeError, ValueError) as val_err:
                    print(f"Пропущен самолет из-за ошибки валидации: {val_err}")

            print(f"\nУспешно создано объектов самолетов: {len(aircraft_objects)}")

            # Демонстрация сравнения, если нашли хотя бы 2 самолета
            if len(aircraft_objects) >= 2:
                plane1 = aircraft_objects[0]
                plane2 = aircraft_objects[1]

                print("\n--- Демонстрация сравнения ---")
                print(f"Самолет 1: {plane1}")
                print(f"Самолет 2: {plane2}")

                # Сравнение по скорости через стандартные операторы (> , < , ==)
                if plane1 > plane2:
                    print(f"Результат: {plane1.callsign} летит БЫСТРЕЕ, чем {plane2.callsign}")
                elif plane1 < plane2:
                    print(f"Результат: {plane2.callsign} летит БЫСТРЕЕ, чем {plane1.callsign}")
                else:
                    print("Результат: Скорости самолетов равны.")

                # Сравнение по высоте через кастомные методы
                if plane1.is_higher_than(plane2):
                    print(f"Результат: {plane1.callsign} летит ВЫШЕ, чем {plane2.callsign}")
                elif plane1.is_lower_than(plane2):
                    print(f"Результат: {plane1.callsign} летит НИЖЕ, чем {plane2.callsign}")

        except Exception as e:
            print(f"Ошибка выполнения: {e}")
    else:
        print("Ошибка подключения к API.")



