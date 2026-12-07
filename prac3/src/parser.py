"""Синтаксический разбор учебного языка генератором парсеров Lark.

Грамматика описана в файле ``grammar.lark`` рядом с модулем. Разбор
выполняется LALR(1)-парсером; ошибки Lark переводятся в
:class:`ConfigSyntaxError` с номером строки, столбцом, фрагментом текста
и списком ожидавшихся конструкций.
"""

import functools
import os

from lark import Lark
from lark.exceptions import (UnexpectedCharacters, UnexpectedEOF,
                             UnexpectedInput, UnexpectedToken)

from errors import ConfigSyntaxError

FIRST_LINE = 1
GRAMMAR_PATH = os.path.join(os.path.dirname(__file__), "grammar.lark")

TOKEN_NAMES = {
    "_VAR": "«var»",
    "_ASSIGN": "«:=»",
    "_DICT_OPEN": "«([»",
    "_DICT_CLOSE": "«])»",
    "_REF_OPEN": "«$(»",
    "_REF_CLOSE": "«)»",
    "_COLON": "«:»",
    "_COMMA": "«,»",
    "NAME": "имя",
    "NUMBER": "число",
    "STRING": "строка",
    "$END": "конец ввода",
}


@functools.lru_cache(maxsize=None)
def get_parser():
    """Вернуть LALR-парсер, построенный по грамматике (с кэшированием)."""
    with open(GRAMMAR_PATH, encoding="utf-8") as grammar:
        return Lark(grammar.read(), parser="lalr",
                    propagate_positions=True)


def parse(text):
    """Разобрать текст программы и вернуть дерево разбора Lark.

    Raises:
        ConfigSyntaxError: текст не соответствует грамматике.
    """
    try:
        return get_parser().parse(text)
    except UnexpectedInput as error:
        raise ConfigSyntaxError(describe_error(error, text)) from None


def describe_error(error, text):
    """Составить сообщение о синтаксической ошибке на русском языке."""
    if isinstance(error, UnexpectedEOF):
        reason = "неожиданный конец ввода"
    elif isinstance(error, UnexpectedCharacters):
        reason = "недопустимый символ {!r}".format(error.char)
    elif isinstance(error, UnexpectedToken):
        reason = describe_token(error.token)
    else:
        reason = "ошибка разбора"
    message = "строка {}, столбец {}: {}".format(
        error.line, error.column, reason)
    expected = describe_expected(error)
    if expected:
        message += "; ожидается: " + expected
    if error.line >= FIRST_LINE:
        message += "\n" + error.get_context(text).rstrip("\n")
    return message


def describe_token(token):
    """Описать неожиданную лексему для сообщения об ошибке."""
    if token.type == "$END":
        return "неожиданный конец ввода"
    return "неожиданная лексема {!r}".format(str(token))


def describe_expected(error):
    """Вернуть отсортированный перечень ожидавшихся лексем."""
    names = (getattr(error, "accepts", None)
             or getattr(error, "expected", None)
             or getattr(error, "allowed", None) or ())
    readable = {TOKEN_NAMES.get(name, name) for name in names}
    return ", ".join(sorted(readable))
