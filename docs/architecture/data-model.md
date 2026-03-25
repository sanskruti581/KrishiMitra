# Data Model Summary

## Users

- `users`
- Roles: `farmer`, `buyer`, `admin`
- Stores phone identity, optional name, farm size, and optional geolocation.

## Listings

- `crop_listings`
- Linked to `users.farmer_id`
- Stores crop, district, quantity, unit, quality grade, expected price, photos, and optional geospatial point.

## Market Prices

- `market_prices`
- Daily mandi observations with crop, district, mandi name, price range, modal price, and source.

## Predictions

- `predictions`
- Forecast rows by crop, district, and target date.

## Orders

- `orders`
- Links buyer, farmer, and listing.
- Stores agreed price, quantity, payment id, and lifecycle status.

## Ratings

- `ratings`
- Post-trade reputation linked to an order.

## Chats

- `chats`
- Simple user-to-user messaging table storing sender, receiver, message body, and timestamp.
