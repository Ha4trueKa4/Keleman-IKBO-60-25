"""Интерпретатор УВМ: командная строка.

Использование:
    python interpreter.py ПРОГРАММА.bin ДАМП.json НАЧАЛО:КОНЕЦ

Программа выполняется до конца памяти команд, после чего ячейки памяти
данных из указанного диапазона (границы включаются) сохраняются в файл
в формате JSON.
"""

import argparse
import json
import sys

from errors import VMError
from vm import VM

RANGE_SEPARATOR = ":"


def parse_range(text):
    """Разобрать диапазон адресов «НАЧАЛО:КОНЕЦ» в пару чисел."""
    try:
        start, end = (int(part, 0) for part in text.split(RANGE_SEPARATOR))
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"ожидается диапазон НАЧАЛО:КОНЕЦ, получено «{text}»") from None
    if start > end:
        raise argparse.ArgumentTypeError(
            f"начало диапазона {start} больше конца {end}")
    return start, end


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины (вариант 15)")
    parser.add_argument("program", help="путь к бинарному файлу программы")
    parser.add_argument("dump", help="путь к JSON-файлу для дампа памяти")
    parser.add_argument("range", type=parse_range,
                        help="диапазон адресов дампа, например 100:108")
    return parser


def run_program(code, start, end):
    """Выполнить машинный код и вернуть словарь с дампом памяти."""
    machine = VM(code)
    machine.run()
    return {
        "range": [start, end],
        "acc": machine.acc,
        "steps": machine.steps,
        "memory": machine.dump(start, end),
    }


def main(argv=None):
    """Точка входа: выполнить программу и записать дамп памяти."""
    args = build_arg_parser().parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        with open(args.program, "rb") as binary:
            result = run_program(binary.read(), *args.range)
        with open(args.dump, "w", encoding="utf-8") as dump:
            json.dump(result, dump, ensure_ascii=False, indent=2)
    except (VMError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(f"Выполнено команд: {result['steps']}, дамп памяти "
          f"{args.range[0]}..{args.range[1]} записан в {args.dump}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
