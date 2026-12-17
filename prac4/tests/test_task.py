"""Тесты тестовой задачи: поэлементный sgn() над вектором длины 9."""

import os
import unittest

from asm_parser import parse_program
from isa import SGN, encode_program
from vm import VM, sign

TASK_DIR = os.path.join(os.path.dirname(__file__), "..", "examples", "task")
VECTOR_LENGTH = 9

CASES = {
    "temperatures.asm": (1000, [-12, -3, 0, 4, 18, -1, 25, 0, -30]),
    "balance.asm": (2000, [1500, -250, 0, 320, -4000, 75, 0, -1, 99999]),
    "extremes.asm": (8388000, [-2 ** 31, 2 ** 31 - 1, -1, 1, 0,
                               -65536, 65536, -999, 0]),
}


def load_task(name):
    """Прочитать и разобрать программу тестовой задачи."""
    with open(os.path.join(TASK_DIR, name), encoding="utf-8") as source:
        return parse_program(source.read())


def vector(machine, base):
    """Вернуть вектор длины 9, начинающийся с адреса base."""
    return list(machine.dump(base, base + VECTOR_LENGTH - 1).values())


class TestTask(unittest.TestCase):
    """Каждая программа заменяет элементы вектора их знаками."""

    def test_programs(self):
        """Результат совпадает с sgn() исходных данных, на том же месте."""
        for name, (base, data) in CASES.items():
            with self.subTest(program=name):
                machine = VM(encode_program(load_task(name)))
                machine.run()
                self.assertEqual(vector(machine, base),
                                 [sign(value) for value in data])

    def test_initial_data(self):
        """До команд sgn() в векторе лежат исходные данные задачи."""
        for name, (base, data) in CASES.items():
            with self.subTest(program=name):
                program = load_task(name)
                first_sgn = [i.opcode for i in program].index(SGN)
                machine = VM(encode_program(program[:first_sgn]))
                machine.run()
                self.assertEqual(vector(machine, base), data)

    def test_nine_sgn_commands(self):
        """В каждой программе ровно 9 команд sgn() — по одной на элемент."""
        for name in CASES:
            with self.subTest(program=name):
                opcodes = [i.opcode for i in load_task(name)]
                self.assertEqual(opcodes.count(SGN), VECTOR_LENGTH)


if __name__ == "__main__":
    unittest.main()
