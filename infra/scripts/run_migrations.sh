#!/usr/bin/env sh
set -eu

echo "Running KrushiMitra database migrations..."
cd "$(dirname "$0")/../../backend"
python -m alembic upgrade head
echo "Migrations complete."
