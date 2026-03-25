# KrushiMitra

AI-powered direct farmer-to-market trading platform focused on Maharashtra, India.

## Tech Stack

- **Mobile**: Flutter 3.24+, Riverpod, Hive/SQLite, Firebase, Google Maps, Razorpay
- **Backend**: FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL 16 + PostGIS
- **ML**: Pandas, NumPy, scikit-learn, XGBoost, TensorFlow (LSTM fallback)
- **AI Assistant**: xAI Grok API (OpenAI-compatible client)
- **Infra**: Docker Compose, healthchecks, persistent volumes

## Monorepo Layout

- `backend/` API server, data models, migrations, services
- `mobile/` Flutter app (feature-first clean architecture)
- `ml/` notebooks and model pipelines
- `infra/` infrastructure scripts and SQL init
- `docs/` architecture, product, and API docs

## Quick Start

1. Copy env templates:
   - Root: `.env.example -> .env`
   - Backend: `backend/.env.example -> backend/.env`
2. Start local services:
   - `docker compose up --build`
3. Run database migrations:
   - `cd backend`
   - `alembic upgrade head`
4. Start backend dev server (optional outside docker):
   - `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
5. Start Flutter app:
   - `cd mobile`
   - `flutter pub get`
   - `flutter run`

## API Docs

- Swagger: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Notes

- Keep all keys in `.env` files only (never commit real secrets).
- OTP/Firebase, Razorpay, Grok, Google Maps are scaffolded with placeholders.
