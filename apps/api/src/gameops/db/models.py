from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Text,
    UniqueConstraint,
    func,
    text,
    true,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Game(Base):
    __tablename__ = "games"
    __table_args__ = (UniqueConstraint("steam_app_id", name="uq_games_steam_app_id"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    steam_app_id: Mapped[int] = mapped_column(BigInteger)
    name: Mapped[str] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(server_default=true())


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint(
            "game_id", "external_review_id", name="uq_reviews_game_external_id"
        ),
        Index(
            "ix_reviews_game_language_created_at", "game_id", "language", "created_at"
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    game_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("games.id", name="fk_reviews_game_id", ondelete="RESTRICT"),
    )
    external_review_id: Mapped[str] = mapped_column(Text)
    text: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(Text)
    voted_up: Mapped[bool]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    content_hash: Mapped[str] = mapped_column(Text)


class IngestionRun(Base):
    __tablename__ = "ingestion_runs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('running', 'succeeded', 'failed')",
            name="ck_ingestion_runs_status",
        ),
        CheckConstraint(
            "fetched_count >= 0 AND stored_count >= 0",
            name="ck_ingestion_runs_nonnegative_counts",
        ),
        Index("ix_ingestion_runs_game_started_at", "game_id", "started_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    game_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("games.id", name="fk_ingestion_runs_game_id", ondelete="RESTRICT"),
    )
    status: Mapped[str] = mapped_column(Text)
    cursor: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    window_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    window_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    language: Mapped[str | None] = mapped_column(Text)
    review_filter: Mapped[str | None] = mapped_column(Text)
    fetched_count: Mapped[int] = mapped_column(server_default=text("0"))
    stored_count: Mapped[int] = mapped_column(server_default=text("0"))
