#!/usr/bin/env bash
# Запуск транслятора: конфигурация читается из stdin, YAML — в stdout.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if python3 -c "import lark, yaml" >/dev/null 2>&1; then
    PY=python3
else
    PY=python
fi
"$PY" "$ROOT/src/main.py" "$@"
