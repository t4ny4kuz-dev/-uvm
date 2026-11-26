"""Этап 1: CLI ассемблера в режиме тестирования."""

import os
import tempfile
import unittest

import support


class AsmCliTests(unittest.TestCase):
    """Запуск src/asm.py как отдельной программы."""

    def setUp(self):
        """Создаёт временный каталог для результатов."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = os.path.join(tmp.name, "program.bin")

    def test_test_mode_prints_fields(self):
        """В режиме тестирования печатаются поля команд."""
        source = support.example("01_spec_tests.json")
        result = support.run_tool("asm.py", source, self.out, "--test")
        self.assertEqual(result.returncode, 0)
        lines = result.stdout.splitlines()
        self.assertEqual(lines, ["A=6, B=283", "A=9, B=242",
                                 "A=0, B=780", "A=10, B=399"])

    def test_missing_source(self):
        """Отсутствующий исходный файл - код возврата 1."""
        result = support.run_tool("asm.py", "no_such.json", self.out)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Ошибка", result.stderr)


if __name__ == "__main__":
    unittest.main()
