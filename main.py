from geo_sky_client import GeoSkyClient

if __name__ == "__main__":
    client = GeoSkyClient()
    if client.connect():
        print("API доступны!")


