#!/usr/bin/env bash
# Демонстрация: трансляция всех примеров и вывод сообщений об ошибках.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
for file in "$ROOT"/examples/*.conf; do
    echo "===== $(basename "$file") ====="
    "$ROOT/run.sh" < "$file"
    echo
done
for file in "$ROOT"/examples/errors/*.bad; do
    echo "===== $(basename "$file") ====="
    "$ROOT/run.sh" < "$file" 2>&1
    echo "код возврата: $?"
done
