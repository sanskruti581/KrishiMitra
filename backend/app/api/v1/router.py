from fastapi import APIRouter

from app.api.v1 import admin, auth, chat, listings, nearby_markets, orders, predict, prices, ratings, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(listings.router)
api_router.include_router(prices.router)
api_router.include_router(predict.router)
api_router.include_router(chat.router)
api_router.include_router(nearby_markets.router)
api_router.include_router(orders.router)
api_router.include_router(ratings.router)
api_router.include_router(users.router)
api_router.include_router(admin.router)
