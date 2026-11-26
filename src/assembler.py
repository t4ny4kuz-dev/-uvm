"""Ассемблер УВМ: JSON-программа -> промежуточное представление -> байты."""

import json

from errors import AssemblerError
from isa import BY_NAME, Instruction, check_operand, encode

ALLOWED_KEYS = {"op", "arg", "comment"}
REQUIRED_KEYS = ("op", "arg")


def _check_item(item):
    """Проверяет структуру команды: объект с полями op и arg."""
    if not isinstance(item, dict):
        raise AssemblerError("команда должна быть JSON-объектом")
    unknown = set(item) - ALLOWED_KEYS
    if unknown:
        names = ", ".join(sorted(unknown))
        raise AssemblerError(f"неизвестные поля: {names}")
    for key in REQUIRED_KEYS:
        if key not in item:
            raise AssemblerError(f"отсутствует поле '{key}'")


def _parse_item(item):
    """Преобразует одну команду JSON в Instruction."""
    _check_item(item)
    name, arg = item["op"], item["arg"]
    if not isinstance(name, str) or name not in BY_NAME:
        known = ", ".join(BY_NAME)
        raise AssemblerError(
            f"неизвестная команда {name!r} (допустимы: {known})")
    if isinstance(arg, bool) or not isinstance(arg, int):
        raise AssemblerError(
            f"поле 'arg' должно быть целым числом, а не {arg!r}")
    spec = BY_NAME[name]
    check_operand(spec, arg)
    return Instruction(spec.code, arg)


def parse_program(text):
    """Разбирает JSON-текст программы и возвращает список Instruction."""
    try:
        items = json.loads(text)
    except json.JSONDecodeError as err:
        raise AssemblerError(f"некорректный JSON: {err}")
    if not isinstance(items, list):
        raise AssemblerError("программа должна быть JSON-массивом команд")
    if not items:
        raise AssemblerError("программа не содержит команд")
    program = []
    for index, item in enumerate(items):
        try:
            program.append(_parse_item(item))
        except AssemblerError as err:
            raise AssemblerError(f"команда #{index}: {err}")
    return program


def format_fields(instruction):
    """Возвращает поля команды в виде 'A=6, B=283'."""
    return f"A={instruction.a}, B={instruction.b}"


def to_machine_code(program):
    """Преобразует список команд в машинный код (bytes)."""
    return b"".join(encode(instruction) for instruction in program)


def format_bytes(data):
    """Форматирует байты в виде '0xB6, 0x11, 0x00, 0x00'."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
