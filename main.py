from fastapi import FastAPI, HTTPException
from function_manager import FunctionManager
from models import FunctionCreate, FunctionResponse, FunctionExecuteRequest, FunctionExecuteResponse

app = FastAPI(title="Function Server API")

func_manager = FunctionManager()


@app.post("/functions/", response_model=FunctionResponse, status_code=201)
async def create_function(function: FunctionCreate):
    """Создать новую функцию."""
    try:
        return func_manager.create_function(function)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/functions/{func_id}", response_model=FunctionResponse)
async def get_function(func_id: str):
    """Получить информацию о функции."""
    func = func_manager.get_function(func_id)
    if not func:
        raise HTTPException(status_code=404, detail="Функция не найдена")
    return func


@app.get("/functions/", response_model=list[FunctionResponse])
async def list_functions():
    """Получить список всех функций."""
    return func_manager.list_functions()


@app.delete("/functions/{func_id}", status_code=204)
async def delete_function(func_id: str):
    """Удалить функцию."""
    if not func_manager.delete_function(func_id):
        raise HTTPException(status_code=404, detail="Функция не найдена")
    return {"message": "Функция удалена"}


@app.post("/functions/{func_id}/execute", response_model=FunctionExecuteResponse)
async def execute_function(func_id: str, request: FunctionExecuteRequest):
    """Выполнить функцию."""
    try:
        return func_manager.execute_function(func_id, request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
