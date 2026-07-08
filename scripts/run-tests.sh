#!/usr/bin/env bash
set -euo pipefail

# Always run from the project root regardless of where the script is invoked
cd "$(dirname "$0")/.."

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PYTHON_EXIT=0
JAVA_EXIT=0

TARGET="${1:-all}"

run_python_tests() {
    echo -e "${YELLOW}=== Running Python tests ===${NC}"

    if ! command -v python3 >/dev/null 2>&1; then
        echo -e "${RED}python3 not found${NC}"
        return 1
    fi

    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi

    venv/bin/python3 -m pip install --upgrade pip >/dev/null
    venv/bin/pip install pytest pytest-cov >/dev/null
    if [ -f requirements.txt ]; then
        venv/bin/pip install -r requirements.txt >/dev/null
    fi

    PYTHONPATH=backend/src venv/bin/pytest \
        --cov=backend/src \
        --cov-report=term-missing \
        --tb=short \
        -v \
        backend/test
    local status=$?

    return $status
}

run_java_tests() {
    echo -e "${YELLOW}=== Running Java/Maven tests ===${NC}"

    if [ ! -d "frontend" ]; then
        echo -e "${RED}frontend/ directory not found${NC}"
        return 1
    fi
    if ! command -v mvn >/dev/null 2>&1; then
        echo -e "${RED}maven not found${NC}"
        return 1
    fi

    (cd frontend && mvn test --batch-mode --fail-at-end)
}

if [[ "$TARGET" == "python" || "$TARGET" == "all" ]]; then
    run_python_tests || PYTHON_EXIT=$?
fi

if [[ "$TARGET" == "java" || "$TARGET" == "all" ]]; then
    run_java_tests || JAVA_EXIT=$?
fi

echo
echo "=== Summary ==="
if [ "$PYTHON_EXIT" -eq 0 ]; then
    echo -e "Python: ${GREEN}PASSED${NC}"
else
    echo -e "Python: ${RED}FAILED (exit $PYTHON_EXIT)${NC}"
fi
if [ "$JAVA_EXIT" -eq 0 ]; then
    echo -e "Java:   ${GREEN}PASSED${NC}"
else
    echo -e "Java:   ${RED}FAILED (exit $JAVA_EXIT)${NC}"
fi

[ "$PYTHON_EXIT" -eq 0 ] && [ "$JAVA_EXIT" -eq 0 ]