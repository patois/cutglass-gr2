#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compare or prepare a performance baseline offline; never edit a live session."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def merge(target, patch):
    for key, value in patch.items():
        if isinstance(value, dict):
            previous = target.get(key, {})
            if not isinstance(previous, dict):
                raise ValueError('Malformed settings object: ' + key)
            target[key] = merge(deepcopy(previous), value)
        else:
            target[key] = deepcopy(value)
    return target


def prepare(saved, profile):
    if (not isinstance(saved, dict) or type(saved.get('session_schema')) is not int
            or saved['session_schema'] != 4
            or not isinstance(saved.get('global_settings'), dict)
            or not isinstance(saved.get('decks'), list) or len(saved['decks']) != 2
            or not all(isinstance(d, dict) for d in saved['decks'])):
        raise ValueError('Requires schema 4 preferences; open and save with the current app first')
    result = deepcopy(saved)
    merge(result['global_settings'], profile['global_settings'])
    for deck in result['decks']:
        merge(deck, profile['deck'])
    return result


def differences(before, after, prefix=''):
    changed = []
    for key, value in after.items():
        name = prefix + str(key)
        old = before.get(key)
        if isinstance(value, dict) and isinstance(old, dict):
            changed.extend(differences(old, value, name + '.'))
        elif value != old:
            changed.append(name)
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Offline schema 4 geometry.json')
    parser.add_argument('--output', type=Path, help='New candidate file; existing files are refused')
    args = parser.parse_args()
    profile = json.loads((ROOT / 'profiles/starting-point.json').read_text())
    saved = json.loads(args.input.read_text())
    candidate = prepare(saved, profile)
    changes = differences(saved['global_settings'], candidate['global_settings'], 'global.')
    for index in range(2):
        changes.extend(differences(saved['decks'][index], candidate['decks'][index], f'deck{index+1}.'))
    print(json.dumps(dict(profile=profile['name'], acceptance=profile['acceptance'], changed_fields=changes), indent=2))
    if args.output:
        if args.output.resolve() == args.input.resolve():
            raise ValueError('Input preferences must remain untouched')
        # Exclusive creation also rejects symlinks and accidental repeated writes.
        with args.output.open('x') as out:
            out.write(json.dumps(candidate, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
