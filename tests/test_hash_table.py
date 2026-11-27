import unittest
from src.hash_table import HashTable, horner


class TableContract:
    table_type = HashTable

    def test_collision_and_update(self):
        table = self.table_type(5, max_load=None)
        for key in ["c", "h"]:
            self.assertEqual(horner(key, 5), 4)
            table.put(key, key.upper())
        self.assertEqual(table.get("c"), "C")
        table.put("h", "new")
        self.assertEqual(table.get("h"), "new")
        self.assertEqual(len(table), 2)
        self.assertEqual(table.load_factor, 0.4)
        self.assertIn("c", table)
        self.assertNotIn("m", table)
        self.assertIsNone(table.get("m"))

    def test_resize_preserves_values(self):
        table = self.table_type(2)
        for i in range(75):
            table.put(str(i), str(i + 1))
        self.assertGreater(table.capacity, 2)
        for i in range(75):
            self.assertEqual(table.get(str(i)), str(i + 1))


class ChainTests(TableContract, unittest.TestCase):
    def test_exact_cost(self):
        table = HashTable(5, max_load=None)
        self.assertEqual(table.find("c"), (None, 0))
        table.put("c", "1")
        table.put("h", "2")
        self.assertEqual(table.find("h"), ("2", 1))
        self.assertEqual(table.find("c"), ("1", 2))
        self.assertEqual(table.find("m"), (None, 2))
