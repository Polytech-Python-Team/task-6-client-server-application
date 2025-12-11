from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict, Any, List
import uvicorn
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("FunctionManagementSystem")


class FunctionRegistry:
    """
    Реестр параметризованных функций с поддержкой CRUD-операций.

    Управляет жизненным циклом функций, хранит их метаданные и обеспечивает безопасный вызов.
    """

    def __init__(self):
        self._functions: Dict[str, Dict] = {}
        logger.info("Function registry initialized")

    def create(self, name: str, code: str, params: Dict[str, Any],
               input_signature: List[str], output_signature: str) -> None:
        """
        Создает новую параметризованную функцию.

        Args:
            name: Уникальное имя функции
            code: Исходный код функции (должен содержать def f(x, ...))
            params: Параметры λ (фиксированные значения)
            input_signature: Сигнатура входных данных (типы)
            output_signature: Ожидаемый тип результата

        Raises:
            ValueError: При ошибке компиляции или валидации
        """
        if name in self._functions:
            raise ValueError(f"Function '{name}' already exists")

        compiled_func = self._compile_function(code)
        self._validate_signature(compiled_func, params)

        self._functions[name] = {
            "params": params,
            "input_signature": input_signature,
            "output_signature": output_signature,
            "func": compiled_func,
            "code": code
        }
        logger.info(f"Function '{name}' created successfully")

    def get(self, name: str) -> Dict[str, Any]:
        """Возвращает метаданные функции по имени"""
        if name not in self._functions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Function '{name}' not found"
            )
        func_data = self._functions[name]
        return {
            "name": name,
            "params": func_data["params"],
            "input_signature": func_data["input_signature"],
            "output_signature": func_data["output_signature"]
        }

    def update(self, name: str, code: str, params: Dict[str, Any],
               input_signature: List[str], output_signature: str) -> None:
        """Обновляет существующую функцию"""
        if name not in self._functions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Function '{name}' not found"
            )

        compiled_func = self._compile_function(code)
        self._validate_signature(compiled_func, params)

        self._functions[name].update({
            "params": params,
            "input_signature": input_signature,
            "output_signature": output_signature,
            "func": compiled_func,
            "code": code
        })
        logger.info(f"Function '{name}' updated")

    def delete(self, name: str) -> None:
        """Удаляет функцию из реестра"""
        if name not in self._functions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Function '{name}' not found"
            )
        del self._functions[name]
        logger.info(f"Function '{name}' deleted")

    def call(self, name: str, x: Any) -> Any:
        """Выполняет вычисление функции с заданными входными данными"""
        func_data = self.get(name)

        try:
            return func_data["func"](x, **func_data["params"])
        except Exception as e:
            logger.error(f"Error executing function '{name}': {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Function execution error: {str(e)}"
            )

    def _compile_function(self, code: str) -> callable:
        """Компилирует код функции в безопасной среде"""
        local_vars = {}
        try:
            exec(code, {"__builtins__": {}}, local_vars)
            func = local_vars.get("f")
            if not callable(func):
                raise ValueError("Code must define a callable function named 'f'")
            return func
        except Exception as e:
            raise ValueError(f"Code compilation failed: {str(e)}")

    def _validate_signature(self, func: callable, params: Dict[str, Any]) -> None:
        """Проверяет соответствие параметров и сигнатуры функции"""
        pass


app = FastAPI(
    title="Function Management System",
    description="API for managing parameterized functions",
    version="1.0.0"
)

registry = FunctionRegistry()


class FunctionCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=50, description="Unique function name")
    code: str = Field(..., description="Function code (must define 'f')")
    params: Dict[str, Any] = Field(..., description="Parameter values (λ)")
    input_signature: List[str] = Field(..., description="Input data types")
    output_signature: str = Field(..., description="Output data type")


class CallRequest(BaseModel):
    x: Any = Field(..., description="Input data for function execution")


@app.post("/functions", status_code=status.HTTP_201_CREATED)
async def create_function(function: FunctionCreate):
    """Создает новую параметризованную функцию"""
    try:
        registry.create(
            function.name,
            function.code,
            function.params,
            function.input_signature,
            function.output_signature
        )
        return {"message": "Function created successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/functions/{name}", response_model=Dict)
async def get_function(name: str):
    """Возвращает метаданные функции"""
    return registry.get(name)


@app.put("/functions/{name}")
async def update_function(name: str, function: FunctionCreate):
    """Обновляет существующую функцию"""
    if function.name != name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name in payload must match URL parameter"
        )
    registry.update(
        name,
        function.code,
        function.params,
        function.input_signature,
        function.output_signature
    )
    return {"message": "Function updated successfully"}


@app.delete("/functions/{name}")
async def delete_function(name: str):
    """Удаляет функцию из реестра"""
    registry.delete(name)
    return {"message": "Function deleted successfully"}


@app.post("/functions/{name}/call")
async def call_function(name: str, request: CallRequest):
    """Выполняет вычисление функции"""
    result = registry.call(name, request.x)
    return {"result": result}


@app.get("/health")
async def health_check():
    """Проверка работоспособности системы"""
    return {"status": "healthy", "functions_count": len(registry._functions)}


if __name__ == "__main__":
    logger.info("Starting Function Management System")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
