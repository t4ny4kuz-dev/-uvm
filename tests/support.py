"""Общие вспомогательные средства для тестов."""

import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "src")
EXAMPLES = os.path.join(ROOT, "examples")
sys.path.insert(0, SRC)


def example(name):
    """Возвращает путь к примеру программы."""
    return os.path.join(EXAMPLES, name)


def read_text(path):
    """Читает текстовый файл в UTF-8."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def run_tool(script, *args):
    """Запускает CLI-скрипт из src, возвращает CompletedProcess."""
    command = [sys.executable, os.path.join(SRC, script), *args]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(command, capture_output=True, text=True,
                          encoding="utf-8", env=env)


def run_example(name, memory_size=None):
    """Ассемблирует пример, выполняет его и возвращает Machine."""
    from assembler import parse_program, to_machine_code
    from interpreter import DATA_MEMORY_SIZE, Machine
    from isa import decode_program

    code = to_machine_code(parse_program(read_text(example(name))))
    machine = Machine(decode_program(code),
                      memory_size or DATA_MEMORY_SIZE)
    machine.run()
    return machine
