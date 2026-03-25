from __future__ import annotations

import asyncio
from datetime import date, timedelta
from pathlib import Path
import sys
from uuid import uuid4

from sqlalchemy import delete, select

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.models.chat import ChatMessage
from app.db.models.crop_listing import CropListing, ListingStatus, QualityGrade, QuantityUnit
from app.db.models.market_price import MarketPrice
from app.db.models.order import Order, OrderStatus
from app.db.models.prediction import Prediction
from app.db.models.rating import Rating
from app.db.models.user import User, UserRole
from app.db.session import AsyncSessionLocal


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        for model in (Rating, ChatMessage, Order, Prediction, MarketPrice, CropListing, User):
            await session.execute(delete(model))
        await session.commit()

        farmer = User(phone="+919800000001", role=UserRole.farmer, name="Suresh Patil", farm_size=3.5)
        buyer = User(phone="+919800000002", role=UserRole.buyer, name="Anita Traders")
        admin = User(phone="+919800000003", role=UserRole.admin, name="Krushi Admin")
        session.add_all([farmer, buyer, admin])
        await session.flush()

        listing = CropListing(
            farmer_id=farmer.id,
            crop_name="Onion",
            district="Ahilyanagar",
            variety="N-53",
            quantity=1800.0,
            unit=QuantityUnit.kg,
            quality_grade=QualityGrade.a,
            expected_price=2450.0,
            photos_urls=["/media/listings/demo-onion-1.jpg"],
            location_lat=19.0948,
            location_long=74.7480,
            status=ListingStatus.active,
            harvest_date=date.today() - timedelta(days=2),
            description="Fresh storage onion lot ready for dispatch.",
        )
        session.add(listing)
        await session.flush()

        today = date.today()
        for offset, price in enumerate([2280, 2320, 2360, 2400, 2430, 2460, 2490]):
            market_date = today - timedelta(days=6 - offset)
            session.add(
                MarketPrice(
                    date=market_date,
                    state="Maharashtra",
                    district="Ahilyanagar",
                    mandi_name="Rahuri",
                    crop="Onion",
                    min_price=price - 120,
                    max_price=price + 140,
                    modal_price=price,
                    arrival_qty=110 + (offset * 5),
                    source="demo-seed",
                )
            )

        prediction = Prediction(
            crop="Onion",
            district="Ahilyanagar",
            predicted_for_date=today + timedelta(days=1),
            predicted_modal_price=2520.0,
            confidence_score=0.79,
            model_version="demo-seed-v1",
        )
        session.add(prediction)
        await session.flush()

        order = Order(
            listing_id=listing.id,
            buyer_id=buyer.id,
            farmer_id=farmer.id,
            agreed_price=2500.0,
            quantity=500.0,
            status=OrderStatus.completed,
            payment_id=f"pay_{uuid4().hex[:10]}",
        )
        session.add(order)
        await session.flush()

        session.add(
            Rating(
                order_id=order.id,
                reviewer_id=buyer.id,
                reviewee_id=farmer.id,
                score=5,
                comment="Good quality and timely delivery.",
                role_context="buyer_to_farmer",
            )
        )
        session.add(
            ChatMessage(
                sender_id=buyer.id,
                receiver_id=farmer.id,
                message="Can you dispatch 500 kg tomorrow morning?",
                message_type="text",
            )
        )
        await session.commit()

        print("Demo data seeded successfully.")
        print(f"Farmer phone: {farmer.phone}")
        print(f"Buyer phone: {buyer.phone}")
        print(f"Admin phone: {admin.phone}")


if __name__ == "__main__":
    asyncio.run(seed())
