import uuid
import time
from pathlib import Path
from typing import Optional
from storage import save_function, load_function, list_all_functions
from models import FunctionCreate, FunctionResponse, FunctionExecuteRequest, FunctionExecuteResponse


class FunctionManager:
    def __init__(self):
        self.functions = {}
        self._load_all_from_storage()

    def _load_all_from_storage(self):
        """Загружает все функции из хранилища при старте."""
        for func_id in list_all_functions():
            data = load_function(func_id)
            if data:
                self.functions[func_id] = data

    def create_function(self, function_create: FunctionCreate) -> FunctionResponse:
        """Создает новую функцию."""
        # Проверяем уникальность имени
        func_name = function_create.metadata.name
        existing_func = self.get_function_by_name(func_name)
        if existing_func:
            raise ValueError(f"Функция с именем '{func_name}' уже существует")

        func_id = str(uuid.uuid4())
        function_data = {
            "id": func_id,
            "metadata": function_create.metadata.dict(),
            "code": function_create.code
        }
        save_function(func_id, function_data)
        self.functions[func_id] = function_data
        return FunctionResponse(**function_data)

    def get_function_by_name(self, func_name: str) -> Optional[FunctionResponse]:
        """Получает функцию по имени."""
        for func_data in self.functions.values():
            if func_data["metadata"]["name"] == func_name:
                return FunctionResponse(**func_data)
        return None

    def get_function(self, func_identifier: str) -> Optional[FunctionResponse]:
        """Получает функцию по ID или имени."""
        # Сначала пытаемся найти по ID
        func_data = self.functions.get(func_identifier)
        if func_data:
            return FunctionResponse(**func_data)

        # Если не нашли по ID, ищем по имени
        return self.get_function_by_name(func_identifier)

    def list_functions(self) -> list[FunctionResponse]:
        """Возвращает список всех функций."""
        return [FunctionResponse(**data) for data in self.functions.values()]

    def delete_function(self, func_identifier: str) -> bool:
        """Удаляет функцию по ID или имени."""
        func = self.get_function(func_identifier)
        if not func:
            return False

        func_id = func.id

        # Удаляем из памяти
        if func_id in self.functions:
            del self.functions[func_id]

        # Удаляем файл
        file_path = Path("functions_data") / f"{func_id}.json"
        if file_path.exists():
            file_path.unlink()
            return True
        return False

    def execute_function(self, func_identifier: str, request: FunctionExecuteRequest) -> FunctionExecuteResponse:
        """Выполняет функцию с переданными параметрами."""
        func = self.get_function(func_identifier)
        if not func:
            raise ValueError(f"Функция '{func_identifier}' не найдена.")

        metadata = func.metadata
        code = func.code

        expected_input_params = set(metadata.signature.input_params)
        expected_param_names = set(metadata.signature.param_names)
        provided_input_params = set(request.input_values.keys())
        provided_param_names = set(request.param_values.keys())

        if expected_input_params != provided_input_params:
            raise ValueError(
                f"Неверные входные параметры. Ожидается: {expected_input_params}, получено: {provided_input_params}"
            )
        if expected_param_names != provided_param_names:
            raise ValueError(
                f"Неверные параметры функции. Ожидается: {expected_param_names}, получено: {provided_param_names}"
            )

        exec_globals = {}
        exec(code, exec_globals)

        func_name = metadata.name
        if func_name not in exec_globals:
            raise ValueError(f"Функция '{func_name}' не определена в предоставленном коде.")

        func = exec_globals[func_name]

        start_time = time.perf_counter()
        try:
            all_args = {**request.input_values, **request.param_values}
            result = func(**all_args)
        except Exception as e:
            raise RuntimeError(f"Ошибка при выполнении функции: {e}")
        end_time = time.perf_counter()

        expected_type = metadata.signature.output_type
        if expected_type == "int" and not isinstance(result, int):
            result = int(result)
        elif expected_type == "float" and not isinstance(result, float):
            result = float(result)
        elif expected_type == "str" and not isinstance(result, str):
            result = str(result)
        elif expected_type == "bool" and not isinstance(result, bool):
            result = bool(result)

        execution_time_ms = (end_time - start_time) * 1000
        return FunctionExecuteResponse(result=result, execution_time_ms=execution_time_ms)
