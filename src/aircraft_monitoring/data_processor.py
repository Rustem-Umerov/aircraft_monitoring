from typing import Any


def process_countries_data(countries_data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Преобразует сырые данные Nominatim API в записи для таблицы countries.

    :param countries_data: Список словарей от Nominatim API.
    :return: Готовый список словарей.
    """

    processed_countries = []

    for country in countries_data:
        south, north, west, east = country["boundingbox"]

        country_data = {
            "name": country["name"],
            "latitude": country["lat"],
            "longitude": country["lon"],
            "south": south,
            "north": north,
            "west": west,
            "east": east,
        }
        processed_countries.append(country_data)

    return processed_countries


def process_aircrafts_data(aircrafts_data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Преобразует сырые данные OpenSky API в записи для таблицы aircrafts.

    :param aircrafts_data: Список словарей от OpenSky API.
    :return: Список подготовленных словарей с данными о самолётах.
    """

    processed_aircrafts = []

    for aircraft in aircrafts_data:
        country = aircraft["country"]

        aircrafts_list = aircraft["states"]
        if aircrafts_list:
            for state in aircrafts_list:
                (
                    icao24,
                    callsign,
                    origin_country,
                    time_position,
                    last_contact,
                    longitude,
                    latitude,
                    baro_altitude,
                    on_ground,
                    velocity,
                    true_track,
                    vertical_rate,
                    sensors,
                    geo_altitude,
                    squawk,
                    spi,
                    position_source,
                ) = state[:17]

                data = {
                    "icao24": icao24,
                    "callsign": callsign.strip() if callsign else None,
                    "origin_country": origin_country,
                    "longitude": longitude,
                    "latitude": latitude,
                    "baro_altitude": baro_altitude,
                    "velocity": velocity,
                    "true_track": true_track,
                    "vertical_rate": vertical_rate,
                    "on_ground": on_ground,
                    "country": country,
                }

                processed_aircrafts.append(data)

    return processed_aircrafts
