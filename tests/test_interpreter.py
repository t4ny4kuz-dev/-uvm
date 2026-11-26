"""Этап 3: декодирование, модель памяти, чтение и запись."""

import csv
import os
import tempfile
import unittest

import support
from assembler import to_machine_code
from errors import DecodeError, ExecutionError
from interpreter import Machine, write_dump
from isa import Instruction, decode_program


def machine_for(*instructions):
    """Создаёт Machine для списка команд."""
    return Machine(list(instructions))


class DecodeTests(unittest.TestCase):
    """Разбор двоичного файла."""

    def test_roundtrip(self):
        """Декодирование обратно даёт исходные команды."""
        program = [Instruction(6, 283), Instruction(9, 242),
                   Instruction(0, 780), Instruction(10, 399)]
        self.assertEqual(decode_program(to_machine_code(program)), program)

    def test_unknown_opcode(self):
        """Неизвестный код команды - ошибка."""
        with self.assertRaises(DecodeError):
            decode_program(bytes([0x0F]))

    def test_truncated(self):
        """Обрезанная команда - ошибка."""
        with self.assertRaises(DecodeError):
            decode_program(bytes([0xB6, 0x11]))

    def test_reserved_bits(self):
        """Ненулевые зарезервированные биты - ошибка."""
        with self.assertRaises(DecodeError):
            decode_program(bytes([0x06, 0x00, 0x00, 0x80]))

    def test_empty_file(self):
        """Пустой файл - пустая память команд."""
        self.assertEqual(decode_program(b""), [])


class MemoryTests(unittest.TestCase):
    """Команды загрузки константы, чтения и записи."""

    def test_load_const(self):
        """load_const кладёт константу в аккумулятор."""
        machine = machine_for(Instruction(6, 42))
        machine.run()
        self.assertEqual(machine.accumulator, 42)

    def test_write_then_read(self):
        """write сохраняет аккумулятор, read возвращает значение."""
        machine = machine_for(Instruction(6, 7), Instruction(0, 5),
                              Instruction(6, 0), Instruction(9, 5))
        machine.run()
        self.assertEqual(machine.data[5], 7)
        self.assertEqual(machine.accumulator, 7)

    def test_memories_are_separate(self):
        """Память команд и данных - разные массивы."""
        machine = machine_for(Instruction(6, 1))
        machine.run()
        self.assertIsNot(machine.program, machine.data)
        self.assertEqual(len(machine.program), 1)

    def test_address_out_of_memory(self):
        """Адрес за пределами памяти данных - ошибка."""
        machine = Machine([Instruction(0, 10)], memory_size=10)
        with self.assertRaises(ExecutionError):
            machine.run()

    def test_copy_array_example(self):
        """Пример 02 копирует массив с адресов 10..14 на 20..24."""
        machine = support.run_example("02_copy_array.json")
        self.assertEqual(machine.data[10:15], [11, 22, 33, 44, 55])
        self.assertEqual(machine.data[20:25], [11, 22, 33, 44, 55])


class DumpTests(unittest.TestCase):
    """Дамп памяти в формате CSV."""

    def setUp(self):
        """Создаёт временный файл дампа."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.path = os.path.join(self.tmp, "dump.csv")

    def test_dump_content(self):
        """Дамп содержит заголовок и строки адрес,значение."""
        machine = support.run_example("02_copy_array.json")
        write_dump(machine, self.path, 10, 12)
        with open(self.path, encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        self.assertEqual(rows, [["address", "value"], ["10", "11"],
                                ["11", "22"], ["12", "33"]])

    def test_bad_range(self):
        """Некорректный диапазон адресов - ошибка."""
        machine = machine_for(Instruction(6, 1))
        for start, end in ((-1, 3), (5, 2), (0, 70000)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ExecutionError):
                    write_dump(machine, self.path, start, end)


class VmCliTests(unittest.TestCase):
    """Запуск src/vm.py как отдельной программы."""

    def test_pipeline(self):
        """asm.py + vm.py: копирование массива через CLI."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = os.path.join(tmp, "p.bin")
            dump = os.path.join(tmp, "d.csv")
            source = support.example("02_copy_array.json")
            support.run_tool("asm.py", source, binary)
            result = support.run_tool("vm.py", binary, dump,
                                      "--range", "20", "24")
            self.assertEqual(result.returncode, 0)
            with open(dump, encoding="utf-8", newline="") as handle:
                rows = list(csv.reader(handle))
        self.assertEqual([row[1] for row in rows[1:]],
                         ["11", "22", "33", "44", "55"])

    def test_missing_binary(self):
        """Отсутствующий бинарный файл - код возврата 1."""
        result = support.run_tool("vm.py", "no.bin", "d.csv",
                                  "--range", "0", "1")
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
