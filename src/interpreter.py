"""Интерпретатор УВМ: раздельные память команд и данных, аккумулятор."""

import csv

from errors import ExecutionError
from isa import GE, LOAD_CONST, READ, WRITE

DATA_MEMORY_SIZE = 65536
DUMP_HEADER = ("address", "value")


class Machine:
    """Учебная виртуальная машина с аккумулятором."""

    def __init__(self, program, memory_size=DATA_MEMORY_SIZE):
        """Создаёт машину: память команд program и пустая память данных."""
        self.program = list(program)
        self.data = [0] * memory_size
        self.accumulator = 0
        self.pc = 0
        self.handlers = {
            LOAD_CONST: self._load_const,
            READ: self._read,
            WRITE: self._write,
            GE: self._ge,
        }

    def _address(self, address):
        """Проверяет адрес в памяти данных и возвращает его."""
        if address >= len(self.data):
            raise ExecutionError(
                f"адрес {address} вне памяти данных "
                f"(размер {len(self.data)})")
        return address

    def _load_const(self, operand):
        """Загрузка константы: аккумулятор = B."""
        self.accumulator = operand

    def _read(self, operand):
        """Чтение из памяти: аккумулятор = данные[B]."""
        self.accumulator = self.data[self._address(operand)]

    def _write(self, operand):
        """Запись в память: данные[B] = аккумулятор."""
        self.data[self._address(operand)] = self.accumulator

    def _ge(self, operand):
        """Операция '>=': аккумулятор = (аккумулятор >= память[B])."""
        value = self.data[self._address(operand)]
        self.accumulator = int(self.accumulator >= value)

    def step(self):
        """Выполняет одну команду по счётчику команд."""
        instruction = self.program[self.pc]
        handler = self.handlers.get(instruction.a)
        if handler is None:
            raise ExecutionError(
                f"команда {self.pc}: код {instruction.a} не поддерживается")
        self.pc += 1
        handler(instruction.b)

    def run(self):
        """Выполняет программу до конца; возвращает число команд."""
        while self.pc < len(self.program):
            self.step()
        return self.pc


def check_range(machine, start, end):
    """Проверяет диапазон адресов дампа (границы включительно)."""
    last = len(machine.data) - 1
    if start < 0 or end < start or end > last:
        raise ExecutionError(
            f"некорректный диапазон адресов {start}..{end} "
            f"(память: 0..{last})")


def write_dump(machine, path, start, end):
    """Сохраняет дамп памяти данных в CSV (колонки address,value)."""
    check_range(machine, start, end)
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(DUMP_HEADER)
            for address in range(start, end + 1):
                writer.writerow([address, machine.data[address]])
    except OSError as err:
        raise ExecutionError(f"не удалось записать {path}: {err.strerror}")
