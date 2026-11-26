"""Этап 5: тестовая задача и примеры программ."""

import csv
import os
import tempfile
import unittest

import support

VECTOR_BASE = 0
SCALAR_ADDRESS = 10
RESULT_BASE = 20
VECTOR_LENGTH = 5
CASES = {
    "04_task_vector_ge_235.json": ([100, 235, 300, 234, 1000], 235),
    "05_vector_ge_small.json": ([0, 1, 2, 3, 4], 2),
    "06_vector_ge_descending.json": ([500, 400, 300, 200, 100], 300),
    "07_vector_ge_big_numbers.json":
        ([1000000, 5, 99999999, 250, 235], 1000000),
}


def slice_of(machine, base):
    """Возвращает вектор длины 5 из памяти данных."""
    return machine.data[base:base + VECTOR_LENGTH]


class VectorGeTests(unittest.TestCase):
    """Поэлементное '>=' над вектором и числом."""

    def test_examples(self):
        """Результат - вектор из 0 и 1 в отдельной области памяти."""
        for name, (vector, scalar) in CASES.items():
            with self.subTest(example=name):
                machine = support.run_example(name)
                expected = [int(item >= scalar) for item in vector]
                self.assertEqual(slice_of(machine, VECTOR_BASE), vector)
                self.assertEqual(machine.data[SCALAR_ADDRESS], scalar)
                self.assertEqual(slice_of(machine, RESULT_BASE), expected)

    def test_task_result(self):
        """Задача варианта: вектор >= 235 даёт [0, 1, 1, 0, 1]."""
        machine = support.run_example("04_task_vector_ge_235.json")
        self.assertEqual(slice_of(machine, RESULT_BASE), [0, 1, 1, 0, 1])

    def test_cli_dump(self):
        """Дамп в CSV через CLI соответствует результату задачи."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = os.path.join(tmp, "task.bin")
            dump = os.path.join(tmp, "task.csv")
            source = support.example("04_task_vector_ge_235.json")
            support.run_tool("asm.py", source, binary)
            support.run_tool("vm.py", binary, dump, "--range", "0", "24")
            with open(dump, encoding="utf-8", newline="") as handle:
                rows = list(csv.reader(handle))
        values = {int(row[0]): int(row[1]) for row in rows[1:]}
        self.assertEqual([values[20 + i] for i in range(5)],
                         [0, 1, 1, 0, 1])


if __name__ == "__main__":
    unittest.main()
