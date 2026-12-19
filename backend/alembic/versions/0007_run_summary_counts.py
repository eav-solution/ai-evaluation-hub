"""count scored and errored rows per run summary

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-19

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_STATS = ("mean", "min", "max", "p50")


def upgrade() -> None:
    # A metric that errored on every row keeps a summary with no statistics.
    for name in _STATS:
        op.alter_column("run_summaries", name, existing_type=sa.Float(), nullable=True)
    op.add_column("run_summaries", sa.Column("scored_count", sa.Integer(), nullable=True))
    op.add_column("run_summaries", sa.Column("errored_count", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("run_summaries", "errored_count")
    op.drop_column("run_summaries", "scored_count")
    op.execute("DELETE FROM run_summaries WHERE mean IS NULL")
    for name in _STATS:
        op.alter_column("run_summaries", name, existing_type=sa.Float(), nullable=False)
