"""Run regression checks from source without creating a receipt in the project."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("q28", ROOT / "verify.py")
lab = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lab)


class QueueLab(unittest.TestCase):
    def test_tie_at_28(self):
        self.assertEqual(lab.calculate(3, 20, 1, True), [3, 63, []])
        self.assertEqual(lab.calculate(3, 20, 1, False), [2, 53, [3]])

    def test_no_collision_at_19(self):
        for order in (True, False):
            self.assertEqual(lab.calculate(3, 19, 1, order), [3, 60, []])

    def test_equal_metrics_different_frames(self):
        self.assertEqual(lab.calculate(22, 11, 1, True), [21, 44, [13]])
        self.assertEqual(lab.calculate(22, 11, 1, False), [21, 44, [12]])
        self.assertEqual(lab.calculate(24, 12, 3, True), [23, 69, [20]])
        self.assertEqual(lab.calculate(24, 12, 3, False), [23, 69, [19]])

    def test_grid_labels_conservation_and_order(self):
        payload, categories = lab.evidence()
        self.assertEqual(payload["format"], "Q28.1")
        self.assertEqual(payload["engine"], "finish-py")
        rows = payload["rows"]
        self.assertEqual(len(rows), 200)
        self.assertEqual(len({tuple(r[:3]) for r in rows}), len(rows))
        self.assertEqual(categories, [100, 20, 78, 2])
        for n, duration, slots, *pair in rows:
            for done, p95, missing in (pair[:3], pair[3:]):
                self.assertEqual(n, done + len(missing))
                self.assertEqual(sorted(set(missing)), missing)
                self.assertTrue(all(1 < i <= n for i in missing))
                self.assertTrue(23 + duration <= p95 <= 23 + duration * (slots + 1))

    def test_receipt_is_stable_and_never_replaces_an_existing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / "verify.py"
            shutil.copyfile(ROOT / "verify.py", exe)
            files = [exe.with_name("Q28-python-%02d.json" % n) for n in (1, 2, 3)]
            files[0].write_bytes(b"reserved")
            for _ in range(2):
                subprocess.run([sys.executable, "-I", "-B", str(exe)],
                               cwd=folder, capture_output=True, check=True)
            self.assertEqual(files[0].read_bytes(), b"reserved")
            self.assertEqual(files[1].read_bytes(), files[2].read_bytes())
            self.assertEqual(json.loads(files[2].read_bytes()), lab.evidence()[0])
            self.assertLessEqual(files[2].stat().st_size, 65536)


if __name__ == "__main__":
    unittest.main(verbosity=2)
