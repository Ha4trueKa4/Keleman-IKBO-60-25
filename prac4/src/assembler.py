"""Ассемблер УВМ: командная строка.

Использование:
    python assembler.py ИСХОДНИК.asm РЕЗУЛЬТАТ.bin [--test]

В режиме тестирования на экран выводится промежуточное представление
программы: поля A и B каждой команды.
"""

import argparse
import sys

from asm_parser import parse_program
from errors import AsmError


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (вариант 15)")
    parser.add_argument("source", help="путь к файлу с текстом программы")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования: вывести поля команд")
    return parser


def read_source(path):
    """Прочитать текст программы в UTF-8 (метка BOM допускается)."""
    with open(path, encoding="utf-8-sig") as source:
        return source.read()


def main(argv=None):
    """Точка входа: ассемблировать программу и вернуть код возврата."""
    args = build_arg_parser().parse_args(argv)
    try:
        program = parse_program(read_source(args.source))
    except (AsmError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in program:
            print(instruction.fields())
    return 0


if __name__ == "__main__":
    sys.exit(main())
