"""Система команд учебной виртуальной машины (УВМ), вариант 15.

Каждая команда состоит из поля A (код операции, биты 0—5) и поля B,
ширина которого зависит от команды. Модуль описывает форматы команд и
промежуточное представление — список объектов Instruction.
"""

from dataclasses import dataclass

OPCODE_BITS = 6
OPCODE_MASK = (1 << OPCODE_BITS) - 1
COMMAND_SIZE = 5

LOAD_CONST = 27
READ_MEM = 10
WRITE_MEM = 33
SGN = 36


@dataclass(frozen=True)
class CommandSpec:
    """Формат команды: имя, код операции и ширина поля B в битах."""

    name: str
    opcode: int
    b_bits: int
    signed: bool = False

    def b_range(self):
        """Вернуть допустимые границы (минимум, максимум) поля B."""
        if self.signed:
            half = 1 << (self.b_bits - 1)
            return -half, half - 1
        return 0, (1 << self.b_bits) - 1


SPECS = {spec.opcode: spec for spec in (
    CommandSpec("load_const", LOAD_CONST, 32, signed=True),
    CommandSpec("read_mem", READ_MEM, 16),
    CommandSpec("write_mem", WRITE_MEM, 23),
    CommandSpec("sgn", SGN, 16),
)}


@dataclass(frozen=True)
class Instruction:
    """Команда в промежуточном представлении: поля A и B.

    Поле line хранит номер строки исходного текста (0 — неизвестен) и
    нужно только для сообщений об ошибках.
    """

    opcode: int
    operand: int
    line: int = 0

    @property
    def spec(self):
        """Формат команды по её коду операции."""
        return SPECS[self.opcode]

    def fields(self):
        """Вернуть поля в виде строки «A=..., B=...», как в спецификации."""
        return f"A={self.opcode}, B={self.operand}"


def encode(instruction):
    """Перевести команду в 5 байт машинного кода (little-endian).

    Поле B записывается начиная с бита 6; отрицательная константа
    хранится в дополнительном коде шириной поля B.
    """
    mask = (1 << instruction.spec.b_bits) - 1
    word = instruction.opcode | (instruction.operand & mask) << OPCODE_BITS
    return word.to_bytes(COMMAND_SIZE, "little")


def encode_program(program):
    """Перевести список команд в машинный код."""
    return b"".join(encode(instruction) for instruction in program)


def decode(data):
    """Перевести 5 байт машинного кода в команду Instruction.

    Неизвестный код операции вызывает KeyError.
    """
    word = int.from_bytes(data, "little")
    opcode = word & OPCODE_MASK
    spec = SPECS[opcode]
    operand = (word >> OPCODE_BITS) & ((1 << spec.b_bits) - 1)
    _, high = spec.b_range()
    if operand > high:
        operand -= 1 << spec.b_bits
    return Instruction(opcode, operand)


def format_bytes(data):
    """Вернуть байты строкой «0xDB, 0xFC, ...», как в спецификации."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
