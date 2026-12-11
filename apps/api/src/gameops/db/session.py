from pydantic import SecretStr
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError, DBAPIError, TimeoutError
from sqlalchemy.orm import sessionmaker


class Database:
    def __init__(self, database_url: SecretStr) -> None:
        try:
            url = make_url(database_url.get_secret_value())
        except (ArgumentError, ValueError):
            raise ValueError("DATABASE_URL must be a PostgreSQL psycopg URL") from None
        if url.drivername != "postgresql+psycopg":
            raise ValueError("DATABASE_URL must use the postgresql+psycopg driver")

        self.engine = create_engine(
            url,
            pool_pre_ping=True,
            pool_timeout=2,
            connect_args={"connect_timeout": 2},
        )
        self.sessions = sessionmaker(self.engine)

    def is_ready(self) -> bool:
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
        except (DBAPIError, TimeoutError):
            return False
        return True
