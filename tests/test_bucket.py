import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bucket_witness import audit

ROOT = Path(__file__).resolve().parents[1]


class AuditTests(unittest.TestCase):
    def check_witnesses(self, data, result):
        for name in ("min", "max"):
            runs = result[f"{name}_witness"]
            self.assertTrue(all(n > 0 for _, n in runs))
            self.assertEqual(sum(v * n for v, n in runs), data["sum"])
            self.assertEqual(sum(n for v, n in runs if v <= data["threshold"]),
                             result[f"count_{name}"])
            self.assertEqual(sum(n for _, n in runs), result["samples"])
            for lo, hi, count in data["buckets"]:
                self.assertEqual(sum(n for v, n in runs if lo <= v <= hi), count)

    def test_exhaustive(self):
        cases = 0
        for (lo1, hi1), (lo2, hi2) in itertools.combinations(
                itertools.combinations_with_replacement(range(6), 2), 2):
            if hi1 >= lo2:
                continue
            for m, n in itertools.product(range(3), repeat=2):
                buckets = [[lo1, hi1, m], [lo2, hi2, n]]
                samples = tuple(itertools.product(*([range(lo1, hi1 + 1)] * m
                                                    + [range(lo2, hi2 + 1)] * n)))
                for threshold in range(7):
                    by_sum = {}
                    for sample in samples:
                        by_sum.setdefault(sum(sample), []).append(sum(v <= threshold for v in sample))
                    for total, counts in by_sum.items():
                        data = {"buckets": buckets, "sum": total, "threshold": threshold}
                        result = audit(data)
                        self.assertEqual((result["count_min"], result["count_max"]),
                                         (min(counts), max(counts)), data)
                        self.check_witnesses(data, result)
                        cases += 1
        self.assertGreater(cases, 10000)

    def test_demo(self):
        data = json.loads((ROOT / "examples/latency.json").read_text())
        result = audit(data)
        self.assertEqual([result["count_min"], result["count_max"]], [0, 2])
        self.check_witnesses(data, result)

    def test_boundary_and_gap(self):
        for t in (1, 2, 3):
            data = {"buckets": [[0, 1, 1], [4, 7, 2]], "sum": 11, "threshold": t}
            result = audit(data)
            self.assertEqual([result["count_min"], result["count_max"]], [1, 1])
            self.check_witnesses(data, result)

    def test_huge_population_no_expansion(self):
        n = 10**20
        d = {"buckets": [[0, 10, n]], "sum": 10 * n - 7, "threshold": 9}
        r = audit(d)
        self.assertEqual((r["count_min"], r["count_max"]), (1, 7))
        self.check_witnesses(d, r)

    def test_bad_inputs(self):
        for buckets, total, t in (([[0, 2, 1]], 3, 1), ([[0, 1, 1], [1, 2, 1]], 2, 0),
                                  ([[0, 2, True]], 0, 0), ([], 0, 0), ([[0, 0, 0]], 0, 0.0)):
            with self.subTest(buckets=buckets, total=total, t=t):
                with self.assertRaises(ValueError):
                    audit({"buckets": buckets, "sum": total, "threshold": t})

    def test_cli(self):
        p = subprocess.run([sys.executable, "-B", str(ROOT / "bucket_witness.py"),
                            str(ROOT / "examples/latency.json")], capture_output=True, check=True)
        self.assertEqual(json.loads(p.stdout)["count_max"], 2)
        bad = subprocess.run([sys.executable, "-B", str(ROOT / "bucket_witness.py"),
                              str(ROOT / "examples/nonexistent.json")], capture_output=True)
        self.assertEqual(bad.returncode, 2)
        self.assertFalse(bad.stdout)

    def test_cli_rejects_duplicate_json_keys(self):
        # Conflicting sums used to silently select the last value. Reject
        # duplicate members even when identical, regardless of field order.
        documents = [
            '{"buckets":[[0,10,4]],"sum":0,"sum":26,"threshold":5}',
            '{"buckets":[[0,10,4]],"sum":26,"threshold":5,"sum":0}',
            '{"buckets":[[0,10,4]],"sum":26,"threshold":5,"threshold":5}',
            '{"buckets":[[0,10,4]],"buckets":[[0,10,4]],"sum":26,"threshold":5}',
        ]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.json"
            for document in documents:
                with self.subTest(document=document):
                    source.write_text(document, encoding="utf-8")
                    completed = subprocess.run(
                        [sys.executable, "-B", str(ROOT / "bucket_witness.py"), str(source)],
                        capture_output=True)
                    self.assertEqual(completed.returncode, 2)
                    self.assertFalse(completed.stdout)
                    self.assertIn(b"duplicate JSON object key", completed.stderr)
