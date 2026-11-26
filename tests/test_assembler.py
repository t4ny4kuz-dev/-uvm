"""Этап 1: разбор языка ассемблера и промежуточное представление."""

import unittest

import support
from assembler import format_fields, parse_program
from errors import AssemblerError
from isa import Instruction

SPEC_PROGRAM = (
    '[{"op": "load_const", "arg": 283}, {"op": "read", "arg": 242},'
    ' {"op": "write", "arg": 780}, {"op": "ge", "arg": 399}]'
)
SPEC_FIELDS = [(6, 283), (9, 242), (0, 780), (10, 399)]
MAX_CONST = (1 << 27) - 1
MAX_ADDRESS = (1 << 29) - 1


def one(op, arg):
    """Возвращает JSON программы из одной команды."""
    return f'[{{"op": "{op}", "arg": {arg}}}]'


class SpecFieldsTests(unittest.TestCase):
    """Поля команд совпадают с тестами из спецификации."""

    def test_spec_program_fields(self):
        """Тесты спецификации дают поля A и B из условия."""
        program = parse_program(SPEC_PROGRAM)
        self.assertEqual([(i.a, i.b) for i in program], SPEC_FIELDS)

    def test_format_fields(self):
        """Поля печатаются в виде 'A=6, B=283'."""
        self.assertEqual(format_fields(Instruction(6, 283)), "A=6, B=283")

    def test_example_matches_spec(self):
        """Файл examples/01_spec_tests.json эквивалентен тестам."""
        text = support.read_text(support.example("01_spec_tests.json"))
        program = parse_program(text)
        self.assertEqual([(i.a, i.b) for i in program], SPEC_FIELDS)

    def test_comment_is_allowed(self):
        """Необязательное поле comment игнорируется."""
        text = '[{"op": "read", "arg": 1, "comment": "x"}]'
        self.assertEqual(parse_program(text), [Instruction(9, 1)])


class LimitsTests(unittest.TestCase):
    """Границы значений поля B."""

    def test_max_values_are_accepted(self):
        """Максимальные константа и адрес допустимы."""
        parse_program(one("load_const", MAX_CONST))
        parse_program(one("write", MAX_ADDRESS))

    def test_too_big_values(self):
        """Значения вне ширины поля B - ошибка."""
        for text in (one("load_const", MAX_CONST + 1),
                     one("read", MAX_ADDRESS + 1)):
            with self.subTest(text=text):
                with self.assertRaises(AssemblerError):
                    parse_program(text)

    def test_negative_value(self):
        """Отрицательное значение - ошибка."""
        with self.assertRaises(AssemblerError):
            parse_program(one("write", -1))


class ErrorsTests(unittest.TestCase):
    """Обработка ошибок в исходной программе."""

    def test_invalid_programs(self):
        """Некорректные программы вызывают AssemblerError."""
        bad = ["not json", "{}", "[]", "[1]", '[{"op": "read"}]',
               '[{"arg": 1}]', one("nop", 1), one("read", '"x"'),
               one("read", "true"), one("read", "1.5"), "[{\"op\": []}]",
               '[{"op": "read", "arg": 1, "extra": 2}]']
        for text in bad:
            with self.subTest(text=text):
                with self.assertRaises(AssemblerError):
                    parse_program(text)

    def test_error_has_command_index(self):
        """Сообщение об ошибке содержит номер команды."""
        text = '[{"op": "read", "arg": 1}, {"op": "bad", "arg": 1}]'
        with self.assertRaises(AssemblerError) as ctx:
            parse_program(text)
        self.assertIn("#1", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
