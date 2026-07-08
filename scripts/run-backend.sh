#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if docker compose version >/dev/null 2>&1; then
    COMPOSE="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
    COMPOSE="docker-compose"
else
    echo "Neither 'docker compose' nor 'docker-compose' is installed."
    echo "Install with: sudo apt-get install -y docker-compose-plugin"
    exit 1
fi

echo "Starting backend + Postgres via $COMPOSE..."
$COMPOSE up --build "$@"