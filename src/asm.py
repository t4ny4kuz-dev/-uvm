"""CLI ассемблера УВМ: asm.py программа.json результат.bin [--test]."""

import argparse
import sys

from assembler import format_fields, parse_program
from errors import AssemblerError, UvmError

EXIT_ERROR = 1


def read_source(path):
    """Читает исходный файл программы (JSON)."""
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return handle.read()
    except OSError as err:
        raise AssemblerError(f"не удалось прочитать {path}: {err.strerror}")


def build_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (вариант 15)")
    parser.add_argument("source", help="путь к исходному файлу (JSON)")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "-t", "--test", action="store_true",
        help="режим тестирования: вывести поля команд")
    return parser


def main():
    """Точка входа: ассемблирует программу и печатает результат."""
    args = build_parser().parse_args()
    try:
        program = parse_program(read_source(args.source))
        if args.test:
            for instruction in program:
                print(format_fields(instruction))
    except UvmError as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main()
