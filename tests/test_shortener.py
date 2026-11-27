import unittest
from src.hash_table import HashTable
from src.shortener import Shortener


class ShortenerContract:
    table_type = HashTable

    def test_reuse_and_expand(self):
        app = Shortener(self.table_type, capacity=2)
        urls = ["https://example.org/" + str(i) for i in range(65)]
        codes = [app.shorten(url) for url in urls]
        self.assertEqual(codes[0], "1")
        self.assertEqual(codes[61], "10")
        for url, code in zip(urls, codes):
            self.assertEqual(app.shorten(url), code)
            self.assertEqual(app.expand(code), url)
        self.assertIsNone(app.expand("never-issued"))

    def test_validation_and_id_consumption(self):
        app = Shortener(self.table_type)
        for url in ["", "ftp://x.org", "http://", "https://a.org/ x", " https://a.org", "https://a.org:bad", "https://u@x.org/", "https://a.org/\n"]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                app.shorten(url)
        prefix = "https://a.org/"
        longest = prefix.ljust(2048, "x")
        with self.assertRaises(ValueError):
            app.shorten(longest + "x")
        self.assertEqual(app.shorten(longest), "1")


class ChainShortenerTests(ShortenerContract, unittest.TestCase):
    pass
