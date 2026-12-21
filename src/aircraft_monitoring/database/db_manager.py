from typing import Any, Optional

from psycopg2.extensions import connection


class DBManager:
    """Класс для получения данных из базы данных."""

    def __init__(self, *, db_connection: connection) -> None:
        """Получает подключение к базе данных."""

        self.connection = db_connection

    def get_countries_and_aeroplanes_count(self) -> list[tuple[Any, ...]]:
        """Получает список всех стран и количество самолетов в их воздушных пространствах."""

        query = """
            SELECT
                countries.name AS country,
                COUNT(aircrafts.id) AS aircraft_count
            FROM countries
            LEFT JOIN aircrafts
                ON countries.id = aircrafts.country_id
            GROUP BY countries.id, countries.name
            ORDER BY countries.name;
        """
        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                result: list[tuple[Any, ...]] = cursor.fetchall()

        return result

    def get_all_aeroplanes(self) -> list[tuple[Any, ...]]:
        """Получает список всех воздушных судов."""

        query = """
            SELECT *
            FROM aircrafts
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                result: list[tuple[Any, ...]] = cursor.fetchall()

        return result

    def get_avg_speed(self) -> Optional[float]:
        """Получает среднюю скорость по самолетам."""

        query = """
            SELECT AVG(velocity)
            FROM aircrafts
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                result = cursor.fetchone()

        return result[0] if result else None

    def get_aeroplanes_with_higher_speed(self) -> list[tuple[Any, ...]]:
        """Получает список всех самолетов, у которых скорость выше средней."""

        query = """
            SELECT *
            FROM aircrafts
            WHERE velocity > (
                SELECT AVG(velocity)
                FROM aircrafts
            )
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                result: list[tuple[Any, ...]] = cursor.fetchall()

        return result

    def get_aeroplanes_with_keyword(self, search: str) -> list[tuple[Any, ...]]:
        """Получает список всех самолетов, в позывном которых содержатся переданные в метод символы."""

        search_pattern = f"%{search}%"
        query = """
                SELECT *
                FROM aircrafts
                WHERE callsign ILIKE %s
            """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query, (search_pattern,))
                result: list[tuple[Any, ...]] = cursor.fetchall()

        return result
