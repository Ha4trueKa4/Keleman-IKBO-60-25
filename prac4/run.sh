#!/usr/bin/env bash
# Запуск ассемблера и интерпретатора УВМ:
#   ./run.sh asm ИСХОДНИК.asm РЕЗУЛЬТАТ.bin [--test]
#   ./run.sh vm  ПРОГРАММА.bin ДАМП.json НАЧАЛО:КОНЕЦ
set -eu
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(command -v python3 || command -v python)"
case "${1:-}" in
    asm) shift; "$PY" "$ROOT/src/assembler.py" "$@" ;;
    vm)  shift; "$PY" "$ROOT/src/interpreter.py" "$@" ;;
    *)   echo "Использование: $0 asm|vm АРГУМЕНТЫ..." >&2; exit 2 ;;
esac
