"""CLI ассемблера УВМ: asm.py программа.json результат.bin [--test]."""

import argparse
import sys

from assembler import format_bytes, format_fields, parse_program
from assembler import to_machine_code
from errors import AssemblerError, UvmError

EXIT_ERROR = 1


def read_source(path):
    """Читает исходный файл программы (JSON)."""
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return handle.read()
    except OSError as err:
        raise AssemblerError(f"не удалось прочитать {path}: {err.strerror}")


def write_binary(path, data):
    """Записывает машинный код в двоичный файл."""
    try:
        with open(path, "wb") as handle:
            handle.write(data)
    except OSError as err:
        raise AssemblerError(f"не удалось записать {path}: {err.strerror}")


def print_listing(program):
    """Режим тестирования: поля и байты каждой команды."""
    for instruction in program:
        print(format_fields(instruction))
        print(format_bytes(to_machine_code([instruction])))


def build_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (вариант 15)")
    parser.add_argument("source", help="путь к исходному файлу (JSON)")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "-t", "--test", action="store_true",
        help="режим тестирования: вывести поля и байты команд")
    return parser


def main():
    """Точка входа: ассемблирует программу и печатает результат."""
    args = build_parser().parse_args()
    try:
        program = parse_program(read_source(args.source))
        code = to_machine_code(program)
        write_binary(args.output, code)
        print(f"Размер двоичного файла: {len(code)} байт")
        if args.test:
            print_listing(program)
    except UvmError as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main()
