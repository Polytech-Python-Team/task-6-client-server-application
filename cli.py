import click
from function_manager import FunctionManager
from models import FunctionCreate, FunctionMetadata, FunctionSignature, FunctionExecuteRequest

func_manager = FunctionManager()


@click.group()
def cli():
    """Управление параметризованными функциями."""
    pass


@cli.command()
@click.argument('name')
@click.option('--code', prompt='Код функции', help='Тело функции на Python')
@click.option('--input-param', '-i', multiple=True, required=True, help='Имя входного параметра x')
@click.option('--param-name', '-p', multiple=True, required=True, help='Имя параметра λ')
@click.option('--output-type', '-o', type=click.Choice(['int', 'float', 'str', 'bool']), default='float',
              help='Тип возвращаемого значения')
@click.option('--description', '-d', default='', help='Описание функции')
def create(name, code, input_param, param_name, output_type, description):
    """Создать новую функцию."""
    signature = FunctionSignature(input_params=list(input_param), param_names=list(param_name), output_type=output_type)
    metadata = FunctionMetadata(name=name, signature=signature, description=description)
    function_create = FunctionCreate(metadata=metadata, code=code)
    try:
        result = func_manager.create_function(function_create)
        click.echo(f"✅ Функция '{result.metadata.name}' успешно создана. ID: {result.id}")
    except Exception as e:
        click.echo(f"❌ Ошибка: {e}")


@cli.command()
@click.argument('func_id')
def info(func_id):
    """Получить информацию о функции."""
    func = func_manager.get_function(func_id)
    if not func:
        click.echo(f"❌ Функция с ID '{func_id}' не найдена.")
        return
    click.echo(f"🔹 Имя: {func.metadata.name}")
    click.echo(f"📝 Описание: {func.metadata.description}")
    click.echo(f"📊 Входные параметры: {func.metadata.signature.input_params}")
    click.echo(f"⚙️  Параметры: {func.metadata.signature.param_names}")
    click.echo(f"📈 Тип выхода: {func.metadata.signature.output_type}")
    click.echo(f"🧩 Код:\n{func.code}")


@cli.command()
def funclist():
    """Показать список всех функций."""
    functions = func_manager.list_functions()
    if not functions:
        click.echo("Нет сохраненных функций.")
        return
    for func in functions:
        click.echo(f"ID: {func.id} | Имя: {func.metadata.name} | Описание: {func.metadata.description}")


@cli.command()
@click.argument('func_id')
@click.option('--input', '-i', multiple=True, help='Входной параметр в формате key=value')
@click.option('--param', '-p', multiple=True, help='Параметр функции в формате key=value')
def execute(func_id, input, param):
    """Выполнить функцию."""
    input_dict = {}
    for item in input:
        key, value = item.split('=', 1)
        input_dict[key] = float(value)

    param_dict = {}
    for item in param:
        key, value = item.split('=', 1)
        param_dict[key] = float(value)

    request = FunctionExecuteRequest(input_values=input_dict, param_values=param_dict)
    try:
        result = func_manager.execute_function(func_id, request)
        click.echo(f"✅ Результат: {result.result} (время выполнения: {result.execution_time_ms:.2f} мс)")
    except Exception as e:
        click.echo(f"❌ Ошибка: {e}")


@cli.command()
@click.argument('func_id')
def delete(func_id):
    """Удалить функцию."""
    if func_manager.delete_function(func_id):
        click.echo(f"✅ Функция с ID '{func_id}' удалена.")
    else:
        click.echo(f"❌ Функция с ID '{func_id}' не найдена.")


if __name__ == '__main__':
    cli()
