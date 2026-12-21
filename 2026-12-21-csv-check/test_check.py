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
