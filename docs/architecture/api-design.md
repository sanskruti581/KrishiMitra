# API Design Notes

Base prefix: `/api/v1`

## Auth and Identity

- `POST /auth/verify-otp`
- `GET /users/me`
- `PUT /users/me`

JWT bearer auth is used after OTP verification. Protected endpoints resolve the current user from the bearer token.

## Marketplace

- `POST /listings/`
- `GET /listings/`
- `GET /listings/{listing_id}`
- `PUT /listings/{listing_id}`
- `DELETE /listings/{listing_id}`
- `PATCH /listings/{listing_id}/media`

Listings support crop, district, and geo-radius filtering.

## Price Intelligence

- `POST /prices/ingest` (admin)
- `GET /prices/`
- `GET /prices/latest`
- `GET /prices/current`
- `GET /prices/trends`
- `GET /nearby-markets/`
- `GET /nearby-markets/map-context`

## Prediction and AI

- `POST /predict/`
- `GET /predict/`
- `POST /chat/grok`
- `POST /chat/messages`
- `GET /chat/messages`
- `GET /chat/conversations`

Prediction responses return a forecast window and a “best time to sell” recommendation.

## Orders and Ratings

- `POST /orders/`
- `GET /orders/`
- `GET /orders/{order_id}`
- `PATCH /orders/{order_id}/status`
- `POST /orders/{order_id}/payment-intent`
- `POST /ratings/`
- `GET /ratings/user/{user_id}`
- `GET /ratings/user/{user_id}/summary`

## Design Conventions

- Pydantic v2 response models are used consistently.
- Validation errors are surfaced as `4xx` responses where possible.
- Role-based authorization is centralized in dependency helpers.
