"""Check the paired-failure analysis and its six published review rows offline."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from audit_twostage_hosts import audit, paired_failure_rows, table_cells


class TwostagePairedFailuresTests(unittest.TestCase):
    def test_equal_failure_counts_can_disagree_on_request_ids(self):
        failures = {1: {'period': {2, 3}, 'author_serialized_abi16': {3, 5}}}
        rows, identical, matching = paired_failure_rows('fixture', failures, 6)
        self.assertEqual(rows, [['fixture', '1', '3', '2', '5', '3', '4 / 6']])
        self.assertEqual((identical, matching), (0, 4))

    def test_pair_by_repeat_even_if_pooled_failure_sets_agree(self):
        failures = {
            2: {'period': set(), 'author_serialized_abi16': {2}},
            1: {'period': {2}, 'author_serialized_abi16': set()},
            3: {'period': set(), 'author_serialized_abi16': set()},
        }
        rows, identical, matching = paired_failure_rows('fixture', failures, 3)
        self.assertEqual(rows, [
            ['fixture', '1', '—', '2', '—', '2', '2 / 3'],
            ['fixture', '2', '—', '—', '2', '2', '2 / 3'],
            ['fixture', '3', '—', '—', '—', '3', '3 / 3'],
        ])
        self.assertEqual((identical, matching), (1, 7))

    def test_six_review_rows_match_the_archived_logs(self):
        with redirect_stdout(io.StringIO()):
            expected = audit()
        review = ROOT / 'docs/reviews/1240000576-twostage-paired-failures-20261208.md'
        lines = [table_cells(line) for line in review.read_text(encoding='utf-8').splitlines()]
        header = ['Batch', 'Repeat', 'Both failed', 'PERIOD only', 'Serialized only',
                  'Neither failed', 'Same outcome / requests']
        self.assertEqual(lines.count(header), 1, 'Expected one paired-outcomes table')
        start = lines.index(header) + 2  # Skip the header and its Markdown separator.
        actual = []
        for row in lines[start:]:
            if not row:
                break
            actual.append(row)
        self.assertEqual(len(expected), 6)
        self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
