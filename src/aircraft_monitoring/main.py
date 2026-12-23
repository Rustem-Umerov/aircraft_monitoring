from collections.abc import Callable
from contextlib import closing
from typing import Any

import psycopg2

from aircraft_monitoring.clients.nominatim import NominatimClient
from aircraft_monitoring.clients.opensky import OpenSkyClient
from aircraft_monitoring.data_loader import DataLoader
from aircraft_monitoring.data_processor import process_aircrafts_data, process_countries_data
from aircraft_monitoring.database.db_creator import (
    create_database,
    create_tables,
    get_db_config,
)
from aircraft_monitoring.database.db_manager import DBManager

COUNTRIES = (
    "Germany",
    "France",
    "Spain",
    "Italy",
    "Poland",
    "Finland",
    "Sweden",
    "Norway",
    "Austria",
    "Portugal",
)

MENU = {
    1: "Количество самолётов по странам",
    2: "Все воздушные суда",
    3: "Средняя скорость самолётов",
    4: "Самолёты быстрее средней скорости",
    5: "Поиск по позывному",
    0: "Выход",
}


def get_countries_data() -> list[dict[str, Any]]:
    """Получает исходные данные о странах из Nominatim API."""

    with NominatimClient() as nominatim:
        return nominatim.get_countries_data(COUNTRIES)


def get_prepared_countries_data(countries_data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Обрабатывает и нормализует данные о странах."""

    return process_countries_data(countries_data)


def get_prepared_aircrafts_data(countries_data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Получает и нормализует данные о самолётах из OpenSky API."""

    with OpenSkyClient() as opensky:
        aircrafts_data = opensky.get_aircrafts_data(countries_data)

    return process_aircrafts_data(aircrafts_data)


def show_menu() -> int:
    """Отображает меню и возвращает выбранный пункт."""

    print()
    print("===================================")
    print("........AIRCRAFT MONITORING........")
    print("===================================")
    print()

    for key, value in MENU.items():
        print(f"{key}: {value}")

    while True:
        user_input = input("Выберите номер действия: ").strip()

        if user_input.isdigit():
            choice = int(user_input)

            if choice in MENU:
                return choice

        print("Неправильный ввод. Введите номер действия из меню.")


def handle_user_choice(
    *,
    choice: int,
    actions: dict[int, Callable[..., Any]],
) -> None:
    """
    Выполняет действие в зависимости от выбора пользователя.

    :param choice: Номер выбранного пункта меню.
    :param actions: Словарь с методами DBManager.
    """
    if choice == 3:
        avg_speed = actions[choice]()
        if avg_speed is None:
            result = "Нет данных для расчёта средней скорости."
        else:
            result = f"Средняя скорость всех самолётов: {avg_speed:.2f}"

    elif choice == 5:
        keyword = input("Введите позывной: ").strip()
        result = actions[choice](keyword)

    else:
        result = actions[choice]()

    print(result)


def load_data(data_loader: DataLoader) -> None:
    """
    Получает, обрабатывает и загружает данные о странах и самолётах в БД.

    :param data_loader: Экземпляр класса DataLoader для загрузки данных.
    """

    countries_data = get_countries_data()

    prepared_countries_data = get_prepared_countries_data(countries_data)
    prepared_aircrafts_data = get_prepared_aircrafts_data(countries_data)

    data_loader.load_countries(prepared_countries_data)
    data_loader.load_aircrafts(prepared_aircrafts_data)


def main() -> None:
    """Запускает приложение и организует взаимодействие с пользователем."""

    db_config = get_db_config()

    create_database(db_config)
    create_tables(db_config)

    with closing(psycopg2.connect(**db_config)) as conn:
        data_loader = DataLoader(db_connection=conn)

        if data_loader.is_data_missing():
            print("В базе данных отсутствуют необходимые данные. Выполняется загрузка...")
            load_data(data_loader)

        else:
            while True:
                user_input = input("Хотите обновить данные в базе данных? (да/нет): ").strip().lower()

                if user_input == "да":
                    print("База данных обновляется. Выполняется загрузка...")
                    load_data(data_loader)
                    break

                elif user_input == "нет":
                    break

                print("Введите 'да' или 'нет'.")

        db_manager = DBManager(db_connection=conn)

        actions: dict[int, Callable[..., Any]] = {
            1: db_manager.get_countries_and_aeroplanes_count,
            2: db_manager.get_all_aeroplanes,
            3: db_manager.get_avg_speed,
            4: db_manager.get_aeroplanes_with_higher_speed,
            5: db_manager.get_aeroplanes_with_keyword,
        }

        while True:
            choice = show_menu()

            if choice == 0:
                print("До свидания!")
                break

            handle_user_choice(choice=choice, actions=actions)


if __name__ == "__main__":
    main()
