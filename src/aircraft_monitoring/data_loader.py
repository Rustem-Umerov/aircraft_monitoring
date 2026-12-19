from typing import Any

import psycopg2


class DataLoader:
    """Класс для загрузки данных в базу данных."""

    def __init__(self, *, db_config: dict[str, Any]) -> None:
        """Создаёт подключение к базе данных."""

        self.connection = psycopg2.connect(**db_config)

    def load_countries(self, countries_data: list[dict[str, Any]]) -> None:
        """
        Загружает данные о странах в базу данных.

        :param countries_data: Список словарей с данными о странах.
        """

        query = """
            INSERT INTO countries (
                name, latitude, longitude, south, north, west, east
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (name) DO NOTHING;
        """

        with self.connection as connection:
            with connection.cursor() as cursor:

                for country in countries_data:
                    cursor.execute(
                        query,
                        (
                            country["name"],
                            country["latitude"],
                            country["longitude"],
                            country["south"],
                            country["north"],
                            country["west"],
                            country["east"],
                        ),
                    )

    def load_aircrafts(self, aircrafts_data: list[dict[str, Any]]) -> None:
        """
        Загружает данные о самолётах в базу данных.

        :param aircrafts_data: Список словарей с данными о самолетах.
        """

        query = """
                INSERT INTO aircrafts (
                icao24,
                callsign,
                origin_country,
                longitude,
                latitude,
                baro_altitude,
                velocity,
                true_track,
                vertical_rate,
                on_ground,
                country_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (icao24, country_id) DO UPDATE SET
                callsign = EXCLUDED.callsign,
                origin_country = EXCLUDED.origin_country,
                longitude = EXCLUDED.longitude,
                latitude = EXCLUDED.latitude,
                baro_altitude = EXCLUDED.baro_altitude,
                velocity = EXCLUDED.velocity,
                true_track = EXCLUDED.true_track,
                vertical_rate = EXCLUDED.vertical_rate,
                on_ground = EXCLUDED.on_ground;
        """

        with self.connection as connection:
            with connection.cursor() as cursor:

                for aircraft in aircrafts_data:
                    cursor.execute(
                        "SELECT id FROM countries WHERE name = %s",
                        (aircraft["country"],),
                    )

                    result = cursor.fetchone()
                    if result is None:
                        print(f"Страна {aircraft['country']} не найдена в базе данных.")
                        continue
                    country_id = result[0]

                    cursor.execute(
                        query,
                        (
                            aircraft["icao24"],
                            aircraft["callsign"],
                            aircraft["origin_country"],
                            aircraft["longitude"],
                            aircraft["latitude"],
                            aircraft["baro_altitude"],
                            aircraft["velocity"],
                            aircraft["true_track"],
                            aircraft["vertical_rate"],
                            aircraft["on_ground"],
                            country_id,
                        ),
                    )

    def close(self) -> None:
        """Закрывает соединение с базой данных."""

        self.connection.close()

    def __enter__(self) -> "DataLoader":
        """Возвращает объект DataLoader для использования в контекстном менеджере."""

        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Закрывает соединение с базой данных при выходе из контекстного менеджера."""

        self.close()
