#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

# Check tools
command -v mvn >/dev/null 2>&1 || {
    echo "Maven not found. Install with: sudo apt-get install -y maven"
    exit 1
}
command -v java >/dev/null 2>&1 || {
    echo "Java not found. Install with: sudo apt-get install -y openjdk-17-jdk"
    exit 1
}

# Make sure the JavaFX client knows where the API lives
export BACKEND_URL="${BACKEND_URL:-http://localhost:8000}"

echo "Backend URL: $BACKEND_URL"
echo "Starting JavaFX frontend..."

cd frontend
exec mvn javafx:run --batch-mode