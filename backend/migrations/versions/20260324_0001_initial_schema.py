"""initial schema

Revision ID: 20260324_0001
Revises:
Create Date: 2026-03-24 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geometry
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260324_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")

    user_role = sa.Enum("farmer", "buyer", "admin", name="user_role")
    quantity_unit = sa.Enum("kg", "quintal", "ton", name="quantity_unit")
    quality_grade = sa.Enum("A", "B", "C", name="quality_grade")
    listing_status = sa.Enum("active", "negotiated", "sold", "cancelled", name="listing_status")
    order_status = sa.Enum(
        "pending",
        "accepted",
        "rejected",
        "paid",
        "completed",
        "cancelled",
        name="order_status",
    )

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("name", sa.String(length=120), nullable=True),
        sa.Column("location_lat", sa.Float(), nullable=True),
        sa.Column("location_long", sa.Float(), nullable=True),
        sa.Column("location_geom", Geometry("POINT", srid=4326), nullable=True),
        sa.Column("farm_size", sa.Float(), nullable=True),
        sa.Column("aadhaar_hash", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_users_phone", "users", ["phone"], unique=True)
    op.create_index("ix_users_role", "users", ["role"], unique=False)
    op.execute("CREATE INDEX IF NOT EXISTS idx_users_location_geom ON users USING GIST (location_geom)")

    op.create_table(
        "crop_listings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("farmer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("crop_name", sa.String(length=80), nullable=False),
        sa.Column("variety", sa.String(length=120), nullable=True),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("unit", quantity_unit, nullable=False),
        sa.Column("quality_grade", quality_grade, nullable=False),
        sa.Column("expected_price", sa.Float(), nullable=False),
        sa.Column("photos_urls", postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column("location_lat", sa.Float(), nullable=True),
        sa.Column("location_long", sa.Float(), nullable=True),
        sa.Column("location_geom", Geometry("POINT", srid=4326), nullable=True),
        sa.Column("status", listing_status, nullable=False),
        sa.Column("harvest_date", sa.Date(), nullable=True),
        sa.Column("description", sa.String(length=1000), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["farmer_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_crop_listings_farmer_id", "crop_listings", ["farmer_id"], unique=False)
    op.create_index("ix_crop_listings_crop_name", "crop_listings", ["crop_name"], unique=False)
    op.create_index("ix_crop_listings_quality_grade", "crop_listings", ["quality_grade"], unique=False)
    op.create_index("ix_crop_listings_expected_price", "crop_listings", ["expected_price"], unique=False)
    op.create_index("ix_crop_listings_status", "crop_listings", ["status"], unique=False)
    op.execute("CREATE INDEX IF NOT EXISTS idx_crop_listings_location_geom ON crop_listings USING GIST (location_geom)")

    op.create_table(
        "market_prices",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=False),
        sa.Column("mandi_name", sa.String(length=150), nullable=False),
        sa.Column("crop", sa.String(length=80), nullable=False),
        sa.Column("min_price", sa.Float(), nullable=False),
        sa.Column("max_price", sa.Float(), nullable=False),
        sa.Column("modal_price", sa.Float(), nullable=False),
        sa.Column("arrival_qty", sa.Float(), nullable=True),
        sa.Column("source", sa.String(length=80), nullable=True),
    )
    op.create_index("ix_market_prices_date", "market_prices", ["date"], unique=False)
    op.create_index("ix_market_prices_state", "market_prices", ["state"], unique=False)
    op.create_index("ix_market_prices_district", "market_prices", ["district"], unique=False)
    op.create_index("ix_market_prices_mandi_name", "market_prices", ["mandi_name"], unique=False)
    op.create_index("ix_market_prices_crop", "market_prices", ["crop"], unique=False)
    op.create_index("ix_market_prices_modal_price", "market_prices", ["modal_price"], unique=False)
    op.create_index(
        "ix_market_prices_crop_district_date",
        "market_prices",
        ["crop", "district", "date"],
        unique=False,
    )

    op.create_table(
        "predictions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("crop", sa.String(length=80), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=False),
        sa.Column("predicted_for_date", sa.Date(), nullable=False),
        sa.Column("predicted_modal_price", sa.Float(), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=True),
        sa.Column("model_version", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_predictions_crop", "predictions", ["crop"], unique=False)
    op.create_index("ix_predictions_district", "predictions", ["district"], unique=False)
    op.create_index("ix_predictions_predicted_for_date", "predictions", ["predicted_for_date"], unique=False)
    op.create_index(
        "ix_predictions_crop_district_predicted_for_date",
        "predictions",
        ["crop", "district", "predicted_for_date"],
        unique=False,
    )

    op.create_table(
        "orders",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("listing_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("buyer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("farmer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("agreed_price", sa.Float(), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("status", order_status, nullable=False),
        sa.Column("payment_id", sa.String(length=150), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["listing_id"], ["crop_listings.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["buyer_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["farmer_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_orders_listing_id", "orders", ["listing_id"], unique=False)
    op.create_index("ix_orders_buyer_id", "orders", ["buyer_id"], unique=False)
    op.create_index("ix_orders_farmer_id", "orders", ["farmer_id"], unique=False)
    op.create_index("ix_orders_status", "orders", ["status"], unique=False)
    op.create_index("ix_orders_payment_id", "orders", ["payment_id"], unique=False)

    op.create_table(
        "chats",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("sender_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("receiver_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("message_type", sa.String(length=30), nullable=False, server_default="text"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["sender_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["receiver_id"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_chats_sender_id", "chats", ["sender_id"], unique=False)
    op.create_index("ix_chats_receiver_id", "chats", ["receiver_id"], unique=False)

    op.create_table(
        "ratings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reviewer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reviewee_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("role_context", sa.String(length=30), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["reviewer_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["reviewee_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_ratings_order_id", "ratings", ["order_id"], unique=False)
    op.create_index("ix_ratings_reviewer_id", "ratings", ["reviewer_id"], unique=False)
    op.create_index("ix_ratings_reviewee_id", "ratings", ["reviewee_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_ratings_reviewee_id", table_name="ratings")
    op.drop_index("ix_ratings_reviewer_id", table_name="ratings")
    op.drop_index("ix_ratings_order_id", table_name="ratings")
    op.drop_table("ratings")

    op.drop_index("ix_chats_receiver_id", table_name="chats")
    op.drop_index("ix_chats_sender_id", table_name="chats")
    op.drop_table("chats")

    op.drop_index("ix_orders_payment_id", table_name="orders")
    op.drop_index("ix_orders_status", table_name="orders")
    op.drop_index("ix_orders_farmer_id", table_name="orders")
    op.drop_index("ix_orders_buyer_id", table_name="orders")
    op.drop_index("ix_orders_listing_id", table_name="orders")
    op.drop_table("orders")

    op.drop_index("ix_predictions_crop_district_predicted_for_date", table_name="predictions")
    op.drop_index("ix_predictions_predicted_for_date", table_name="predictions")
    op.drop_index("ix_predictions_district", table_name="predictions")
    op.drop_index("ix_predictions_crop", table_name="predictions")
    op.drop_table("predictions")

    op.drop_index("ix_market_prices_crop_district_date", table_name="market_prices")
    op.drop_index("ix_market_prices_modal_price", table_name="market_prices")
    op.drop_index("ix_market_prices_crop", table_name="market_prices")
    op.drop_index("ix_market_prices_mandi_name", table_name="market_prices")
    op.drop_index("ix_market_prices_district", table_name="market_prices")
    op.drop_index("ix_market_prices_state", table_name="market_prices")
    op.drop_index("ix_market_prices_date", table_name="market_prices")
    op.drop_table("market_prices")

    op.execute("DROP INDEX IF EXISTS idx_crop_listings_location_geom")
    op.drop_index("ix_crop_listings_status", table_name="crop_listings")
    op.drop_index("ix_crop_listings_expected_price", table_name="crop_listings")
    op.drop_index("ix_crop_listings_quality_grade", table_name="crop_listings")
    op.drop_index("ix_crop_listings_crop_name", table_name="crop_listings")
    op.drop_index("ix_crop_listings_farmer_id", table_name="crop_listings")
    op.drop_table("crop_listings")

    op.execute("DROP INDEX IF EXISTS idx_users_location_geom")
    op.drop_index("ix_users_role", table_name="users")
    op.drop_index("ix_users_phone", table_name="users")
    op.drop_table("users")

