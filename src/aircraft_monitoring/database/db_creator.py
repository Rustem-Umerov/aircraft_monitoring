import os
from contextlib import closing
from pathlib import Path
from typing import Any

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")


def get_db_config() -> dict[str, Any]:
    """Получает настройки подключения к PostgreSQL из .env."""

    required_variables = ("DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD", "DB_NAME")
    config = {key: os.getenv(key) for key in required_variables}

    missing_variables = [key for key, value in config.items() if not value]
    if missing_variables:
        raise ValueError(f"В файле .env отсутствуют настройки: {', '.join(missing_variables)}")

    try:
        port = int(config["DB_PORT"] or 5432)
    except ValueError as e:
        raise ValueError(f"DB_PORT должен быть числом, получено: {config['DB_PORT']}") from e

    return {
        "host": config["DB_HOST"],
        "port": port,
        "user": config["DB_USER"],
        "password": config["DB_PASSWORD"],
        "dbname": config["DB_NAME"],
    }


def create_database(db_config: dict[str, Any]) -> None:
    """
    Создаёт базу данных, если она ещё не существует.

    :param db_config: Словарь с настройками из .env.
    """

    admin_config = db_config.copy()
    admin_config["dbname"] = "postgres"

    with closing(psycopg2.connect(**admin_config)) as connection:
        connection.autocommit = True

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (db_config["dbname"],),
            )

            if cursor.fetchone() is None:
                cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_config["dbname"])))
                print(f"База данных {db_config['dbname']} создана.")
            else:
                print(f"База данных {db_config['dbname']} уже существует.")


def create_tables(db_config: dict[str, Any]) -> None:
    """
    Создаёт таблицы на основе schema.sql.

    :param db_config: Словарь с настройками из .env.
    """

    schema_path = Path(__file__).with_name("schema.sql")
    schema = schema_path.read_text(encoding="utf-8")

    with closing(psycopg2.connect(**db_config)) as connection:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(schema)

    print("Таблицы успешно созданы или уже существуют.")


def main() -> None:
    """Создаёт базу данных и таблицы."""

    db_config = get_db_config()

    create_database(db_config)
    create_tables(db_config)


if __name__ == "__main__":
    main()
