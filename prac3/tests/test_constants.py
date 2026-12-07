"""Тесты констант этапа трансляции: var имя := значение и $(имя)."""

import unittest

from errors import ConfigSemanticError, ConfigSyntaxError
from translator import translate


class TestDeclarations(unittest.TestCase):
    """Объявление и вычисление констант."""

    def test_number_constant(self):
        """Константа-число подставляется в корневое значение."""
        self.assertEqual(translate("var X := 1.5 $(X)"), 1.5)

    def test_string_constant(self):
        """Константа-строка."""
        self.assertEqual(translate('var S := @"txt" ([ s : $(S) ])'),
                         {"s": "txt"})

    def test_dict_constant(self):
        """Константа-словарь подставляется целиком."""
        text = "var D := ([ a : 1.0 ]) ([ x : $(D), y : $(D) ])"
        self.assertEqual(translate(text),
                         {"x": {"a": 1.0}, "y": {"a": 1.0}})

    def test_copies_are_independent(self):
        """Каждая подстановка — отдельная копия значения."""
        result = translate("var D := ([ a : 1.0 ]) ([ x : $(D), y : $(D) ])")
        self.assertIsNot(result["x"], result["y"])

    def test_constant_from_constant(self):
        """Константа может использовать ранее объявленную."""
        text = "var A := 2.0 var B := ([ a : $(A) ]) var C := $(B) $(C)"
        self.assertEqual(translate(text), {"a": 2.0})

    def test_reference_deep_in_dict(self):
        """Вычисление константы внутри глубоко вложенного словаря."""
        text = "var V := @\"v\" ([ a : ([ b : ([ c : $(V) ]) ]) ])"
        self.assertEqual(translate(text), {"a": {"b": {"c": "v"}}})

    def test_declarations_not_in_output(self):
        """Константы не попадают в результат."""
        self.assertEqual(translate("var A := 1.0 ([ ])"), {})

    def test_spaces_inside_reference(self):
        """Внутри $( ) допускаются пробелы."""
        self.assertEqual(translate("var A := 1.0 $( A )"), 1.0)

    def test_names_are_case_sensitive(self):
        """Имена констант чувствительны к регистру."""
        with self.assertRaises(ConfigSemanticError):
            translate("var a := 1.0 $(A)")


class TestConstantErrors(unittest.TestCase):
    """Ошибки объявления и использования констант."""

    def test_unknown_constant(self):
        """Использование необъявленной константы."""
        with self.assertRaises(ConfigSemanticError) as ctx:
            translate("([ a : $(NOPE) ])")
        self.assertIn("NOPE", str(ctx.exception))
        self.assertIn("строка 1", str(ctx.exception))

    def test_use_before_declaration(self):
        """Константа недоступна в собственном объявлении."""
        with self.assertRaises(ConfigSemanticError):
            translate("var A := $(A) $(A)")

    def test_redeclaration(self):
        """Повторное объявление константы запрещено."""
        with self.assertRaises(ConfigSemanticError):
            translate("var A := 1.0 var A := 2.0 $(A)")

    def test_duplicate_key(self):
        """Повторяющийся ключ словаря."""
        with self.assertRaises(ConfigSemanticError):
            translate("([ a : 1.0, a : 2.0 ])")

    def test_wrong_assign_operator(self):
        """Объявление требует оператора :=."""
        with self.assertRaises(ConfigSyntaxError):
            translate("var A = 1.0 $(A)")

    def test_declaration_after_value(self):
        """Объявления пишутся до корневого значения."""
        with self.assertRaises(ConfigSyntaxError):
            translate("([ ]) var A := 1.0")

    def test_only_declarations(self):
        """Программа без корневого значения недопустима."""
        with self.assertRaises(ConfigSyntaxError):
            translate("var A := 1.0")

    def test_reference_without_name(self):
        """Пустое вычисление $() недопустимо."""
        with self.assertRaises(ConfigSyntaxError):
            translate("$()")

    def test_bare_name_is_not_value(self):
        """Имя без $( ) значением не является."""
        with self.assertRaises(ConfigSyntaxError):
            translate("var A := 1.0 A")


if __name__ == "__main__":
    unittest.main()
