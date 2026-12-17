#!/usr/bin/env bash
# Запуск ассемблера УВМ: ./run.sh ИСХОДНИК.asm РЕЗУЛЬТАТ.bin [--test]
set -eu
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(command -v python3 || command -v python)"
"$PY" "$ROOT/src/assembler.py" "$@"
