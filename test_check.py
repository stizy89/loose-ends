from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from check import audit, links


class AuditTests(unittest.TestCase):
    def test_sample(self):
        self.assertEqual(audit(Path("sample")), Path("report.txt").read_text().splitlines())

    def test_empty_and_duplicates(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(audit(root), ["0 notes / 0 findings"])
            for folder in ("a", "b"):
                (root / folder).mkdir()
                (root / folder / "Log.md").touch()
            (root / "Map.md").write_text("[[Log]] [[b/Log.md#Day|see]]")
            report = audit(root)
            self.assertIn("ambiguous  Map.md:1:1  a/Log.md, b/Log.md", report)
            self.assertNotIn("orphan     b/Log.md:1:1", report)

    def test_fences(self):
        self.assertEqual(list(links("~~~~\n[[X]]\n~~~\n[[Y]]\n~~~~\n[[#here]]")), [])
