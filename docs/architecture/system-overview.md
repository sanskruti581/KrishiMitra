# KrushiMitra System Overview

KrushiMitra is a monorepo for a farmer-first trading platform focused on Maharashtra.

## Runtime Layers

- `backend/`: FastAPI application with SQLAlchemy, Postgres, PostGIS, JWT auth, marketplace APIs, mandi prices, prediction APIs, chat, orders, payments, and ratings.
- `mobile/`: Flutter client intended for Marathi-first usage with large touch targets and simple flows.
- `ml/`: Data preparation, feature engineering, XGBoost training, LSTM fallback training, artifact export, and notebooks for iterative analysis.
- `infra/`: Docker Compose, database initialization SQL, local bootstrap scripts, and demo seed tooling.

## Core User Flows

- Farmer signs in with OTP, creates crop listings, chats with buyers, checks mandi prices and AI recommendations, and tracks orders.
- Buyer signs in, discovers listings, negotiates through chat, places orders, completes payment, and rates the trade.
- Admin can ingest mandi price rows, inspect the marketplace, and manage protected endpoints through role-based guards.

## Backend Highlights

- Async FastAPI app with modular `api`, `services`, `schemas`, `db`, `jobs`, and `ml` packages.
- PostGIS-backed listing and nearby-market search.
- Prediction flow that combines stored forecasts with a fallback forecast window and “best time to sell” recommendation.
- Grok assistant endpoint designed to enrich responses with live price and prediction context.

## Current External Integrations

- Firebase OTP verification is supported through env-based configuration.
- Razorpay payment intent creation is supported, with a safe mock fallback when keys are placeholders.
- Google Maps URLs are generated for nearby market context; static map URLs require a configured API key.
- xAI Grok calls are supported through an OpenAI-compatible chat-completions interface, with a local fallback when credentials are not configured.
