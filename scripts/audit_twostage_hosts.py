"""Compare the two archived November 30 twostage cohorts, offline."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from audit_1240001156_acceptance_metrics import (
    ANSI, ERROR_LINE, TEST_LINE, formatted, parse_comparison_log, require,
    sha256, stats, table_cells,
)


DAY = Path(__file__).resolve().parents[1] / 'results' / '2026-11-30'
BATCHES = ('acceptance-46355299466-attempt1', 'fixed-vm-46416490256-attempt1')
METHODS = ('period', 'author_serialized_abi16')
METRICS = ('first_error', 'schedules', 'buggy_schedules', 'elapsed_seconds')


def requests_and_failures(path):
    """Read request payloads and one-based failing ordinals from a checked log."""
    sequence, failed = [], []
    for line in ANSI.sub('', path.read_text(encoding='utf-8')).splitlines():
        test = TEST_LINE.match(line)
        if test:
            sequence.append(json.loads(test.group(2)))
        elif ERROR_LINE.match(line):
            failed.append(len(sequence))
    return sequence, failed


def paired_failure_rows(label, failures_by_repeat, request_count):
    """Compare matching request ordinals within each repeat of one batch."""
    rows = []
    identical_pairs = matching_outcomes = 0
    for repeat, failures in sorted(failures_by_repeat.items()):
        period = failures['period']
        serialized = failures['author_serialized_abi16']
        both = period & serialized
        period_only = period - serialized
        serialized_only = serialized - period
        neither = request_count - len(period | serialized)
        same = len(both) + neither
        identical_pairs += period == serialized
        matching_outcomes += same
        index_cells = [', '.join(map(str, sorted(indices))) or '—'
                       for indices in (both, period_only, serialized_only)]
        rows.append([label, str(repeat), *index_cells, str(neither), f'{same} / {request_count}'])
    return rows, identical_pairs, matching_outcomes


def audit(day=DAY):
    reference = None
    report_rows = []
    for batch, label in zip(BATCHES, ('Fresh host', 'Fixed VM')):
        case = day / batch / 'twostage'
        manifest = json.loads((case / 'manifest.json').read_text(encoding='utf-8'))
        hashes = {entry['path']: entry['sha256'] for entry in manifest['files']}
        records_path = case / 'records.json'
        require(sha256(records_path) == hashes['records.json'], f'{batch}: records.json hash mismatch')
        records = [r for r in json.loads(records_path.read_text(encoding='utf-8'))
                   if r['phase'] == 'comparison']
        by_name = {r['log']: r for r in records}
        expected = {f'{method}_r{repeat:02d}.txt' for method in METHODS for repeat in range(1, 4)}
        require(len(records) == len(expected) and by_name.keys() == expected,
                f'{batch}: expected exactly the six twostage comparison logs')
        summary = day / 'summaries' / batch / 'SUMMARY.md'
        rows = [table_cells(line) for line in summary.read_text(encoding='utf-8').splitlines()]
        print(batch)
        failures_by_repeat = {repeat: {} for repeat in range(1, 4)}
        for method in METHODS:
            trials = []
            for repeat in range(1, 4):
                name = f'{method}_r{repeat:02d}.txt'
                path, record = case / name, by_name[name]
                require((record['case'], record['method'], record['repeat']) == ('twostage', method, repeat)
                        and record['log_sha256'] == hashes[name] and record['complete_markers'] is True,
                        f'{batch}/{name}: case metadata or manifest mismatch')
                trial = parse_comparison_log(path, record)
                trials.append(trial)
                sequence, failed = requests_and_failures(path)
                if reference is None:
                    reference = sequence
                require(sequence == reference, f'{batch}/{name}: ordered request payloads differ')
                require((len(sequence), len(failed), failed[0] if failed else None) ==
                        (trial['schedules'], trial['buggy_schedules'], trial['first_error']),
                        f'{batch}/{name}: request or failure ordinals disagree with the recount')
                failures_by_repeat[repeat][method] = set(failed)
                print(f"  {name}: requests={len(sequence)}, failed={failed}, "
                      f"runner={trial['elapsed_seconds']:.6f}s, complete")
            cells = [formatted(stats(t[key] for t in trials if t[key] is not None)) for key in METRICS]
            matches = [row for row in rows if row[:2] == ['twostage', method]]
            require(matches == [['twostage', method, '3 / 3', *cells]],
                    f'{batch}/{method}: expected one matching SUMMARY.md row with {cells}')
            for key, value in zip(METRICS, cells):
                print(f"    {key}: {value.replace('±', '+/-')}")

        paired, identical, matching = paired_failure_rows(label, failures_by_repeat, len(reference))
        report_rows.extend(paired)
        print('  Batch | Repeat | Both failed | PERIOD only | Serialized only | Neither failed | Same / requests')
        for row in paired:
            print('  ' + ' | '.join(row).replace('—', '-'))
        print(f'  {label}: identical failure sets {identical}/{len(paired)} pairs; '
              f'matching request outcomes {matching}/{len(paired) * len(reference)}')

    unique = len({json.dumps(request, separators=(',', ':')) for request in reference})
    require(len(reference) == unique == 33, 'Expected 33 distinct requests per invocation')
    periods = Counter(map(len, reference))
    require(periods == {2: 2, 3: 7, 4: 24}, f'Unexpected requests per period count: {periods}')
    print('Requests by period count: ' + ', '.join(f'p={p}: {periods[p]}' for p in sorted(periods)))
    digest = hashlib.sha256(json.dumps(reference, separators=(',', ':')).encode('ascii')).hexdigest()
    print(f'PASS: 12 complete comparisons, {unique} distinct requests in identical order, '
          f'16 mean/sample-SD cells match. Ordered JSON SHA-256: {digest}')
    return report_rows


if __name__ == '__main__':
    try:
        audit()
    except (KeyError, OSError, ValueError) as error:
        sys.exit(f'FAIL: {error}')
