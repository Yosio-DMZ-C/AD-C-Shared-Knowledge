#!/usr/bin/env python3
"""Offline teaching model: guide, inspect, apply, and read back a fictional setting.
Never accesses Windows settings, the registry, or any service. Use a new demo directory.
"""
import argparse
import json
import os
import tempfile
from pathlib import Path

MARKER = 'ADNC_SETTINGS_DEMO_V1'
DESIRED = {'font_size': 14, 'show_grid': True}
INITIAL = {'font_size': 10, 'show_grid': False, 'other_setting': 'keep'}


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'not a regular demo file: {path}')
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError(f'expected object: {path}')
    return data


def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + '\n'


def write_new(path, data):
    with path.open('x', encoding='utf-8') as f:
        f.write(encode(data))


def atomic_write(path, data):
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.demo-')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(encode(data))
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def compare(current, desired):
    return {k: {'expected': v, 'actual': current.get(k)}
            for k, v in desired.items()
            if k not in current or type(current[k]) is not type(v) or current[k] != v}


def run(mode, root):
    if mode == 'init':
        root.mkdir(parents=True, exist_ok=False)
        write_new(root / 'worksheet.json', {'demo': MARKER, 'desired': DESIRED})
        write_new(root / 'current.json', INITIAL)
        return {'status': 'READY', 'workspace': str(root.resolve())}
    if root.is_symlink():
        raise ValueError('symlink workspace is not supported')
    sheet, target = root / 'worksheet.json', root / 'current.json'
    spec, current = read(sheet), read(target)
    desired = spec.get('desired')
    if (spec.get('demo') != MARKER or not isinstance(desired, dict)
            or set(desired) != set(DESIRED)
            or any(type(desired[k]) is not type(DESIRED[k]) for k in DESIRED)
            or not 8 <= desired['font_size'] <= 32):
        raise ValueError('invalid fictional worksheet')
    mismatch = compare(current, desired)
    if mode == 'guide':
        return {'status': 'GUIDE', 'worksheet': str(sheet.resolve()),
                'target': str(target.resolve()), 'desired': desired,
                'next': 'Edit only the two named keys in current.json; then run check.'}
    if mode == 'apply' and mismatch:
        # Preserve actual previous state; never overwrite a backup.
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=root,
                                         prefix='before-', suffix='.json', delete=False) as f:
            f.write(encode(current))
            backup = f.name
        atomic_write(target, {**current, **desired})
        actual = read(target)  # independent read, not the values sent to write
        mismatch = compare(actual, desired)
        preserved = all(k in actual and actual[k] == v for k, v in current.items() if k not in desired)
        return {'status': 'PASS' if not mismatch and preserved else 'FAIL',
                'differences': mismatch, 'unrelated_preserved': preserved, 'backup': backup}
    return {'status': 'PASS' if not mismatch else 'DIFF', 'differences': mismatch,
            'changed': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['init', 'guide', 'check', 'apply'])
    p.add_argument('workspace', type=Path)
    a = p.parse_args()
    try:
        result = run(a.mode, a.workspace)
    except (OSError, ValueError) as exc:
        result = {'status': 'FAIL', 'error': str(exc)}
    print(encode(result), end='')
    return 0 if result['status'] in {'READY', 'GUIDE', 'PASS'} else 1


if __name__ == '__main__':
    raise SystemExit(main())
