"""Этапы 1-2: CLI ассемблера, байты, размер и бинарный файл."""

import os
import tempfile
import unittest

import support

EXPECTED_STDOUT = [
    "Размер двоичного файла: 19 байт",
    "A=6, B=283",
    "0xB6, 0x11, 0x00, 0x00",
    "A=9, B=242",
    "0x29, 0x0F, 0x00, 0x00, 0x00",
    "A=0, B=780",
    "0xC0, 0x30, 0x00, 0x00, 0x00",
    "A=10, B=399",
    "0xFA, 0x18, 0x00, 0x00, 0x00",
]


class AsmCliTests(unittest.TestCase):
    """Запуск src/asm.py как отдельной программы."""

    def setUp(self):
        """Создаёт временный каталог для результатов."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = os.path.join(tmp.name, "program.bin")

    def test_test_mode_prints_fields_and_bytes(self):
        """Режим тестирования печатает размер, поля и байты."""
        source = support.example("01_spec_tests.json")
        result = support.run_tool("asm.py", source, self.out, "--test")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.splitlines(), EXPECTED_STDOUT)

    def test_binary_file_is_written(self):
        """Бинарный файл содержит машинный код всех тестов."""
        source = support.example("01_spec_tests.json")
        support.run_tool("asm.py", source, self.out)
        with open(self.out, "rb") as handle:
            data = handle.read()
        self.assertEqual(len(data), 19)
        self.assertEqual(data[:4], bytes([0xB6, 0x11, 0, 0]))

    def test_missing_source(self):
        """Отсутствующий исходный файл - код возврата 1."""
        result = support.run_tool("asm.py", "no_such.json", self.out)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Ошибка", result.stderr)


if __name__ == "__main__":
    unittest.main()
