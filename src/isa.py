"""Набор команд УВМ (вариант 15): коды, размеры и поля команд."""

from dataclasses import dataclass

from errors import AssemblerError, DecodeError

OPCODE_BITS = 4
OPCODE_MASK = (1 << OPCODE_BITS) - 1
BYTE_ORDER = "little"

LOAD_CONST = 6
READ = 9
WRITE = 0
GE = 10


@dataclass(frozen=True)
class OpSpec:
    """Описание команды: мнемоника, код A, размер и ширина поля B."""

    name: str
    code: int
    size: int
    operand_bits: int


SPECS = (
    OpSpec("load_const", LOAD_CONST, 4, 27),
    OpSpec("read", READ, 5, 29),
    OpSpec("write", WRITE, 5, 29),
    OpSpec("ge", GE, 5, 29),
)
BY_NAME = {spec.name: spec for spec in SPECS}
BY_CODE = {spec.code: spec for spec in SPECS}


@dataclass(frozen=True)
class Instruction:
    """Команда в промежуточном представлении: поля A и B."""

    a: int
    b: int


def operand_limit(spec):
    """Возвращает исключённую верхнюю границу значения поля B."""
    return 1 << spec.operand_bits


def check_operand(spec, operand):
    """Проверяет, что значение помещается в поле B команды."""
    if operand < 0 or operand >= operand_limit(spec):
        raise AssemblerError(
            f"{spec.name}: значение {operand} вне диапазона "
            f"0..{operand_limit(spec) - 1}")


def encode(instruction):
    """Кодирует команду в байты: A в битах 0-3, B с бита 4, little-endian."""
    spec = BY_CODE[instruction.a]
    check_operand(spec, instruction.b)
    value = instruction.a | (instruction.b << OPCODE_BITS)
    return value.to_bytes(spec.size, BYTE_ORDER)


def decode_at(data, offset):
    """Декодирует команду по смещению offset: (команда, размер в байтах)."""
    code = data[offset] & OPCODE_MASK
    spec = BY_CODE.get(code)
    if spec is None:
        raise DecodeError(
            f"смещение {offset}: неизвестный код команды {code}")
    chunk = data[offset:offset + spec.size]
    if len(chunk) < spec.size:
        raise DecodeError(
            f"смещение {offset}: команда {spec.name} обрезана")
    operand = int.from_bytes(chunk, BYTE_ORDER) >> OPCODE_BITS
    if operand >= operand_limit(spec):
        raise DecodeError(
            f"смещение {offset}: зарезервированные биты не равны нулю")
    return Instruction(code, operand), spec.size


def decode_program(data):
    """Декодирует двоичный файл в список команд (память команд)."""
    program, offset = [], 0
    while offset < len(data):
        instruction, size = decode_at(data, offset)
        program.append(instruction)
        offset += size
    return program
