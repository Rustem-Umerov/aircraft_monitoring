import time
from collections.abc import Iterable
from typing import Any

import requests


class NominatimClient:
    """Клиент для получения географических данных через Nominatim API."""

    def __init__(self) -> None:
        """Инициализирует настройки для запросов к Nominatim API."""

        self.base_url: str = "https://nominatim.openstreetmap.org/search"
        self.timeout: int = 5

        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "AircraftMonitoring/1.0 (rustem.umerov.00@yandex.ru)"})

    def get_country_data(self, country: str) -> list[dict[str, Any]]:
        """
        Получает географические данные одной страны.

        Args: country: Название страны.
        Returns: Список словарей с географическими данными.
        """

        try:
            params: dict[str, str | int] = {
                "q": country,
                "format": "jsonv2",
                "featureType": "country",
                "limit": 1,
                "accept-language": "en",
            }

            response = self.session.get(url=self.base_url, params=params, timeout=self.timeout)
            response.raise_for_status()

            data = response.json()

            # Проверяем, что ответ Nominatim является списком.
            if not isinstance(data, list):
                raise ValueError("Nominatim вернул неожиданный формат данных.")

            for country_data in data:
                # Проверяем тип каждого элемента списка.
                if not isinstance(country_data, dict):
                    raise ValueError("Данные о стране должны иметь формат словаря.")

                # Проверяем, что объект содержит данные о стране.
                if country_data.get("addresstype") != "country":
                    raise ValueError("Nominatim вернул объект, который не является страной.")

                # Получаем необходимые поля.
                lat = country_data.get("lat")
                lon = country_data.get("lon")
                boundingbox = country_data.get("boundingbox")

                # Проверяем наличие обязательных полей.
                if lat is None or lon is None or boundingbox is None:
                    raise ValueError("В ответе Nominatim отсутствуют обязательные поля.")

                # Проверяем структуру boundingbox.
                if not isinstance(boundingbox, list) or len(boundingbox) != 4:
                    raise ValueError("Некорректная структура boundingbox.")

                try:
                    # Преобразуем координаты в числа.
                    lat = float(lat)
                    lon = float(lon)
                    south, north, west, east = map(float, boundingbox)

                except (TypeError, ValueError) as error:
                    raise ValueError("Координаты Nominatim должны быть числовыми.") from error

                # Перезаписываем данные в типе float.
                country_data["lat"] = lat
                country_data["lon"] = lon
                country_data["boundingbox"] = [south, north, west, east]

                # Проверяем диапазоны широты и долготы.
                if not -90 <= lat <= 90:
                    raise ValueError("Широта должна находиться в диапазоне от -90 до 90.")

                if not -180 <= lon <= 180:
                    raise ValueError("Долгота должна находиться в диапазоне от -180 до 180.")

                # Проверяем диапазоны границ boundingbox.
                if not -90 <= south <= 90 or not -90 <= north <= 90:
                    raise ValueError("Некорректные границы широты в boundingbox.")

                if not -180 <= west <= 180 or not -180 <= east <= 180:
                    raise ValueError("Некорректные границы долготы в boundingbox.")

                # Проверяем порядок границ.
                if south > north:
                    raise ValueError("Неверный порядок широт в boundingbox.")

            return data

        except requests.exceptions.RequestException as error:
            raise RuntimeError(f"Не удалось получить данные о стране {country}: {error}") from error

        except ValueError as error:
            raise RuntimeError(f"Не удалось обработать ответ Nominatim для страны {country}: {error}") from error

        finally:
            time.sleep(1)

    def get_countries_data(self, countries: Iterable[str]) -> list[dict[str, Any]]:
        """
        Получает географические данные для списка стран.

        Args:
            countries: Итерируемый объект с названиями стран.
        Returns:
            Список словарей с географическими данными найденных стран.
        """

        countries_data: list[dict[str, Any]] = []

        for country in countries:
            try:
                country_data = self.get_country_data(country)
                if not country_data:
                    print(f"Страна {country} не найдена в Nominatim.")
                    continue

            except RuntimeError as error:
                print(error)
                continue

            countries_data.extend(country_data)

        return countries_data

    def close(self) -> None:
        """
        Закрывает HTTP-сессию.
        """

        self.session.close()

    def __enter__(self) -> "NominatimClient":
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
