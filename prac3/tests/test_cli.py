"""Тесты вывода YAML, сообщений об ошибках и командной строки."""

import os
import subprocess
import sys
import unittest

import yaml

from emitter import to_yaml
from errors import ConfigSyntaxError
from parser import parse

ROOT = os.path.join(os.path.dirname(__file__), "..")
MAIN = os.path.join(ROOT, "src", "main.py")
EXAMPLES = os.path.join(ROOT, "examples")


def run_cli(text, *args):
    """Запустить транслятор, подав текст в stdin; вернуть результат."""
    return subprocess.run(
        [sys.executable, MAIN, *args], input=text.encode("utf-8"),
        capture_output=True, check=False)


class TestFileArgument(unittest.TestCase):
    """Необязательный аргумент — путь к входному файлу."""

    def test_reads_file(self):
        """С путём к файлу текст берётся из файла, stdin не читается."""
        path = os.path.join(EXAMPLES, "greenhouse.conf")
        result = run_cli("это не читается", path)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = yaml.safe_load(result.stdout.decode("utf-8"))
        self.assertEqual(data["greenhouse"], "Теплица №2")

    def test_file_matches_stdin(self):
        """Файл и stdin с тем же текстом дают одинаковый YAML."""
        path = os.path.join(EXAMPLES, "web_server.conf")
        with open(path, encoding="utf-8") as source:
            from_stdin = run_cli(source.read())
        from_file = run_cli("", path)
        self.assertEqual(from_file.stdout, from_stdin.stdout)

    def test_dash_means_stdin(self):
        """Аргумент «-» означает стандартный ввод."""
        result = run_cli("1.5", "-")
        self.assertEqual(yaml.safe_load(result.stdout.decode()), 1.5)

    def test_missing_file(self):
        """Несуществующий файл — сообщение в stderr, код 1."""
        result = run_cli("", "no_such_file.conf")
        self.assertEqual(result.returncode, 1)
        self.assertIn("файл не найден", result.stderr.decode("utf-8"))

    def test_directory(self):
        """Каталог вместо файла — ошибка чтения, код 1."""
        result = run_cli("", EXAMPLES)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Ошибка чтения файла", result.stderr.decode("utf-8"))

    def test_errors_reported_from_file(self):
        """Ошибки во входном файле сообщаются с позицией."""
        path = os.path.join(EXAMPLES, "errors", "unknown_const.bad")
        result = run_cli("", path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("строка 2", result.stderr.decode("utf-8"))


class TestEmitter(unittest.TestCase):
    """Сериализация в YAML."""

    def test_round_trip(self):
        """YAML читается обратно в те же данные."""
        data = {"a": 1.5, "b": "строка", "c": {"d": {}}}
        self.assertEqual(yaml.safe_load(to_yaml(data)), data)

    def test_no_aliases(self):
        """Один и тот же объект не превращается в якорь YAML."""
        shared = {"x": 1.0}
        text = to_yaml({"a": shared, "b": shared})
        self.assertNotIn("&", text)
        self.assertNotIn("*", text)

    def test_ambiguous_strings_quoted(self):
        """Строки, похожие на числа и логические, берутся в кавычки."""
        data = {"a": "1.0", "b": "yes", "c": ""}
        self.assertEqual(yaml.safe_load(to_yaml(data)), data)

    def test_unicode_kept(self):
        """Кириллица выводится как есть, без \\u-экранирования."""
        self.assertIn("привет", to_yaml({"a": "привет"}))


class TestSyntaxMessages(unittest.TestCase):
    """Содержание сообщений о синтаксических ошибках."""

    def message(self, text):
        """Вернуть текст ошибки разбора."""
        with self.assertRaises(ConfigSyntaxError) as ctx:
            parse(text)
        return str(ctx.exception)

    def test_position(self):
        """Сообщение указывает строку и столбец."""
        message = self.message("([\n  a : 1.0\n  b : 2.0\n])")
        self.assertIn("строка 3", message)
        self.assertIn("столбец 3", message)

    def test_expected_tokens(self):
        """Сообщение перечисляет ожидаемые лексемы."""
        self.assertIn("«:=»", self.message("var A = 1.0"))

    def test_unexpected_end(self):
        """Обрыв текста распознаётся как конец ввода."""
        self.assertIn("конец ввода", self.message("([ a : 1.0"))

    def test_bad_character(self):
        """Недопустимый символ называется в сообщении."""
        self.assertIn("'%'", self.message("([ a : % ])"))


class TestCommandLine(unittest.TestCase):
    """Запуск main.py как программы."""

    def test_success(self):
        """Корректный ввод — YAML в stdout, код 0."""
        result = run_cli('var N := 2.0 ([ n : $(N), s : @"ок" ])')
        self.assertEqual(result.returncode, 0)
        output = yaml.safe_load(result.stdout.decode("utf-8"))
        self.assertEqual(output, {"n": 2.0, "s": "ок"})

    def test_syntax_error(self):
        """Синтаксическая ошибка — сообщение в stderr, код 1."""
        result = run_cli("([ a : 1 ])")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        stderr = result.stderr.decode("utf-8")
        self.assertIn("Синтаксическая ошибка", stderr)

    def test_semantic_error(self):
        """Неизвестная константа — сообщение в stderr, код 1."""
        result = run_cli("$(MISSING)")
        self.assertEqual(result.returncode, 1)
        self.assertIn("MISSING", result.stderr.decode("utf-8"))

    def test_bom_input(self):
        """Метка BOM в начале входа не мешает трансляции."""
        result = run_cli("\ufeff([ a : 1.0 ])")
        self.assertEqual(result.returncode, 0, result.stderr)
        output = yaml.safe_load(result.stdout.decode("utf-8"))
        self.assertEqual(output, {"a": 1.0})

    def test_examples(self):
        """Все примеры из каталога examples транслируются без ошибок."""
        names = [n for n in os.listdir(EXAMPLES) if n.endswith(".conf")]
        self.assertTrue(names)
        for name in names:
            with self.subTest(example=name):
                path = os.path.join(EXAMPLES, name)
                with open(path, encoding="utf-8") as source:
                    result = run_cli(source.read())
                self.assertEqual(result.returncode, 0, result.stderr)
                data = yaml.safe_load(result.stdout.decode("utf-8"))
                self.assertIsInstance(data, dict)


if __name__ == "__main__":
    unittest.main()
