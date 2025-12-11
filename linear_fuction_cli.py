import subprocess
import json
import sys


def create_linear_function():
    """Создает линейную функцию y = a*x + b"""
    params = json.dumps({"a": 2.5, "b": 1.7})
    input_sig = json.dumps(["float"])

    cmd = [
        "python", "cli.py", "create", "linear",
        "--code", "def f(x, a, b):\n  return a * x + b",
        "--params", params,
        "--input-signature", input_sig,
        "--output-signature", "float"
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Ошибка создания функции: {result.stderr}")
        sys.exit(1)
    print("Функция успешно создана")


def calculate_linear(x_value):
    """Вычисляет значение линейной функции для заданного x"""
    cmd = ["python", "cli.py", "call", "linear", str(x_value)]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Ошибка вычисления: {result.stderr}")
        return None

    try:
        response = json.loads(result.stdout)
        return response["result"]
    except (json.JSONDecodeError, KeyError):
        print(f"Некорректный ответ: {result.stdout}")
        return None


def main():
    create_linear_function()

    test_values = [0, 1, 2.5, 10]
    for x in test_values:
        result = calculate_linear(x)
        if result is not None:
            print(f"f({x}) = {result}")


if __name__ == "__main__":
    main()
