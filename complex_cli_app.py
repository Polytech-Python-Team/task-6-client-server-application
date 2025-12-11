"""
Сложное CLI-приложение для управления несколькими функциями
--------------------------------------------------------
Демонстрирует полный цикл работы с системой через CLI
"""

import subprocess
import json
import sys
import time
from typing import Dict, Any

class CLIManager:
    """Управление функциями через CLI-интерфейс"""

    def __init__(self):
        self.functions = {}

    def run_cli_command(self, command: list) -> Dict:
        """Выполняет CLI-команду и возвращает результат"""
        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            error_msg = f"CLI error: {result.stderr.strip()}"
            if result.stdout.strip():
                error_msg += f"\nOutput: {result.stdout.strip()}"
            raise RuntimeError(error_msg)

        # Пытаемся распарсить JSON из вывода
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            return {"output": result.stdout.strip()}

    def create_function(self, name: str, code: str, params: Dict,
                        input_sig: list, output_sig: str) -> None:
        """Создает функцию через CLI"""
        params_json = json.dumps(params)
        input_sig_json = json.dumps(input_sig)

        cmd = [
            "python", "cli.py", "create", name,
            "--code", code,
            "--params", params_json,
            "--input-signature", input_sig_json,
            "--output-signature", output_sig
        ]

        try:
            self.run_cli_command(cmd)
            self.functions[name] = {
                "params": params,
                "input_sig": input_sig,
                "output_sig": output_sig
            }
            print(f"✓ Функция '{name}' создана")
        except RuntimeError as e:
            print(f"✗ Ошибка создания функции '{name}': {str(e)}")
            raise

    def call_function(self, name: str, x: Any) -> Any:
        """Вызывает функцию через CLI"""
        if name not in self.functions:
            raise ValueError(f"Функция '{name}' не была создана")

        # Преобразуем x в строку, если это не строка
        x_str = json.dumps(x) if isinstance(x, (dict, list)) else str(x)

        cmd = ["python", "cli.py", "call", name, x_str]

        try:
            result = self.run_cli_command(cmd)
            return result.get("result")
        except RuntimeError as e:
            print(f"✗ Ошибка вызова функции '{name}': {str(e)}")
            return None

    def delete_function(self, name: str) -> None:
        """Удаляет функцию через CLI"""
        if name not in self.functions:
            print(f"Функция '{name}' не существует")
            return

        cmd = ["python", "cli.py", "delete", name]

        try:
            self.run_cli_command(cmd)
            del self.functions[name]
            print(f"✓ Функция '{name}' удалена")
        except RuntimeError as e:
            print(f"✗ Ошибка удаления функции '{name}': {str(e)}")


def main():
    manager = CLIManager()

    # Создаем несколько функций
    try:
        # Линейная функция
        manager.create_function(
            "linear",
            "def f(x, a, b):\n  return a * x + b",
            {"a": 2, "b": 3},
            ["float"],
            "float"
        )

        # Квадратичная функция
        manager.create_function(
            "quadratic",
            "def f(x, a, b, c):\n  return a * x**2 + b * x + c",
            {"a": 1, "b": -2, "c": 1},
            ["float"],
            "float"
        )

        # Тригонометрическая функция
        manager.create_function(
            "sine",
            "import math\ndef f(x, amplitude, frequency):\n  return amplitude * math.sin(frequency * x)",
            {"amplitude": 1.0, "frequency": 1.0},
            ["float"],
            "float"
        )

        # Вычисляем значения
        print("\nВычисляем значения функций:")
        print(f"linear(5) = {manager.call_function('linear', 5)}")
        print(f"quadratic(3) = {manager.call_function('quadratic', 3)}")
        print(f"sine(3.14) = {manager.call_function('sine', 3.14)}")

        # Удаляем функции
        print("\nУдаляем функции:")
        manager.delete_function("sine")
        manager.delete_function("quadratic")
        manager.delete_function("linear")

    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
