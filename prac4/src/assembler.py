"""Ассемблер УВМ: командная строка.

Использование:
    python assembler.py ИСХОДНИК.asm РЕЗУЛЬТАТ.bin [--test]

Машинный код записывается в двоичный файл, на экран выводится его
размер в байтах. В режиме тестирования дополнительно печатаются байты
каждой команды в формате спецификации УВМ.
"""

import argparse
import os
import sys

from asm_parser import parse_program
from errors import AsmError
from isa import encode, encode_program, format_bytes


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (вариант 15)")
    parser.add_argument("source", help="путь к файлу с текстом программы")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования: вывести байты команд")
    return parser


def use_utf8_output():
    """Выводить текст в UTF-8 и при перенаправлении в файл или канал."""
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")


def read_source(path):
    """Прочитать текст программы в UTF-8 (метка BOM допускается)."""
    with open(path, encoding="utf-8-sig") as source:
        return source.read()


def assemble_file(source_path, output_path):
    """Ассемблировать файл, записать машинный код; вернуть команды."""
    program = parse_program(read_source(source_path))
    with open(output_path, "wb") as output:
        output.write(encode_program(program))
    return program


def main(argv=None):
    """Точка входа: ассемблировать программу и вернуть код возврата."""
    args = build_arg_parser().parse_args(argv)
    use_utf8_output()
    try:
        program = assemble_file(args.source, args.output)
    except (AsmError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in program:
            print(format_bytes(encode(instruction)))
    size = os.path.getsize(args.output)
    print(f"Размер двоичного файла: {size} байт")
    return 0


if __name__ == "__main__":
    sys.exit(main())
