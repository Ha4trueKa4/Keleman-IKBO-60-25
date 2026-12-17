"""Исключения ассемблера и интерпретатора УВМ."""


class AsmError(Exception):
    """Ошибка в тексте программы на языке ассемблера."""

    def __init__(self, message, line=0):
        """Запомнить текст ошибки и номер строки (0 — без строки)."""
        self.line = line
        prefix = f"строка {line}: " if line else ""
        super().__init__(prefix + message)


class VMError(Exception):
    """Ошибка при выполнении программы виртуальной машиной."""
