"""Точка входа: учебный конфигурационный язык -> YAML в stdout.

По заданию текст читается из стандартного ввода. Для удобства можно
передать путь к файлу аргументом — тогда текст читается из файла.

Код возврата 0 — успех, 1 — синтаксическая или смысловая ошибка
или ошибка чтения файла (сообщение выводится в stderr).
"""

import argparse
import os
import sys

from emitter import to_yaml
from errors import ConfigSemanticError, ConfigSyntaxError
from translator import translate

EXIT_OK = 0
EXIT_ERROR = 1

DESCRIPTION = (
    "Транслятор учебного конфигурационного языка (вариант 15) в YAML. "
    "Текст читается из стандартного ввода (или из файла, если указан "
    "путь), результат пишется в стандартный вывод."
)
STDIN_NAME = "-"
INPUT_ENCODING = "utf-8-sig"


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(prog="run.sh", description=DESCRIPTION)
    parser.add_argument(
        "file", nargs="?", default=STDIN_NAME,
        help="файл на учебном языке; без аргумента или «-» — stdin")
    return parser


def use_utf8():
    """Перевести стандартные потоки в UTF-8 (нужно для консоли Windows).

    Вход читается как ``utf-8-sig``: метка BOM в начале текста, которую
    добавляют Блокнот и PowerShell, отбрасывается.
    """
    sys.stdin.reconfigure(encoding=INPUT_ENCODING)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")


def read_input(path):
    """Вернуть текст из файла path или из stdin, если path равен «-»."""
    if path == STDIN_NAME:
        return sys.stdin.read()
    if os.path.isdir(path):
        raise IsADirectoryError(path)
    with open(path, encoding=INPUT_ENCODING) as source:
        return source.read()


def describe_read_error(error):
    """Описать ошибку чтения входного файла по-русски."""
    if isinstance(error, FileNotFoundError):
        return "файл не найден"
    if isinstance(error, IsADirectoryError):
        return "это каталог, а не файл"
    if isinstance(error, UnicodeDecodeError):
        return "файл не в кодировке UTF-8"
    return str(error)


def main(argv=None):
    """Прочитать вход, оттранслировать и вывести YAML; вернуть код."""
    use_utf8()
    args = build_arg_parser().parse_args(argv)
    try:
        text = read_input(args.file)
    except (OSError, UnicodeDecodeError) as error:
        print("Ошибка чтения файла {}: {}".format(
            args.file, describe_read_error(error)), file=sys.stderr)
        return EXIT_ERROR
    try:
        result = translate(text)
    except ConfigSyntaxError as error:
        print("Синтаксическая ошибка: {}".format(error), file=sys.stderr)
        return EXIT_ERROR
    except ConfigSemanticError as error:
        print("Ошибка: {}".format(error), file=sys.stderr)
        return EXIT_ERROR
    sys.stdout.write(to_yaml(result))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
