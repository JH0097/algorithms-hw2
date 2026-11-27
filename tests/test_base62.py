import unittest
from src.base62 import encode, decode


class Base62Tests(unittest.TestCase):
    def test_alphabet_boundaries(self):
        for n, code in [(0,"0"), (9,"9"), (10,"a"), (35,"z"), (36,"A"), (61,"Z"), (62,"10")]:
            with self.subTest(n=n):
                self.assertEqual(encode(n), code)
                self.assertEqual(decode(code), n)

    def test_large_round_trip(self):
        self.assertEqual(decode(encode(2**100)), 2**100)

    def test_invalid_values(self):
        for function, arg in [(encode,-1), (decode,""), (decode,"a!")]:
            with self.assertRaises(ValueError):
                function(arg)
