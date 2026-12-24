"""Summarize matched private results or emit a configuration-blind review packet."""
import argparse
import json
from pathlib import Path


def load(directory):
    batch = json.loads((directory / 'batch.json').read_text())
    rows = {}
    for path in directory.glob('????????????.json'):
        row = json.loads(path.read_text())
        key = (row['case'], row['repeat'], row['arm'])
        if key in rows or list(key) not in batch['order']:
            raise ValueError(f'Unexpected trial {path.name}')
        row['spec'] = batch.get('cases', {}).get(row['case'])
        rows[key] = row
    return [rows.get(tuple(k), dict(zip(['case', 'repeat', 'arm'], k), execution='missing'))
            for k in sorted(batch['order'])]


def blind(rows):
    for r in sorted(rows, key=lambda x: x.get('id', '')):
        if r['execution'] == 'completed':
            case = r['spec']
            if not case:
                raise ValueError('Missing frozen review criteria')
            yield dict(request=case['request'], rubric=case['rubric'], project=case['files'], rule=case['rule'],
                       **{k: r[k] for k in ('id', 'answer', 'changed', 'observed', 'tests', 'mutation_tests', 'error', 'mutation_error', 'grading_timeout') if k in r})


def summary(rows):
    print('case rep arm execution grading_timeout engineering seconds input cached output changed commands')
    for r in rows:
        u = r.get('usage', {})
        print(r['case'], r['repeat'], r['arm'], r['execution'], r.get('grading_timeout', '-'), r.get('engineering', '-'),
              r.get('seconds', '-'), *(u.get(k, '-') for k in ['input_tokens', 'cached_input_tokens', 'output_tokens']),
              len(r.get('changed', {})), len(r.get('commands', [])))
    print('Completed:', sum(r['execution'] == 'completed' for r in rows), '/', len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--blind', action='store_true')
    args = parser.parse_args()
    results = load(args.directory)
    if args.blind:
        print(json.dumps(list(blind(results)), indent=2))
    else:
        summary(results)
