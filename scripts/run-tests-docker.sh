#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

IMAGE_NAME="local-ci-tests"
TARGET="${1:-all}"

echo "Building test image..."
docker build -f docker/Dockerfile.test -t "$IMAGE_NAME" .

echo "Running tests in container..."

docker run --rm \
    -v "$(pwd):/workspace" \
    -w /workspace \
    "$IMAGE_NAME" "$TARGET"