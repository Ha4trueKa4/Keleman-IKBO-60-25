"""Разбор текста на языке ассемблера в промежуточное представление.

Язык использует «алгебраический» синтаксис:

    acc = 1011                  # загрузка константы
    acc = mem[acc + 890]        # чтение значения из памяти
    mem[1000] = acc             # запись значения в память
    acc = sgn(mem[acc + 601])   # унарная операция sgn()

Комментарий начинается с «#», несколько команд в одной строке
разделяются «;».
"""

import re

from errors import AsmError
from isa import LOAD_CONST, READ_MEM, SGN, WRITE_MEM, Instruction

COMMENT = "#"
SEPARATOR = ";"
HEX_PREFIX = "0x"
HEX_BASE = 16

_NUM = r"(?P<b>[+-]?\s*(?:0[xX][0-9a-fA-F]+|\d+))"
_CELL = rf"mem\s*\[\s*acc\s*(?:\+\s*{_NUM}\s*)?\]"

PATTERNS = (
    (LOAD_CONST, re.compile(rf"acc\s*=\s*{_NUM}")),
    (READ_MEM, re.compile(rf"acc\s*=\s*{_CELL}")),
    (WRITE_MEM, re.compile(rf"mem\s*\[\s*{_NUM}\s*\]\s*=\s*acc")),
    (SGN, re.compile(rf"acc\s*=\s*sgn\s*\(\s*{_CELL}\s*\)")),
)


def parse_number(text):
    """Перевести десятичную или шестнадцатеричную запись в целое."""
    text = text.replace(" ", "").replace("\t", "").lower()
    sign = -1 if text.startswith("-") else 1
    digits = text.lstrip("+-")
    if digits.startswith(HEX_PREFIX):
        return sign * int(digits, HEX_BASE)
    return sign * int(digits)


def parse_statement(text, line=0):
    """Разобрать одну команду и вернуть объект Instruction."""
    for opcode, pattern in PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            raw = match.group("b")
            operand = parse_number(raw) if raw is not None else 0
            instruction = Instruction(opcode, operand, line)
            check_operand(instruction)
            return instruction
    raise AsmError(f"неизвестная команда «{text}»", line)


def check_operand(instruction):
    """Проверить, что значение поля B помещается в отведённые биты."""
    low, high = instruction.spec.b_range()
    if not low <= instruction.operand <= high:
        raise AsmError(
            f"значение {instruction.operand} вне диапазона "
            f"[{low}, {high}] для команды {instruction.spec.name}",
            instruction.line)


def split_statements(source):
    """Вернуть пары (номер строки, команда) без комментариев и пустот."""
    for number, raw in enumerate(source.splitlines(), start=1):
        code = raw.split(COMMENT, 1)[0]
        for part in code.split(SEPARATOR):
            part = part.strip()
            if part:
                yield number, part


def parse_program(source):
    """Перевести текст программы в список команд Instruction."""
    return [parse_statement(text, line)
            for line, text in split_statements(source)]
