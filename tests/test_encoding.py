"""Этап 2: перевод в машинный код (тесты из спецификации УВМ)."""

import unittest

import support
from assembler import format_bytes, parse_program, to_machine_code
from errors import AssemblerError
from isa import Instruction, encode

SPEC_BYTES = [
    (Instruction(6, 283), [0xB6, 0x11, 0x00, 0x00]),
    (Instruction(9, 242), [0x29, 0x0F, 0x00, 0x00, 0x00]),
    (Instruction(0, 780), [0xC0, 0x30, 0x00, 0x00, 0x00]),
    (Instruction(10, 399), [0xFA, 0x18, 0x00, 0x00, 0x00]),
]


class EncodeTests(unittest.TestCase):
    """Кодирование отдельных команд."""

    def test_spec_vectors(self):
        """Каждая команда даёт байты из спецификации."""
        for instruction, expected in SPEC_BYTES:
            with self.subTest(instruction=instruction):
                self.assertEqual(list(encode(instruction)), expected)

    def test_sizes(self):
        """load_const занимает 4 байта, остальные - 5."""
        self.assertEqual(len(encode(Instruction(6, 0))), 4)
        for code in (9, 0, 10):
            self.assertEqual(len(encode(Instruction(code, 0))), 5)

    def test_operand_out_of_range(self):
        """Слишком большой операнд не кодируется."""
        with self.assertRaises(AssemblerError):
            encode(Instruction(6, 1 << 27))


class ProgramTests(unittest.TestCase):
    """Кодирование целых программ."""

    def test_example_matches_all_spec_bytes(self):
        """Пример 01 даёт все байтовые последовательности спецификации."""
        text = support.read_text(support.example("01_spec_tests.json"))
        code = to_machine_code(parse_program(text))
        expected = [byte for _, chunk in SPEC_BYTES for byte in chunk]
        self.assertEqual(list(code), expected)

    def test_format_bytes(self):
        """Байты печатаются в формате 0xNN через запятую."""
        self.assertEqual(format_bytes(bytes([0xB6, 0x11, 0, 0])),
                         "0xB6, 0x11, 0x00, 0x00")


if __name__ == "__main__":
    unittest.main()
