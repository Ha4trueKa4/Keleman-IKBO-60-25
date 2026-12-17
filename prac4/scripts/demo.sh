#!/usr/bin/env bash
# Демонстрация: ассемблирование и выполнение всех примеров.
# Двоичные файлы и дампы памяти складываются в каталог out/.
set -eu
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN="$ROOT/run.sh"
OUT="$ROOT/out"
mkdir -p "$OUT"

echo "=== Тесты спецификации УВМ ==="
"$RUN" asm "$ROOT/examples/spec_test.asm" "$OUT/spec_test.bin" --test

demo() {
    local source="$1" range="$2" name
    name="$(basename "$source" .asm)"
    echo
    echo "=== $name.asm, дамп $range ==="
    "$RUN" asm "$source" "$OUT/$name.bin"
    "$RUN" vm "$OUT/$name.bin" "$OUT/$name.json" "$range"
    cat "$OUT/$name.json"
    echo
}

demo "$ROOT/examples/copy_array.asm" 200:207
demo "$ROOT/examples/sgn_test.asm" 310:315
demo "$ROOT/examples/task/temperatures.asm" 1000:1008
demo "$ROOT/examples/task/balance.asm" 2000:2008
demo "$ROOT/examples/task/extremes.asm" 8388000:8388008
