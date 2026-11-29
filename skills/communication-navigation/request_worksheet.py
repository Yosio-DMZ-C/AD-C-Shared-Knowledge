#!/usr/bin/env python3
"""Assemble an AI-authored request without inventing or changing its contents.
No network, queue, delivery, approval, ID generation, or semantic validation.
"""
import argparse
import json
from pathlib import Path

FIELDS = (
    ('WHAT', '仕事'), ('WHY', '目的'), ('KEEP', '維持する条件'),
    ('RULE', '制約・裁量'), ('INPUT', '入力・取得経路'),
    ('DONE', '完成条件'), ('RETURN', '返却先・形式'),
)


def render(data):
    if not isinstance(data, dict):
        raise ValueError('input must be a JSON object')
    allowed = {'title', *(key for key, _ in FIELDS)}
    unknown = data.keys() - allowed
    if unknown:
        raise ValueError('unknown keys: ' + ', '.join(sorted(unknown)))
    for key, value in data.items():
        if not isinstance(value, str):
            raise ValueError(f'{key} must be a string')
    parts = []
    title = data.get('title', '')
    if title.strip():
        if '\n' in title or '\r' in title:
            raise ValueError('title must be one line')
        parts.append(title)
    for key, label in FIELDS:
        value = data.get(key, '')
        if value.strip():
            parts.append(f'【{label}｜{key}】\n{value}')
    if not any(data.get(key, '').strip() for key, _ in FIELDS):
        raise ValueError('no request content')
    return '\n\n'.join(parts) + '\n'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input', type=Path, help='local UTF-8 JSON, title and/or seven string fields')
    cli.add_argument('--output', type=Path, help='optional local UTF-8 text output; default stdout')
    args = cli.parse_args()
    try:
        result = render(json.loads(args.input.read_text(encoding='utf-8-sig')))
        if args.output:
            with args.output.open('x', encoding='utf-8', newline='') as f:
                f.write(result)
        else:
            print(result, end='')
    except (OSError, ValueError) as exc:
        cli.exit(2, f'{type(exc).__name__}: {exc}\n')


if __name__ == '__main__':
    main()
