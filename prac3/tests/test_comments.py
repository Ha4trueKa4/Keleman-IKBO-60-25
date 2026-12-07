"""Тесты многострочных комментариев <# ... #>."""

import unittest

from errors import ConfigSyntaxError
from translator import translate


class TestComments(unittest.TestCase):
    """Комментарии игнорируются в любом месте между лексемами."""

    def test_multiline(self):
        """Комментарий на нескольких строках перед значением."""
        text = "<#\nЭто многострочный\nкомментарий\n#>\n1.0"
        self.assertEqual(translate(text), 1.0)

    def test_everywhere(self):
        """Комментарии между всеми лексемами объявления и словаря."""
        text = ("<#a#> var <#b#> X <#c#> := <#d#> 1.0 <#e#>\n"
                "([ <#f#> k <#g#> : <#h#> $(X) <#i#> , <#j#> ]) <#k#>")
        self.assertEqual(translate(text), {"k": 1.0})

    def test_several_in_row(self):
        """Несколько комментариев подряд."""
        self.assertEqual(translate("<# 1 #><# 2 #>\n<# 3 #> 2.0"), 2.0)

    def test_special_characters(self):
        """Внутри комментария допустимы любые символы языка."""
        text = '<# ([ a : @"x" ]) var $(Y) # > < # #> 1.0'
        self.assertEqual(translate(text), 1.0)

    def test_empty_comment(self):
        """Пустой комментарий."""
        self.assertEqual(translate("<##> 1.0"), 1.0)

    def test_not_nested(self):
        """Комментарии не вкладываются: закрывает первый #>."""
        with self.assertRaises(ConfigSyntaxError):
            translate("<# <# inner #> outer #> 1.0")

    def test_unterminated(self):
        """Незакрытый комментарий — синтаксическая ошибка."""
        with self.assertRaises(ConfigSyntaxError):
            translate("<# no end\n1.0")

    def test_only_comment(self):
        """Текст из одного комментария не содержит значения."""
        with self.assertRaises(ConfigSyntaxError):
            translate("<# empty #>")


if __name__ == "__main__":
    unittest.main()
