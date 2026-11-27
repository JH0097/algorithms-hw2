import unittest
from types import SimpleNamespace
from src.hash_table import HashTable, horner
from src.probing_table import ProbingTable
from src.shortener import Shortener
from tests.test_server import HttpContract


class SampleDemo(unittest.TestCase):
    request = HttpContract.request

    def test_both_views_with_sample_urls(self):
        chain = Shortener(HashTable, 8)
        probe = Shortener(ProbingTable, 8)
        self.server = SimpleNamespace(app=chain, chain=chain, probe=probe)
        first, second = "https://yonsei.ac.kr", "https://google.com"
        self.assertEqual([horner(x, 8) for x in (first, second)], [3, 3])
        for prefix in ["/chain", "/linear"]:
            self.assertIn(f'action="{prefix}/shorten"', self.request("GET", prefix + "/"))
            for i, url in enumerate((first, second), 1):
                self.assertIn(f'href="{prefix}/{i}"', self.request("POST", prefix + "/shorten", url))
                self.assertIn("Location: "+url+"\r\n", self.request("GET", f"{prefix}/{i}"))
        chain_view = self.request("GET", "/chain/table")
        probe_view = self.request("GET", "/linear/table")
        self.assertIn("3번 칸 · 체인 길이 2", chain_view)
        self.assertIn("방문 칸 3 → 4", probe_view)
        self.assertEqual(list(probe.by_url.path(second)), [3, 4])
