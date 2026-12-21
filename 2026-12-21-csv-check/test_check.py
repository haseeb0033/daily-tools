from io import StringIO
from unittest import TestCase
from check import audit


class AuditTests(TestCase):
    def test_csv(self):
        for data, count in [
            ('id,item\n1,"a,b"\n2,"a\nb"', 0),
            ("id,id", 1), ("", 1), ("item", 1),
            ("id,item\n1", 1), ("id\n1\n 1 ", 1),
            ("id,item\n,a", 1)
        ]:
            with self.subTest(data=data):
                self.assertEqual(len(list(audit(StringIO(data), "id"))), count)

    def test_header_whitespace_collision(self):
        self.assertEqual(list(audit(StringIO("id, id\n1,2"))), ["Duplicate column name"])

    def test_cli(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from subprocess import run
        import sys

        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.csv"
            for data, status in [('\ufeffid\n1', 0), ('id\n1\n1', 1), ('id\n"open', 2)]:
                with self.subTest(data=data):
                    path.write_text(data, encoding="utf-8")
                    result = run([sys.executable, str(Path(__file__).with_name("check.py")),
                                  str(path), "--key", "id"], capture_output=True)
                    self.assertEqual(result.returncode, status, result.stderr)
