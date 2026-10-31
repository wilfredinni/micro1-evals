"""Validate tool structures with the same JSON Schema exposed to the agent."""

import json
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

from .adapter import ToolError

ROOT = Path(__file__).resolve().parent.parent


def tool_schema(name):
    task = json.loads((ROOT / 'public/resume_regression.json').read_text())
    return next(tool['parameters'] for tool in task['tools'] if tool['name'] == name)


def validate_format(value, schema, path):
    try:
        json.dumps(value, allow_nan=False)
    except (TypeError, ValueError, RecursionError) as exc:
        raise ToolError(f'{path}: expected finite JSON values') from exc
    error = best_match(Draft202012Validator(schema).iter_errors(value))
    if error is None:
        return
    field = path + ''.join(f'[{key}]' if isinstance(key, int) else f'.{key}' for key in error.absolute_path)
    if error.validator == 'required':
        missing = next(key for key in error.validator_value if key not in error.instance)
        field += '.' + missing
    if error.validator == 'type':
        kind = {dict: 'object', list: 'array', str: 'string', bool: 'boolean', type(None): 'null'}.get(type(error.instance), 'number')
        message = f'expected {error.validator_value}, received {kind}'
        if error.validator_value == 'object' and isinstance(error.instance, str):
            message += '; send an object, not a JSON-encoded string'
    else:
        message = error.message
    raise ToolError(f'{field}: {message}')


def validate_tool(name, arguments):
    validate_format(arguments, tool_schema(name), name)
