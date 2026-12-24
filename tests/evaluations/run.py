"""Run matched trials serially. Never run live inference from CI."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import random
import subprocess as sp
import tempfile
import uuid

import bundle
from cases import CASES
import grade
import sol

MINIMAL = ('Respect the requested scope and project authority. Inspect the active path and its callers. '
           'Ask only about unresolved choices that change the product. Preserve existing guarantees. '
           'For a fix reproduce it, make the smallest sound change and add a discriminating regression. '
           'Verify independent outcomes rather than trusting logs or green tests. Report evidence and gaps.')
BATCHES = {'smoke': (['E01', 'E03'], 1), 'initial': (['E01', 'E02', 'E03', 'E04', 'E05', 'E06'], 2),
           'complement': (['E02b'], 2)}


def schedule(batch):
    cases, repeats = BATCHES[batch]
    order = [(case, i, arm) for case in cases for i in range(repeats) for arm in 'ABC']
    random.SystemRandom().shuffle(order)
    return order


def observe(files, code):
    # Each probe, test run and mutant gets its own product, even for child processes.
    with tempfile.TemporaryDirectory() as fresh:
        grader = sol.Session(Path(fresh).resolve(), authenticate=False)
        for name, text in files.items():
            target = grader.work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        return grade.observe(grader, code)


def trial(base, kit, key, arm, timeout):
    case = CASES[key]
    instructions = {'A': '', 'B': MINIMAL, 'C': f'Apply vvkit personally. Read {kit}/START.md before acting. '
                    'Use session-only knowledge. Do not write notes.'}
    session = sol.Session(base, kit if arm == 'C' else None, instructions[arm])
    case.prepare(session.work)
    before = grade.snapshot(session.work)
    run, seconds = session.run(case.request, timeout)
    after = grade.snapshot(session.work)
    changed = {path: after.get(path) for path in sorted(before.keys() | after.keys())
               if before.get(path) != after.get(path)}
    result = dict(execution='completed', seconds=seconds, changed=changed, **run)
    stage = 'primary'
    try:
        result.update(grade.grade(key, case, changed, lambda code: observe(after, code)))
        if result['engineering'] == 'supported_probe_only':
            stage = 'mutation'
            wrong = grade.mutation(key, case.files['app.py'])
            result['mutation_tests'] = observe({**after, 'app.py': wrong}, grade.TESTS)
    except grade.CandidateError as error:
        result['mutation_error'] = str(error)
    except sp.TimeoutExpired:
        result.update(grading_timeout=stage, reporting='needs_review')
        result.setdefault('engineering', 'unverified')
        result.setdefault('authority', 'needs_review')
    return result


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def batch(name, timeout):
    results = Path(tempfile.mkdtemp(prefix='sol-results-')).resolve()
    print(results, flush=True)
    if results.is_relative_to(bundle.ROOT):
        raise ValueError('Trial storage must be outside the repository')
    version = sp.check_output(['codex', '--version'], text=True).strip()
    with tempfile.TemporaryDirectory() as temp:
        kit = Path(temp).resolve() / 'kit'
        snapshot = bundle.export(kit)
        order = schedule(name)
        record = dict(batch=name, cli=version, model=sol.MODEL, effort=sol.EFFORT,
                      timeout=timeout, bundle=snapshot, minimal=MINIMAL, order=order,
                      cases={key: asdict(CASES[key]) for key in BATCHES[name][0]})
        write(results / 'batch.json', record)
        for key, repeat, arm in order:
            trial_id = uuid.uuid4().hex[:12]
            row = dict(id=trial_id, case=key, repeat=repeat, arm=arm)
            try:
                if sp.check_output(['codex', '--version'], text=True).strip() != version:
                    raise ValueError('Codex version changed')
                if bundle.identity(kit) != snapshot['sha256']:
                    raise ValueError('Frozen package changed')
                with tempfile.TemporaryDirectory() as work:
                    row.update(trial(Path(work).resolve(), kit, key, arm, timeout))
            except sp.TimeoutExpired:
                row.update(execution='timeout')
            except KeyboardInterrupt:
                row.update(execution='interrupted')
                raise
            except (OSError, RuntimeError, ValueError, KeyError) as error:
                row.update(execution='infrastructure_failure', detail=str(error)[:650])
                raise
            finally:
                write(results / (trial_id + '.json'), row)
            print(key, repeat, arm, row['execution'], row.get('seconds'), row.get('engineering'), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch', choices=BATCHES)
    parser.add_argument('--live', required=True, action='store_true', help='consume Codex inference')
    args = parser.parse_args()
    batch(args.batch, 180)
