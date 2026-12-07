"""Вычисление дерева разбора: константы и значения учебного языка.

Дерево, построенное :mod:`parser`, обходится сверху вниз. Объявления
``var имя := значение`` выполняются по порядку и заполняют таблицу
констант; выражение ``$(имя)`` подставляет копию ранее вычисленного
значения. Результат — обычные объекты Python (``float``, ``str``,
``dict``), готовые к выводу в YAML.
"""

import copy

from errors import ConfigSemanticError
from parser import parse

STRING_PREFIX = '@"'
STRING_SUFFIX = '"'


class Translator:
    """Вычислитель программы с таблицей констант этапа трансляции."""

    def __init__(self):
        """Создать вычислитель с пустой таблицей констант."""
        self.constants = {}
        self._handlers = {
            "number": self._number,
            "string": self._string,
            "dict": self._dict,
            "const_ref": self._const_ref,
        }

    def run(self, tree):
        """Выполнить объявления и вернуть корневое значение программы."""
        *declarations, root = tree.children
        for declaration in declarations:
            self._declare(declaration)
        return self.evaluate(root)

    def evaluate(self, node):
        """Вычислить узел-значение и вернуть объект Python."""
        return self._handlers[node.data](node)

    def _declare(self, node):
        """Вычислить значение и сохранить его под именем константы."""
        name, value = node.children
        if name in self.constants:
            raise ConfigSemanticError(at(
                name, "константа {!r} уже объявлена".format(str(name))))
        self.constants[str(name)] = self.evaluate(value)

    @staticmethod
    def _number(node):
        """Вернуть число с плавающей точкой."""
        return float(node.children[0])

    @staticmethod
    def _string(node):
        """Вернуть содержимое строки без ограничителей @"..."."""
        token = str(node.children[0])
        return token[len(STRING_PREFIX):-len(STRING_SUFFIX)]

    def _dict(self, node):
        """Вернуть словарь; повтор ключа считается ошибкой."""
        result = {}
        for pair in node.children:
            if pair is None:
                continue
            key, value = pair.children
            if key in result:
                raise ConfigSemanticError(at(
                    key, "повторяющийся ключ {!r}".format(str(key))))
            result[str(key)] = self.evaluate(value)
        return result

    def _const_ref(self, node):
        """Вернуть копию значения ранее объявленной константы."""
        name = node.children[0]
        if name not in self.constants:
            raise ConfigSemanticError(at(
                name, "неизвестная константа {!r}".format(str(name))))
        return copy.deepcopy(self.constants[str(name)])


def at(token, text):
    """Добавить к сообщению позицию лексемы во входном тексте."""
    return "строка {}, столбец {}: {}".format(
        token.line, token.column, text)


def translate(text):
    """Разобрать и вычислить программу, вернуть корневое значение."""
    return Translator().run(parse(text))
