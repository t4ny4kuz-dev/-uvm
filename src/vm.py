"""CLI интерпретатора УВМ: vm.py программа.bin дамп.csv --range A B."""

import argparse
import sys

from errors import ExecutionError, UvmError
from interpreter import Machine, check_range, write_dump
from isa import decode_program

EXIT_ERROR = 1


def read_binary(path):
    """Читает двоичный файл с ассемблированной программой."""
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as err:
        raise ExecutionError(f"не удалось прочитать {path}: {err.strerror}")


def build_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ (вариант 15)")
    parser.add_argument("binary", help="путь к бинарному файлу программы")
    parser.add_argument("dump", help="путь к CSV-файлу дампа памяти")
    parser.add_argument(
        "--range", nargs=2, type=int, required=True,
        metavar=("FROM", "TO"),
        help="диапазон адресов дампа (границы включительно)")
    return parser


def main():
    """Точка входа: выполняет программу и сохраняет дамп памяти."""
    args = build_parser().parse_args()
    start, end = args.range
    try:
        machine = Machine(decode_program(read_binary(args.binary)))
        check_range(machine, start, end)
        count = machine.run()
        write_dump(machine, args.dump, start, end)
        print(f"Выполнено команд: {count}")
        print(f"Дамп памяти {start}..{end} сохранён в {args.dump}")
    except UvmError as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        sys.exit(EXIT_ERROR)


if __name__ == "__main__":
    main()
