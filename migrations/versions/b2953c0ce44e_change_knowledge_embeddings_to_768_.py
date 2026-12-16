"""change knowledge embeddings to 768 dimensions

Revision ID: b2953c0ce44e
Revises: 3bce56137cb6
Create Date: 2026-11-28 16:59:11.500121

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision: str = 'b2953c0ce44e'
down_revision: Union[str, Sequence[str], None] = '3bce56137cb6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("TRUNCATE TABLE knowledge_chunks")

    op.drop_column("knowledge_chunks", "embedding")

    op.add_column(
        "knowledge_chunks",
        sa.Column("embedding", Vector(768), nullable=False),
    )


def downgrade() -> None:
    """Downgrade schema."""
     # Downgrade also requires re-ingestion with the old model.
    op.execute("TRUNCATE TABLE knowledge_chunks")

    op.drop_column("knowledge_chunks", "embedding")

    op.add_column(
        "knowledge_chunks",
        sa.Column("embedding", Vector(384), nullable=False),
    )
