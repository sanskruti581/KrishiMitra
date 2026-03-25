"""add district to crop listings

Revision ID: 20260324_0002
Revises: 20260324_0001
Create Date: 2026-03-24 00:20:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "20260324_0002"
down_revision: Union[str, None] = "20260324_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("crop_listings", sa.Column("district", sa.String(length=100), nullable=True))
    op.create_index("ix_crop_listings_district", "crop_listings", ["district"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_crop_listings_district", table_name="crop_listings")
    op.drop_column("crop_listings", "district")
