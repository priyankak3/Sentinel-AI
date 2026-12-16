"""create tickets table

Revision ID: 1bc539b87cba
Revises: 
Create Date: 2026-10-16 23:02:48.072606

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1bc539b87cba'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tickets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("subject", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_tickets_id",
        "tickets",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_tickets_id", table_name="tickets")
    op.drop_table("tickets")