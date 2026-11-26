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
