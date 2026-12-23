"""Validate the documented operations and examples locally, without HTTP calls."""
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate
import yaml

ROOT = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_pairs(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate JSON property')
    return result


def invalid_constant(value):
    raise ValueError(f'not JSON: {value}')


def check_query(method, path, op, raw):
    request = urlsplit(raw)
    require(method == 'GET' and request.path == path, 'incorrect example route')
    params = {p['name']: p for p in op['parameters'] if p['in'] == 'query'}
    values = parse_qs(request.query, keep_blank_values=True)
    require(set(values) <= params.keys(), 'unknown query field')
    for name, param in params.items():
        require(not param.get('required') or name in values, f'missing {name}')
        if name in values:
            schema = param['schema']
            require(len(values[name]) == 1, f"duplicate scalar query parameter: {name}")
            value = values[name][0]
            Draft202012Validator(schema).validate(int(value) if schema['type'] == 'integer' else value)


def main():
    text = (ROOT / 'README.md').read_text(encoding='utf-8')
    spec = yaml.safe_load((ROOT / 'openapi.yaml').read_text(encoding='utf-8'))
    validate(spec)
    paths = spec['paths']
    headings = re.findall(r'^### `([A-Z]+) (/[^`]+)`$', text, re.M)
    operations = {(method.upper(), path) for path, entry in paths.items() for method in entry}
    require(set(headings) == operations and len(headings) == len(operations) == 13,
            'README and OpenAPI operation inventory must agree')
    require(len(paths) == 7, 'unexpected path count')
    schemas = spec['components']['schemas']

    def check(schema, value):
        validator = Draft202012Validator({'components': spec['components'], **schema},
                                         format_checker=FormatChecker())
        validator.validate(value)

    examples = re.findall(r'^```json\s*\n(.*?)^```$', text, re.S | re.M)
    require(len(examples) == text.count('```json') == 16, 'missing or unclosed JSON example')
    samples = [json.loads(block, object_pairs_hook=unique_pairs, parse_constant=invalid_constant)
               for block in examples]
    for name, sample in zip(('Success', 'Error', 'RecipePage'), samples[:3], strict=True):
        check(schemas[name], sample)
    page = samples[2]['pagination']
    require(page['total_pages'] == (page['total'] + page['limit'] - 1) // page['limit'],
            'pagination arithmetic mismatch')
    check(schemas['ReplaceRecipe'], samples[4])
    sections = re.split(r'^### `([A-Z]+) (/[^`]+)`$', text, flags=re.M)
    for method, path, section in zip(sections[1::3], sections[2::3], sections[3::3], strict=True):
        op = paths[path][method.lower()]
        blocks = re.findall(r'^```json\s*\n(.*?)^```$', section, re.S | re.M)
        for block in blocks:
            payload = json.loads(block)
            source = op['responses']['2XX'] if 'success' in payload else op['requestBody']
            check(source['content']['application/json']['schema'], payload)
        for raw in re.findall(r'^GET (/\S+)$', section, re.M):
            check_query(method, path, op, raw)
    try:
        check_query('GET', '/api/v1/recipes', paths['/api/v1/recipes']['get'],
                    '/api/v1/recipes?page=1&page=bad')
    except ValueError as exc:
        require('duplicate scalar' in str(exc), 'wrong query error')
    else:
        raise ValueError('duplicate page silently accepted')
    for name, bad in [('PatchRecipe', {}), ('CreateRecipe', {'name': 'abc'}),
                      ('ReplaceReview', {'rating': 6}), ('Toggle', {'user_identifier': 'demo'})]:
        require(not Draft202012Validator(schemas[name]).is_valid(bad), f'accepted invalid {name}')
    print(f'{len(samples)} JSON examples; {len(operations)} operations; {len(paths)} paths; OpenAPI valid')


if __name__ == '__main__':
    main()
