from __future__ import annotations

import os
import sys
from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://krushi:krushi@localhost:5432/krushimitra_test")
os.environ.setdefault("ALEMBIC_DATABASE_URL", "postgresql+psycopg://krushi:krushi@localhost:5432/krushimitra_test")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("OTP_PROVIDER", "mock")
os.environ.setdefault("MOCK_OTP", "123456")
