"""Тесты интерпретатора: декодирование, память и команды УВМ."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

from asm_parser import parse_program
from errors import VMError
from isa import LOAD_CONST, READ_MEM, WRITE_MEM, Instruction, decode, encode
from isa import encode_program
from vm import VM, sign

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "src")
EXAMPLES = os.path.join(ROOT, "examples")
SMALL_MEMORY = 1024


def run_source(source, data_size=SMALL_MEMORY):
    """Ассемблировать текст, выполнить его и вернуть машину."""
    machine = VM(encode_program(parse_program(source)), data_size)
    machine.run()
    return machine


def read_example(name):
    """Прочитать текст примера из каталога examples."""
    with open(os.path.join(EXAMPLES, name), encoding="utf-8") as source:
        return source.read()


class TestDecode(unittest.TestCase):
    """Обратный перевод машинного кода в команды."""

    def test_round_trip(self):
        """decode(encode(x)) == x для всех команд, в том числе с минусом."""
        for instruction in (Instruction(LOAD_CONST, 1011),
                            Instruction(LOAD_CONST, -2 ** 31),
                            Instruction(READ_MEM, 65535),
                            Instruction(WRITE_MEM, 2 ** 23 - 1)):
            self.assertEqual(decode(encode(instruction)), instruction)


class TestCommands(unittest.TestCase):
    """Загрузка константы, чтение и запись."""

    def test_load_const(self):
        """acc = N кладёт константу в аккумулятор."""
        self.assertEqual(run_source("acc = -42").acc, -42)

    def test_write_and_read(self):
        """Записанное значение читается по адресу acc + смещение."""
        machine = run_source(
            "acc = 77; mem[10] = acc; acc = 4; acc = mem[acc + 6]")
        self.assertEqual(machine.data[10], 77)
        self.assertEqual(machine.acc, 77)

    def test_separate_memories(self):
        """Запись в данные не меняет память команд."""
        code = encode_program(parse_program("acc = 5; mem[0] = acc"))
        machine = VM(code, SMALL_MEMORY)
        machine.run()
        self.assertEqual(machine.code, code)
        self.assertEqual(machine.steps, 2)

    def test_copy_array(self):
        """Пример copy_array.asm копирует 8 элементов со 100 на 200."""
        machine = run_source(read_example("copy_array.asm"))
        source = machine.dump(100, 107)
        target = machine.dump(200, 207)
        self.assertEqual(list(source.values()), list(target.values()))
        self.assertEqual(list(target.values()),
                         [5, -3, 12, 0, 7, 42, -100, 1])


class TestSgn(unittest.TestCase):
    """Унарная операция sgn()."""

    def test_sign_function(self):
        """sign() возвращает −1, 0 или 1."""
        self.assertEqual([sign(v) for v in (-5, 0, 9)], [-1, 0, 1])

    def test_sgn_uses_offset(self):
        """Операнд sgn() берётся по адресу acc + смещение."""
        machine = run_source("acc = -9; mem[12] = acc; "
                             "acc = 10; acc = sgn(mem[acc + 2])")
        self.assertEqual(machine.acc, -1)

    def test_sgn_example(self):
        """Пример sgn_test.asm сохраняет знаки чисел в ячейки 310..315."""
        machine = run_source(read_example("sgn_test.asm"))
        self.assertEqual(list(machine.dump(310, 315).values()),
                         [-1, 0, 1, -1, 1, 1])


class TestErrors(unittest.TestCase):
    """Ошибки выполнения."""

    def test_address_out_of_memory(self):
        """Чтение за пределами памяти данных — ошибка."""
        with self.assertRaises(VMError):
            run_source(f"acc = {SMALL_MEMORY}; acc = mem[acc]")

    def test_negative_address(self):
        """Отрицательный адрес — ошибка."""
        with self.assertRaises(VMError):
            run_source("acc = -1; acc = mem[acc]")

    def test_truncated_program(self):
        """Размер программы должен быть кратен 5 байтам."""
        with self.assertRaises(VMError):
            VM(b"\x00" * 7)

    def test_unknown_opcode(self):
        """Неизвестный код операции — ошибка."""
        with self.assertRaises(VMError):
            VM(b"\x01\x00\x00\x00\x00", SMALL_MEMORY).run()


class TestInterpreterCli(unittest.TestCase):
    """Командная строка: ассемблирование, выполнение и дамп JSON."""

    def test_dump_json(self):
        """Дамп содержит ячейки диапазона с границами включительно."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = os.path.join(tmp, "copy.bin")
            dump = os.path.join(tmp, "dump.json")
            subprocess.run([sys.executable,
                            os.path.join(SRC, "assembler.py"),
                            os.path.join(EXAMPLES, "copy_array.asm"),
                            binary], check=True, capture_output=True)
            result = subprocess.run(
                [sys.executable, os.path.join(SRC, "interpreter.py"),
                 binary, dump, "200:202"], capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(dump, encoding="utf-8") as file:
                data = json.load(file)
        self.assertEqual(data["memory"], {"200": 5, "201": -3, "202": 12})
        self.assertEqual(data["range"], [200, 202])

    def test_bad_range(self):
        """Неверный диапазон отвергается с кодом возврата 2."""
        result = subprocess.run(
            [sys.executable, os.path.join(SRC, "interpreter.py"),
             "x.bin", "y.json", "10:5"], capture_output=True, check=False)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
