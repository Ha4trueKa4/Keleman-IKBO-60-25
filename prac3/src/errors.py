"""Исключения транслятора учебного конфигурационного языка."""


class TranslationError(Exception):
    """Базовая ошибка трансляции: текст сообщения готов для вывода."""


class ConfigSyntaxError(TranslationError):
    """Синтаксическая ошибка во входном тексте."""


class ConfigSemanticError(TranslationError):
    """Ошибка смысла: неизвестная константа, повтор имени и т.п."""
