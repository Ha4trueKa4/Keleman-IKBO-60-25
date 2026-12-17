"""Тесты перевода команд в машинный код и CLI ассемблера."""

import os
import subprocess
import sys
import tempfile
import unittest

from asm_parser import parse_program
from isa import (LOAD_CONST, READ_MEM, SGN, WRITE_MEM, Instruction, encode,
                 encode_program, format_bytes)

ROOT = os.path.join(os.path.dirname(__file__), "..")
ASSEMBLER = os.path.join(ROOT, "src", "assembler.py")
SPEC_TEST = os.path.join(ROOT, "examples", "spec_test.asm")

SPEC_BYTES = [
    "0xDB, 0xFC, 0x00, 0x00, 0x00",
    "0x8A, 0xDE, 0x00, 0x00, 0x00",
    "0x21, 0xFA, 0x00, 0x00, 0x00",
    "0x64, 0x96, 0x00, 0x00, 0x00",
]


def run_assembler(*args):
    """Запустить ассемблер как отдельный процесс."""
    return subprocess.run(
        [sys.executable, ASSEMBLER, *args], capture_output=True,
        text=True, encoding="utf-8", check=False)


class TestEncode(unittest.TestCase):
    """Кодирование команд из спецификации УВМ."""

    def test_load_const(self):
        """Тест загрузки константы (A=27, B=1011)."""
        self.assertEqual(encode(Instruction(LOAD_CONST, 1011)),
                         bytes([0xDB, 0xFC, 0x00, 0x00, 0x00]))

    def test_read(self):
        """Тест чтения из памяти (A=10, B=890)."""
        self.assertEqual(encode(Instruction(READ_MEM, 890)),
                         bytes([0x8A, 0xDE, 0x00, 0x00, 0x00]))

    def test_write(self):
        """Тест записи в память (A=33, B=1000)."""
        self.assertEqual(encode(Instruction(WRITE_MEM, 1000)),
                         bytes([0x21, 0xFA, 0x00, 0x00, 0x00]))

    def test_sgn(self):
        """Тест операции sgn() (A=36, B=601)."""
        self.assertEqual(encode(Instruction(SGN, 601)),
                         bytes([0x64, 0x96, 0x00, 0x00, 0x00]))

    def test_negative_const(self):
        """Константа −1 — все 32 бита поля B равны единице."""
        self.assertEqual(encode(Instruction(LOAD_CONST, -1)),
                         bytes([0xDB, 0xFF, 0xFF, 0xFF, 0x3F]))

    def test_format_bytes(self):
        """Байты печатаются как в спецификации."""
        self.assertEqual(format_bytes(b"\x21\xfa"), "0x21, 0xFA")


class TestAssemblerCli(unittest.TestCase):
    """Запись двоичного файла и режим тестирования."""

    def setUp(self):
        """Создать временный каталог для результатов."""
        self.tmp = tempfile.TemporaryDirectory()
        self.output = os.path.join(self.tmp.name, "out.bin")

    def tearDown(self):
        """Удалить временный каталог."""
        self.tmp.cleanup()

    def test_spec_program_bytes(self):
        """Файл spec_test.asm даёт все байты из спецификации."""
        result = run_assembler(SPEC_TEST, self.output, "--test")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[:-1], SPEC_BYTES)
        self.assertEqual(lines[-1], "Размер двоичного файла: 20 байт")

    def test_binary_file(self):
        """Двоичный файл совпадает с кодированием программы."""
        run_assembler(SPEC_TEST, self.output)
        with open(SPEC_TEST, encoding="utf-8") as source:
            expected = encode_program(parse_program(source.read()))
        with open(self.output, "rb") as binary:
            self.assertEqual(binary.read(), expected)

    def test_error_exit_code(self):
        """Ошибка в программе — код возврата 1 и сообщение в stderr."""
        source = os.path.join(self.tmp.name, "bad.asm")
        with open(source, "w", encoding="utf-8") as bad:
            bad.write("acc = 1\nacc = acc * 2\n")
        result = run_assembler(source, self.output)
        self.assertEqual(result.returncode, 1)
        self.assertIn("строка 2", result.stderr)


if __name__ == "__main__":
    unittest.main()
