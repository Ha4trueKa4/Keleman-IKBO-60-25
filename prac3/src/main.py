"""Точка входа: учебный конфигурационный язык из stdin -> YAML в stdout.

Код возврата 0 — успех, 1 — синтаксическая или смысловая ошибка
(сообщение выводится в stderr).
"""

import argparse
import sys

from emitter import to_yaml
from errors import ConfigSemanticError, ConfigSyntaxError
from translator import translate

EXIT_OK = 0
EXIT_ERROR = 1

DESCRIPTION = (
    "Транслятор учебного конфигурационного языка (вариант 15) в YAML. "
    "Текст читается из стандартного ввода, результат пишется в "
    "стандартный вывод."
)


def build_arg_parser():
    """Создать разборщик аргументов командной строки."""
    return argparse.ArgumentParser(prog="run.sh", description=DESCRIPTION)


def use_utf8():
    """Перевести стандартные потоки в UTF-8 (нужно для консоли Windows).

    Вход читается как ``utf-8-sig``: метка BOM в начале текста, которую
    добавляют Блокнот и PowerShell, отбрасывается.
    """
    sys.stdin.reconfigure(encoding="utf-8-sig")
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")


def main(argv=None):
    """Прочитать stdin, оттранслировать и вывести YAML; вернуть код."""
    use_utf8()
    build_arg_parser().parse_args(argv)
    text = sys.stdin.read()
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
