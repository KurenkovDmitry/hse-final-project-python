"""Для фоновых статусов."""

from collections.abc import Sequence
import sqlalchemy as sa
from alembic import op

revision: str = "0002_student_cache_revision"
down_revision: str | None = "0001_create_students"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Создание таблицы."""
    op.create_table(
        "student_revision",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("version", sa.String(32), nullable=False),
    )


def downgrade() -> None:
    """Убрать таблицу."""
    op.drop_table("student_revision")
