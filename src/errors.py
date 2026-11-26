"""Исключения УВМ."""


class UvmError(Exception):
    """Базовая ошибка ассемблера и интерпретатора."""


class AssemblerError(UvmError):
    """Ошибка в исходной программе или при ассемблировании."""


class DecodeError(UvmError):
    """Ошибка разбора двоичного файла программы."""


class ExecutionError(UvmError):
    """Ошибка во время выполнения программы."""
