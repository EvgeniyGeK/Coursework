import requests
# Импортируем абстрактный класс из файла base_api.py
from Base_api import BaseAPIClient

class GeoSkyClient(BaseAPIClient):
    """Класс для работы с API Nominatim и OpenSky Network."""

    def __init__(self):
        self.nominatim_url = "https://openstreetmap.org"
        self.opensky_url = "https://opensky-network.org"
        self.headers = {"User-Agent": "CourseWork_AviationTracker_v1.0"}

    def connect(self) -> bool:
        try:
            res_geo = requests.get("https://openstreetmap.org", headers=self.headers, timeout=5)
            res_sky = requests.get(self.opensky_url, params={"lamin": 0, "lomin": 0, "lamax": 1, "lomax": 1}, timeout=5)
            return res_geo.status_code == 200 and res_sky.status_code == 200
        except requests.RequestException:
            return False

    def get_country_coordinates(self, country_name: str) -> dict:
        params = {"q": country_name, "format": "json", "limit": 1}
        response = requests.get(self.nominatim_url, params=params, headers=self.headers)
        response.raise_for_status()
        data = response.json()
        if not data:
            raise ValueError(f"Страна '{country_name}' не найдена.")
        bbox_raw = data[0]["boundingbox"]
        return {
            "lamin": float(bbox_raw[0]), "lamax": float(bbox_raw[1]),
            "lomin": float(bbox_raw[2]), "lomax": float(bbox_raw[3])
        }

    def get_aircraft_info(self, bbox: dict) -> list:
        params = {"lamin": bbox["lamin"], "lamax": bbox["lamax"], "lomin": bbox["lomin"], "lomax": bbox["lomax"]}
        response = requests.get(self.opensky_url, params=params)
        response.raise_for_status()
        data = response.json()
        if not data or "states" not in data or data["states"] is None:
            return []
        aircraft_list = []
        for state in data["states"]:
            aircraft_list.append({
                "icao24": state[0], "callsign": state[1].strip() if state[1] else "N/A",
                "origin_country": state[2], "longitude": state[5], "latitude": state[6],
                "altitude": state[7], "on_ground": state[8], "velocity": state[9]
            })
        return aircraft_list