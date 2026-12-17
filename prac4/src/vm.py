"""Модель учебной виртуальной машины: память и цикл интерпретации.

Память команд и память данных разделены. Память команд — неизменяемая
последовательность байтов программы, память данных — массив 32-битных
целых со знаком. Единственный регистр — аккумулятор acc.
"""

from array import array

from errors import VMError
from isa import (COMMAND_SIZE, LOAD_CONST, OPCODE_MASK, READ_MEM, SGN,
                 WRITE_MEM, decode)

DATA_SIZE = 1 << 23
WORD_TYPE = "i"


def sign(value):
    """Вернуть знак числа: −1 для отрицательных, 0 для нуля, 1 иначе."""
    return (value > 0) - (value < 0)


class VM:
    """Учебная виртуальная машина варианта 15."""

    def __init__(self, code, data_size=DATA_SIZE):
        """Загрузить программу в память команд и обнулить память данных."""
        if len(code) % COMMAND_SIZE:
            raise VMError(
                f"размер программы {len(code)} байт не кратен "
                f"{COMMAND_SIZE}")
        self.code = bytes(code)
        self.data = array(WORD_TYPE, [0]) * data_size
        self.acc = 0
        self.pc = 0
        self.steps = 0
        self.handlers = {
            LOAD_CONST: self.load_const,
            READ_MEM: self.read_mem,
            WRITE_MEM: self.write_mem,
            SGN: self.sgn,
        }

    def check_address(self, address):
        """Проверить, что адрес лежит внутри памяти данных."""
        if not 0 <= address < len(self.data):
            raise VMError(f"адрес {address} вне памяти данных "
                          f"(команда по смещению {self.pc})")
        return address

    def load(self, address):
        """Прочитать слово из памяти данных."""
        return self.data[self.check_address(address)]

    def store(self, address, value):
        """Записать слово в память данных."""
        self.data[self.check_address(address)] = value

    def load_const(self, operand):
        """Загрузка константы: acc ← B."""
        self.acc = operand

    def read_mem(self, operand):
        """Чтение из памяти: acc ← mem[acc + B]."""
        self.acc = self.load(self.acc + operand)

    def write_mem(self, operand):
        """Запись в память: mem[B] ← acc."""
        self.store(operand, self.acc)

    def sgn(self, operand):
        """Унарная операция: acc ← sgn(mem[acc + B]), результат −1, 0 или 1."""
        self.acc = sign(self.load(self.acc + operand))

    def fetch(self):
        """Прочитать очередную команду и перевести её в Instruction."""
        raw = self.code[self.pc:self.pc + COMMAND_SIZE]
        try:
            return decode(raw)
        except KeyError:
            raise VMError(
                f"неизвестный код операции {raw[0] & OPCODE_MASK} "
                f"по смещению {self.pc}") from None

    def step(self):
        """Выполнить одну команду."""
        instruction = self.fetch()
        self.handlers[instruction.opcode](instruction.operand)
        self.pc += COMMAND_SIZE
        self.steps += 1

    def run(self):
        """Выполнять команды, пока не закончится память команд."""
        while self.pc < len(self.code):
            self.step()

    def dump(self, start, end):
        """Вернуть словарь с содержимым ячеек от start до end включительно."""
        self.check_address(start)
        self.check_address(end)
        return {str(address): self.data[address]
                for address in range(start, end + 1)}
