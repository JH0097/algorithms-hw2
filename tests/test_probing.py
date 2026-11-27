import unittest
from src.probing_table import ProbingTable
from tests.test_hash_table import TableContract
from tests.test_shortener import ShortenerContract
from tests.test_server import HttpContract


class ProbeTests(TableContract, unittest.TestCase):
    table_type = ProbingTable

    def test_wrap_and_exact_cost(self):
        table = ProbingTable(5, max_load=None)
        self.assertEqual(table.find("h"), (None, 1))
        table.put("c", "1")
        table.put("h", "2")
        self.assertEqual(list(table.path("h")), [4, 0])
        self.assertEqual(table.find("h"), ("2", 2))
        self.assertEqual(table.find("m"), (None, 3))

    def test_full_table(self):
        table = ProbingTable(2, max_load=None)
        table.put("a", "1")
        table.put("c", "2")
        self.assertEqual(table.find("e"), (None, 2))
        with self.assertRaises(OverflowError):
            table.put("e", "3")
        table.put("a", "new")
        self.assertEqual(len(table), 2)
        self.assertEqual(table.get("a"), "new")


class ProbeShortenerTests(ShortenerContract, unittest.TestCase):
    table_type = ProbingTable


class ProbeHttpTests(HttpContract, unittest.TestCase):
    table_type = ProbingTable

    def test_visible_path(self):
        for suffix in ["a", "q"]:
            self.request("POST", "/shorten", "https://example.org/" + suffix)
        page = self.request("GET", "/table")
        self.assertIn("선형 탐지", page)
        self.assertRegex(page, r"방문 칸 [0-9]+ → [0-9]+")
