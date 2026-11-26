"""Этап 4: АЛУ, команда '>='."""

import unittest

import support
from interpreter import Machine
from isa import Instruction


def compare(acc, memory_value):
    """Выполняет acc >= memory[0] и возвращает аккумулятор."""
    machine = Machine([Instruction(6, memory_value), Instruction(0, 0),
                       Instruction(6, acc), Instruction(10, 0)])
    machine.run()
    return machine.accumulator


class GeTests(unittest.TestCase):
    """Команда '>=' над аккумулятором и значением в памяти."""

    def test_greater(self):
        """Больше - результат 1."""
        self.assertEqual(compare(7, 5), 1)

    def test_equal(self):
        """Равно - результат 1."""
        self.assertEqual(compare(5, 5), 1)

    def test_less(self):
        """Меньше - результат 0."""
        self.assertEqual(compare(5, 9), 0)

    def test_zero_cases(self):
        """Сравнения с нулём."""
        self.assertEqual(compare(0, 0), 1)
        self.assertEqual(compare(0, 1), 0)

    def test_second_operand_is_memory(self):
        """Второй операнд берётся из памяти по адресу B."""
        machine = Machine([Instruction(6, 100), Instruction(0, 3),
                           Instruction(6, 50), Instruction(10, 3)])
        machine.run()
        self.assertEqual(machine.accumulator, 0)

    def test_demo_example(self):
        """Пример 03: результаты сравнений сохранены в память."""
        machine = support.run_example("03_ge_demo.json")
        self.assertEqual(machine.data[10:14], [1, 1, 0, 1])


if __name__ == "__main__":
    unittest.main()
