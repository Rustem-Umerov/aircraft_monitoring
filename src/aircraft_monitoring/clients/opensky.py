import time
from typing import Any

import requests


class OpenSkyClient:
    """Клиент для получения данных о самолётах через OpenSky API."""

    def __init__(self) -> None:
        """Инициализирует настройки для запросов к OpenSky API."""

        self.base_url: str = "https://opensky-network.org/api/states/all"
        self.timeout: int = 10

        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "AircraftMonitoring/1.0 (rustem.umerov.00@yandex.ru)"})

    def get_aircraft_data(self, country_data: dict[str, Any]) -> dict[str, Any]:
        """
        Получает данные о самолётах в воздушном пространстве одной страны.

        :param country_data: Словарь с географическими данными страны.
        :return: Словарь с временной отметкой и данными о самолётах.
        """

        try:
            boundingbox = country_data.get("boundingbox")

            if not isinstance(boundingbox, (list, tuple)):
                raise TypeError("boundingbox должен быть списком или кортежем")
            if len(boundingbox) != 4:
                raise ValueError("boundingbox должен состоять из 4 элементов")
            if not all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in boundingbox):
                raise ValueError("Все элементы boundingbox должны быть числовыми")

            south, north, west, east = boundingbox

            if not -90 <= south <= 90 or not -90 <= north <= 90:
                raise ValueError("Широта должна находиться в диапазоне от -90 до 90.")

            if not -180 <= west <= 180 or not -180 <= east <= 180:
                raise ValueError("Долгота должна находиться в диапазоне от -180 до 180.")

            if south > north:
                raise ValueError("Неверный порядок широт в boundingbox.")

            params: dict[str, float] = {
                "lamin": south,
                "lamax": north,
                "lomin": west,
                "lomax": east,
            }

            try:
                response = self.session.get(url=self.base_url, params=params, timeout=self.timeout)
            finally:
                time.sleep(1)

            response.raise_for_status()

            data = response.json()

            # Проверяем тип ответа.
            if not isinstance(data, dict):
                raise ValueError("Ответ OpenSky должен быть словарём.")

            # Проверяем наличие обязательных ключей.
            if "time" not in data or "states" not in data:
                raise ValueError("В ответе OpenSky отсутствуют обязательные ключи.")

            # Проверяем временную отметку.
            if not isinstance(data["time"], int) or isinstance(data["time"], bool):
                raise ValueError("Поле time должно быть целым числом.")

            # Проверяем states.
            states = data["states"]

            if states is not None:
                if not isinstance(states, list):
                    raise ValueError("Поле states должно быть списком или None.")

                # Проверяем структуру данных каждого самолёта.
                for aircraft in states:
                    if not isinstance(aircraft, list):
                        raise ValueError("Данные каждого самолёта должны быть списком.")

                    if len(aircraft) not in (17, 18):
                        raise ValueError("Данные каждого самолёта должны содержать 17 или 18 элементов.")

            return data

        except requests.exceptions.RequestException as error:
            raise RuntimeError(f"Ошибка при запросе OpenSky API: {error}") from error

    def get_aircrafts_data(self, countries_data: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """
        Получает данные о самолётах в воздушном пространстве нескольких стран.

        :param countries_data: Список словарей с географическими данными стран.
        :return: Список словарей с данными о самолётах и соответствующих странах.
        """

        aircraft_data_result: list[dict[str, Any]] = []

        for country_data in countries_data:
            # Проверка страны. Если названия страны нет, то пропускаем.
            country_name = country_data.get("name")
            if not country_name:
                print("В данных страны отсутствует название.")
                continue

            try:
                aircraft_data = self.get_aircraft_data(country_data=country_data)

            except (RuntimeError, ValueError, TypeError) as error:
                print(f"Ошибка при обработке страны {country_name}: {error}")
                continue

            aircraft_data["country"] = country_name
            aircraft_data_result.append(aircraft_data)

        return aircraft_data_result

    def close(self) -> None:
        """
        Закрывает HTTP-сессию.
        """

        self.session.close()

    def __enter__(self) -> "OpenSkyClient":
        """
        Возвращает экземпляр клиента для работы с контекстным менеджером.
        """

        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: Any | None
    ) -> None:
        """
        Закрывает HTTP-сессию при выходе из контекстного менеджера.
        """

        self.close()
