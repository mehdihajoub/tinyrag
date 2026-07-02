"""add source column

Revision ID: 1a97ed0843bd
Revises: 
Create Date: 2026-07-01 22:22:30.787271

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1a97ed0843bd'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("ALTER TABLE documents ADD COLUMN source TEXT")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE documents DROP COLUMN source")
