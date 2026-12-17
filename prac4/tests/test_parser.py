"""Тесты разбора языка ассемблера в промежуточное представление."""

import os
import subprocess
import sys
import unittest

from asm_parser import parse_program, parse_statement
from errors import AsmError
from isa import LOAD_CONST, READ_MEM, SGN, WRITE_MEM, Instruction

ROOT = os.path.join(os.path.dirname(__file__), "..")
ASSEMBLER = os.path.join(ROOT, "src", "assembler.py")
SPEC_TEST = os.path.join(ROOT, "examples", "spec_test.asm")

SPEC_FIELDS = [
    "A=27, B=1011",
    "A=10, B=890",
    "A=33, B=1000",
    "A=36, B=601",
]


class TestStatements(unittest.TestCase):
    """Разбор отдельных команд."""

    def test_load_const(self):
        """acc = N — загрузка константы."""
        self.assertEqual(parse_statement("acc = 1011"),
                         Instruction(LOAD_CONST, 1011))

    def test_negative_and_hex_const(self):
        """Константа может быть отрицательной и шестнадцатеричной."""
        self.assertEqual(parse_statement("acc = -5").operand, -5)
        self.assertEqual(parse_statement("acc=0x1F").operand, 31)

    def test_read(self):
        """acc = mem[acc + N] — чтение со смещением."""
        self.assertEqual(parse_statement("acc = mem[acc + 890]"),
                         Instruction(READ_MEM, 890))

    def test_read_without_offset(self):
        """mem[acc] означает смещение 0."""
        self.assertEqual(parse_statement("acc = mem[acc]"),
                         Instruction(READ_MEM, 0))

    def test_write(self):
        """mem[N] = acc — запись по адресу."""
        self.assertEqual(parse_statement("mem[1000] = acc"),
                         Instruction(WRITE_MEM, 1000))

    def test_sgn(self):
        """acc = sgn(mem[acc + N]) — унарная операция."""
        self.assertEqual(parse_statement("acc = sgn( mem[ acc+601 ] )"),
                         Instruction(SGN, 601))


class TestErrors(unittest.TestCase):
    """Сообщения об ошибках."""

    def test_unknown_command(self):
        """Неизвестная команда — ошибка с номером строки."""
        with self.assertRaises(AsmError) as context:
            parse_program("acc = 1\nacc = acc + 1\n")
        self.assertEqual(context.exception.line, 2)

    def test_offset_out_of_range(self):
        """Смещение чтения ограничено 16 битами."""
        with self.assertRaises(AsmError):
            parse_statement("acc = mem[acc + 65536]")

    def test_address_out_of_range(self):
        """Адрес записи ограничен 23 битами."""
        parse_statement(f"mem[{2 ** 23 - 1}] = acc")
        with self.assertRaises(AsmError):
            parse_statement(f"mem[{2 ** 23}] = acc")

    def test_const_out_of_range(self):
        """Константа — 32-битное число со знаком."""
        with self.assertRaises(AsmError):
            parse_statement(f"acc = {2 ** 31}")


class TestProgram(unittest.TestCase):
    """Разбор целой программы."""

    def test_comments_and_separators(self):
        """Комментарии пропускаются, «;» разделяет команды."""
        program = parse_program("# начало\nacc = 1; mem[5] = acc # x\n\n")
        self.assertEqual([i.opcode for i in program],
                         [LOAD_CONST, WRITE_MEM])
        self.assertEqual([i.line for i in program], [2, 2])

    def test_spec_fields(self):
        """Тестовая программа даёт поля из спецификации УВМ."""
        with open(SPEC_TEST, encoding="utf-8") as source:
            program = parse_program(source.read())
        self.assertEqual([i.fields() for i in program], SPEC_FIELDS)

    def test_cli_test_mode(self):
        """В режиме тестирования ассемблер печатает поля команд."""
        result = subprocess.run(
            [sys.executable, ASSEMBLER, SPEC_TEST, os.devnull, "--test"],
            capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), SPEC_FIELDS)


if __name__ == "__main__":
    unittest.main()
