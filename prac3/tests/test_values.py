"""Тесты значений: числа, строки, словари и их вложенность."""

import unittest

from errors import ConfigSyntaxError
from translator import translate


class TestNumbers(unittest.TestCase):
    """Числа вида [+-]?\\d+\\.\\d+."""

    def test_plain(self):
        """Число без знака."""
        self.assertEqual(translate("3.14"), 3.14)

    def test_signs(self):
        """Знаки плюс и минус."""
        self.assertEqual(translate("+2.5"), 2.5)
        self.assertEqual(translate("-0.25"), -0.25)

    def test_leading_zeros(self):
        """Ведущие нули и длинная дробная часть."""
        self.assertEqual(translate("007.500"), 7.5)

    def test_integer_rejected(self):
        """Целое без дробной части не является числом языка."""
        with self.assertRaises(ConfigSyntaxError):
            translate("42")

    def test_missing_integer_part_rejected(self):
        """Число без целой части недопустимо."""
        with self.assertRaises(ConfigSyntaxError):
            translate(".5")

    def test_missing_fraction_rejected(self):
        """Число с точкой, но без дробной части, недопустимо."""
        with self.assertRaises(ConfigSyntaxError):
            translate("5.")

    def test_exponent_rejected(self):
        """Экспоненциальная запись не поддерживается."""
        with self.assertRaises(ConfigSyntaxError):
            translate("1.0e5")


class TestStrings(unittest.TestCase):
    """Строки вида @"..."."""

    def test_plain(self):
        """Обычная строка."""
        self.assertEqual(translate('@"hello"'), "hello")

    def test_empty(self):
        """Пустая строка."""
        self.assertEqual(translate('@""'), "")

    def test_unicode_and_spaces(self):
        """Кириллица, пробелы и спецсимволы сохраняются."""
        text = '@"Это строка: #1, ([ ]) $(x)"'
        self.assertEqual(translate(text), "Это строка: #1, ([ ]) $(x)")

    def test_multiline(self):
        """Перевод строки внутри строки сохраняется."""
        self.assertEqual(translate('@"a\nb"'), "a\nb")

    def test_comment_markers_inside(self):
        """Маркеры комментария внутри строки — часть строки."""
        self.assertEqual(translate('@"<# не комментарий #>"'),
                         "<# не комментарий #>")

    def test_without_at_rejected(self):
        """Строка без символа @ недопустима."""
        with self.assertRaises(ConfigSyntaxError):
            translate('"hello"')

    def test_unterminated_rejected(self):
        """Незакрытая строка — синтаксическая ошибка."""
        with self.assertRaises(ConfigSyntaxError):
            translate('@"hello')


class TestDicts(unittest.TestCase):
    """Словари вида ([ имя : значение, ... ])."""

    def test_empty(self):
        """Пустой словарь."""
        self.assertEqual(translate("([ ])"), {})
        self.assertEqual(translate("([])"), {})

    def test_single_pair(self):
        """Словарь из одной пары."""
        self.assertEqual(translate("([ a : 1.0 ])"), {"a": 1.0})

    def test_trailing_comma(self):
        """Запятая после последней пары разрешена (как в описании)."""
        text = '([ a : 1.0, b : @"x", ])'
        self.assertEqual(translate(text), {"a": 1.0, "b": "x"})

    def test_order_preserved(self):
        """Порядок ключей сохраняется."""
        result = translate("([ z : 1.0, a : 2.0, m : 3.0 ])")
        self.assertEqual(list(result), ["z", "a", "m"])

    def test_names(self):
        """Имена [_a-zA-Z][_a-zA-Z0-9]*, в том числе слово var."""
        text = "([ _x : 1.0, Abc_9 : 2.0, var : 3.0 ])"
        self.assertEqual(translate(text),
                         {"_x": 1.0, "Abc_9": 2.0, "var": 3.0})

    def test_multiline_layout(self):
        """Словарь можно записывать на нескольких строках."""
        text = "([\n  a : 1.0,\n  b : 2.0,\n])"
        self.assertEqual(translate(text), {"a": 1.0, "b": 2.0})

    def test_nested(self):
        """Словари вложены в словари на нескольких уровнях."""
        text = '([ a : ([ b : ([ c : @"deep", d : ([ ]) ]) ]), e : 1.0 ])'
        expected = {"a": {"b": {"c": "deep", "d": {}}}, "e": 1.0}
        self.assertEqual(translate(text), expected)

    def test_bad_name_rejected(self):
        """Имя не может начинаться с цифры."""
        with self.assertRaises(ConfigSyntaxError):
            translate("([ 1a : 1.0 ])")

    def test_missing_comma_rejected(self):
        """Пары должны разделяться запятой."""
        with self.assertRaises(ConfigSyntaxError):
            translate("([ a : 1.0 b : 2.0 ])")

    def test_missing_colon_rejected(self):
        """Между именем и значением нужно двоеточие."""
        with self.assertRaises(ConfigSyntaxError):
            translate("([ a 1.0 ])")

    def test_double_comma_rejected(self):
        """Две запятые подряд недопустимы."""
        with self.assertRaises(ConfigSyntaxError):
            translate("([ a : 1.0,, ])")

    def test_unclosed_rejected(self):
        """Незакрытый словарь — синтаксическая ошибка."""
        with self.assertRaises(ConfigSyntaxError):
            translate("([ a : 1.0")

    def test_wrong_brackets_rejected(self):
        """Скобки обычного словаря {} не относятся к языку."""
        with self.assertRaises(ConfigSyntaxError):
            translate("{ a : 1.0 }")


if __name__ == "__main__":
    unittest.main()
