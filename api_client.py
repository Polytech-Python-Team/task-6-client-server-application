import requests
import json
from typing import Dict, Any, Optional, List

BASE_URL = "http://localhost:8000"


class FunctionClient:
    """Клиент для взаимодействия с API системы управления функциями"""

    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url

    def create_function(self, name: str, code: str, params: Dict[str, Any],
                        input_signature: List[str], output_signature: str) -> bool:
        """Создает новую функцию через API"""
        endpoint = f"{self.base_url}/functions"
        payload = {
            "name": name,
            "code": code,
            "params": params,
            "input_signature": input_signature,
            "output_signature": output_signature
        }

        try:
            response = requests.post(endpoint, json=payload)
            response.raise_for_status()
            print(f"Функция '{name}' успешно создана")
            return True
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при создании функции: {e}")
            if response.text:
                print(f"Детали: {response.text}")
            return False

    def get_function_metadata(self, name: str) -> Optional[Dict]:
        """Получает метаданные функции"""
        endpoint = f"{self.base_url}/functions/{name}"

        try:
            response = requests.get(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при получении метаданных: {e}")
            return None

    def call_function(self, name: str, x: Any) -> Any:
        """Вызывает функцию с переданными входными данными"""
        endpoint = f"{self.base_url}/functions/{name}/call"
        payload = {"x": x}

        try:
            response = requests.post(endpoint, json=payload)
            response.raise_for_status()
            return response.json()["result"]
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при вызове функции: {e}")
            if response.text:
                print(f"Детали: {response.text}")
            return None


def main():
    client = FunctionClient()

    function_name = "quadratic"
    function_code = """
def f(x, a, b, c):
    return a * x**2 + b * x + c
"""
    function_params = {"a": 1.0, "b": -3.0, "c": 2.0}
    input_signature = ["float"]
    output_signature = "float"

    if client.create_function(
            function_name,
            function_code,
            function_params,
            input_signature,
            output_signature
    ):
        metadata = client.get_function_metadata(function_name)
        if metadata:
            print("\nМетаданные функции:")
            print(json.dumps(metadata, indent=2))

        print("\nВычисляем значения квадратичной функции:")
        for x in range(-5, 6):
            result = client.call_function(function_name, x)
            if result is not None:
                print(f"f({x}) = {result}")


if __name__ == "__main__":
    main()
