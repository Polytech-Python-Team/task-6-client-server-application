import click
import requests
import json
from typing import Dict, Optional

BASE_URL = "http://localhost:8000"


class FunctionCLIError(Exception):
    """Базовый класс для ошибок CLI"""
    pass


def api_request(method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
    """Выполняет запрос к API и обрабатывает ошибки"""
    url = f"{BASE_URL}{endpoint}"
    try:
        response = getattr(requests, method)(url, json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        if response.status_code == 404:
            raise FunctionCLIError(f"Resource not found: {endpoint}")
        elif response.status_code == 400:
            error = response.json().get("detail", "Bad request")
            raise FunctionCLIError(f"Validation error: {error}")
        else:
            raise FunctionCLIError(f"API error: {str(e)}")


@click.group()
def cli():
    """Система управления параметризованными функциями"""
    pass


@cli.command()
@click.argument('name')
@click.option('--code', required=True, help="Код функции (должен содержать def f(x, ...))")
@click.option('--params', required=True, type=str, help="Параметры λ в формате JSON")
@click.option('--input-signature', required=True, type=str, help="Сигнатура входа (JSON-массив)")
@click.option('--output-signature', required=True, help="Сигнатура выхода")
def create(name: str, code: str, params: str, input_signature: str, output_signature: str):
    """Создает новую функцию"""
    try:
        params_dict = json.loads(params)
        input_sig = json.loads(input_signature)

        response = api_request('post', '/functions', {
            "name": name,
            "code": code,
            "params": params_dict,
            "input_signature": input_sig,
            "output_signature": output_signature
        })
        click.echo(click.style("[DONE] Function created successfully", fg='green'))
    except (json.JSONDecodeError, FunctionCLIError) as e:
        click.echo(click.style(f"[ERROR] {str(e)}", fg='red'))
        raise click.Abort()


@cli.command()
@click.argument('name')
def get(name: str):
    """Получает метаданные функции"""
    try:
        response = api_request('get', f'/functions/{name}')
        click.echo(json.dumps(response, indent=2))
    except FunctionCLIError as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg='red'))


@cli.command()
@click.argument('name')
@click.option('--code', required=True, help="Новый код функции")
@click.option('--params', required=True, type=str, help="Новые параметры λ")
@click.option('--input-signature', required=True, type=str, help="Новая сигнатура входа")
@click.option('--output-signature', required=True, help="Новая сигнатура выхода")
def update(name: str, code: str, params: str, input_signature: str, output_signature: str):
    """Обновляет существующую функцию"""
    try:
        params_dict = json.loads(params)
        input_sig = json.loads(input_signature)

        response = api_request('put', f'/functions/{name}', {
            "name": name,
            "code": code,
            "params": params_dict,
            "input_signature": input_sig,
            "output_signature": output_signature
        })
        click.echo(click.style("✓ Function updated successfully", fg='green'))
    except (json.JSONDecodeError, FunctionCLIError) as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg='red'))
        raise click.Abort()


@cli.command()
@click.argument('name')
def delete(name: str):
    """Удаляет функцию"""
    try:
        api_request('delete', f'/functions/{name}')
        click.echo(click.style("✓ Function deleted successfully", fg='green'))
    except FunctionCLIError as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg='red'))


@cli.command()
@click.argument('name')
@click.argument('x', type=str)
def call(name: str, x: str):
    """Выполняет вычисление функции"""
    try:
        try:
            x_value = json.loads(x)
        except json.JSONDecodeError:
            x_value = x

        response = api_request('post', f'/functions/{name}/call', {"x": x_value})
        click.echo(json.dumps(response, indent=2))
    except FunctionCLIError as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg='red'))


if __name__ == '__main__':
    cli()
