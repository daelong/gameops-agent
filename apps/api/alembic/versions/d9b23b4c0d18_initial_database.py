"""Create the games, reviews, and ingestion runs tables."""

import sqlalchemy as sa
from alembic import op

revision = "d9b23b4c0d18"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "games",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("steam_app_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("enabled", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.UniqueConstraint("steam_app_id", name="uq_games_steam_app_id"),
    )
    op.create_table(
        "reviews",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("game_id", sa.BigInteger(), nullable=False),
        sa.Column("external_review_id", sa.Text(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("language", sa.Text(), nullable=False),
        sa.Column("voted_up", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("content_hash", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["game_id"], ["games.id"], name="fk_reviews_game_id", ondelete="RESTRICT"
        ),
        sa.UniqueConstraint(
            "game_id", "external_review_id", name="uq_reviews_game_external_id"
        ),
    )
    op.create_index(
        "ix_reviews_game_language_created_at",
        "reviews",
        ["game_id", "language", "created_at"],
    )
    op.create_table(
        "ingestion_runs",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("game_id", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("cursor", sa.Text(), nullable=True),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("window_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("window_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("language", sa.Text(), nullable=True),
        sa.Column("review_filter", sa.Text(), nullable=True),
        sa.Column(
            "fetched_count", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "stored_count", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["game_id"],
            ["games.id"],
            name="fk_ingestion_runs_game_id",
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "status IN ('running', 'succeeded', 'failed')",
            name="ck_ingestion_runs_status",
        ),
        sa.CheckConstraint(
            "fetched_count >= 0 AND stored_count >= 0",
            name="ck_ingestion_runs_nonnegative_counts",
        ),
    )
    op.create_index(
        "ix_ingestion_runs_game_started_at", "ingestion_runs", ["game_id", "started_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_ingestion_runs_game_started_at", table_name="ingestion_runs")
    op.drop_table("ingestion_runs")
    op.drop_index("ix_reviews_game_language_created_at", table_name="reviews")
    op.drop_table("reviews")
    op.drop_table("games")
