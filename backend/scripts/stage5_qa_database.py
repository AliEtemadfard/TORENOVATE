"""Create or remove the disposable PostgreSQL database used by Stage 5 QA."""

import argparse

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.core.config import get_settings

DATABASE_NAME = "torenovate_stage5_qa"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["create", "drop"])
    args = parser.parse_args()

    configured = make_url(get_settings().database_url or "")
    if not configured.drivername.startswith("postgresql"):
        raise RuntimeError("Stage 5 QA database requires PostgreSQL")
    engine = create_engine(configured.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with engine.connect() as connection:
        exists = connection.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": DATABASE_NAME}
        ).scalar()
        if args.action == "create":
            if exists:
                raise RuntimeError(f"Disposable database {DATABASE_NAME!r} already exists")
            connection.exec_driver_sql(f'CREATE DATABASE "{DATABASE_NAME}"')
            print(f"Created disposable database {DATABASE_NAME}.")
        else:
            if not exists:
                print(f"Disposable database {DATABASE_NAME} is already absent.")
                return
            connection.execute(
                text(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE datname = :name AND pid <> pg_backend_pid()"
                ),
                {"name": DATABASE_NAME},
            )
            connection.exec_driver_sql(f'DROP DATABASE "{DATABASE_NAME}"')
            print(f"Removed disposable database {DATABASE_NAME}.")
    engine.dispose()


if __name__ == "__main__":
    main()
