# Задание 6. Клиент-серверное приложение

Требуется реализовать:

1. Серверный компонент системы управления и исполнения параметрированными функциями:
   - Система оперирует основным типом объекта — параметрированной функцией вещественных переменных $y=f(x,\lambda)$
   - Объектами функций можно управлять (создание, обновление, запрос, удаление) — CRUD
   - Можно запрашивать вычисление функций на входных параметрах х
   - Запрос функции позволяет получить ее имя, сигнатуру входа, сигнатуры выхода, набор параметров
   - Система предоставляет два интерфейса:
     * асинхронный НТТР RESTful АРI
     * CLI
2. Примеры клиентских приложений, обращающихся к системе через API и через CLI

---

## Установка проекта

Скачайте проект на компьютер:
```
git clone https://github.com/verycoolteam/task-6-client-server.git
```

- Установите [Python](https://www.python.org/downloads/) (рекомендуется 3.9+).
- Откройте консоль в папке проекта и создайте там виртуальное окружение

```
python -m venv venv
```

Активируйте данное виртуальное окружение
   - Windows:
     ```
     venv\Scripts\activate
     ```

   - Linux:
     ```
     source venv/bin/activate
     ```

- Установите все необходимые модули для работы приложения
```
pip install -r requirements.txt
```

---

### Запуск проекта

Запуск сервера:
```
uvicorn main:app --reload
```
Сервер будет доступен по адресу: <http://localhost:8000>

---

### Проверка работы

#### **Через CLI (`cli.py`)**

```bash
# Создать функцию
python cli.py create linear --code "def linear(x, a, b): return a * x + b" --input-param x --param-name a --param-name b --output-type float --description "Линейная функция"

# Выполнить функцию
python cli.py execute linear --input x=10 --param a=2 --param b=3

# Посмотреть список функций
python cli.py funclist

# Получить информацию о функции
python cli.py info linear
```

#### **Через API (например, `curl`)**

- Примечание: приведенная ниже запись корректна только для выполнения в Microsoft Powershell

```bash
# Создать функцию
$body = '{
    "metadata": {
        "name": "quadratic",
        "signature": {
            "input_params": ["x"],
            "output_type": "float",
            "param_names": ["a", "b", "c"]
        },
        "description": "Квадратичная функция: y = a*x^2 + b*x + c"
    },
    "code": "def quadratic(x, a, b, c): return a * x**2 + b * x + c"
}'

Invoke-WebRequest -Uri "http://127.0.0.1:8000/functions/" -Method POST -ContentType "application/json" -Body $body

# Выполнить функцию
$body2 = '{"input_values": {"x": 2}, "param_values": {"a": 1, "b": -3, "c": 1}}'
Invoke-WebRequest -Uri "http://127.0.0.1:8000/functions/quadratic/execute" -Method POST -ContentType "application/json" -Body $body2
```

> 💡 Документация API доступна по адресу:  
> <http://localhost:8000/docs> (Swagger UI)

---
