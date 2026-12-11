import os
from collections.abc import Iterator
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from secrets import randbelow

import pytest
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr
from sqlalchemy import delete, inspect, select
from sqlalchemy.exc import IntegrityError

from gameops.api.main import create_app
from gameops.db.models import Game, IngestionRun, Review
from gameops.db.session import Database

pytestmark = pytest.mark.integration


@pytest.fixture(scope="session")
def test_database_url() -> str:
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url:
        if os.environ.get("CI") == "true":
            pytest.fail(
                "TEST_DATABASE_URL is required for PostgreSQL integration tests in CI"
            )
        pytest.skip("set TEST_DATABASE_URL to run PostgreSQL integration tests")
    return database_url


@pytest.fixture(scope="session")
def database(test_database_url: str) -> Iterator[Database]:
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with pytest.MonkeyPatch.context() as env:
        env.setenv("DATABASE_URL", test_database_url)
        command.upgrade(config, "head")

    db = Database(SecretStr(test_database_url))
    try:
        yield db
    finally:
        db.engine.dispose()


@pytest.fixture
def game_ids(database: Database) -> Iterator[tuple[int, int]]:
    steam_app_id = 2_000_000_000 + randbelow(2_000_000_000)
    with database.sessions.begin() as session:
        first = Game(steam_app_id=steam_app_id, name="Synthetic game A")
        second = Game(steam_app_id=steam_app_id + 1, name="Synthetic game B")
        session.add_all([first, second])
        session.flush()
        ids = (first.id, second.id)

    try:
        yield ids
    finally:
        with database.sessions.begin() as session:
            session.execute(delete(IngestionRun).where(IngestionRun.game_id.in_(ids)))
            session.execute(delete(Review).where(Review.game_id.in_(ids)))
            session.execute(delete(Game).where(Game.id.in_(ids)))


def synthetic_review(game_id: int, external_review_id: str) -> Review:
    body = "Synthetic review about frame pacing."
    stamp = datetime(2026, 12, 10, tzinfo=UTC)
    return Review(
        game_id=game_id,
        external_review_id=external_review_id,
        text=body,
        language="english",
        voted_up=False,
        created_at=stamp,
        updated_at=stamp,
        content_hash=sha256(body.encode()).hexdigest(),
    )


def test_initial_migration_creates_tables(database: Database) -> None:
    tables = inspect(database.engine).get_table_names()

    assert {"alembic_version", "games", "reviews", "ingestion_runs"} <= set(tables)


def test_transaction_commits_reviews_and_run(
    database: Database, game_ids: tuple[int, int]
) -> None:
    first, second = game_ids
    with database.sessions.begin() as session:
        session.add_all(
            [synthetic_review(first, "review-1"), synthetic_review(second, "review-1")]
        )
        session.add(IngestionRun(game_id=first, status="running"))

    with database.sessions() as session:
        reviews = session.scalars(
            select(Review).where(Review.game_id.in_(game_ids))
        ).all()
        run = session.scalars(
            select(IngestionRun).where(IngestionRun.game_id == first)
        ).one()

    assert {(review.game_id, review.external_review_id) for review in reviews} == {
        (first, "review-1"),
        (second, "review-1"),
    }
    assert run.status == "running"
    assert run.fetched_count == 0


def test_duplicate_review_rolls_back_earlier_insert(
    database: Database, game_ids: tuple[int, int]
) -> None:
    first, _ = game_ids
    with pytest.raises(IntegrityError), database.sessions.begin() as session:
        session.add(synthetic_review(first, "review-1"))
        session.flush()
        session.add(synthetic_review(first, "review-1"))

    with database.sessions() as session:
        assert session.scalar(select(Review.id).where(Review.game_id == first)) is None


def test_duplicate_steam_app_id_is_rejected(
    database: Database, game_ids: tuple[int, int]
) -> None:
    first, _ = game_ids
    with pytest.raises(IntegrityError), database.sessions.begin() as session:
        game = session.scalars(select(Game).where(Game.id == first)).one()
        session.add(Game(steam_app_id=game.steam_app_id, name="Duplicate Steam app"))


def test_unknown_game_foreign_keys_are_rejected(database: Database) -> None:
    for orphan in (
        synthetic_review(-1, "orphan"),
        IngestionRun(game_id=-1, status="running"),
    ):
        with pytest.raises(IntegrityError), database.sessions.begin() as session:
            session.add(orphan)


@pytest.mark.anyio
async def test_readyz_with_postgresql(
    test_database_url: str, database: Database, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", test_database_url)
    app = create_app()
    transport = ASGITransport(app=app)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=transport, base_url="http://testserver") as client,
    ):
        response = await client.get("/readyz")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
