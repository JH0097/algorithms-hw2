import io
from types import SimpleNamespace
import unittest
from urllib.parse import urlencode
from src.hash_table import HashTable
from src.server import Handler
from src.shortener import Shortener


class MemorySocket:
    def __init__(self, request):
        self.input = io.BytesIO(request)
        self.output = bytearray()

    def makefile(self, *args):
        return self.input

    def sendall(self, data):
        self.output.extend(data)


class QuietHandler(Handler):
    def log_message(self, *args):
        pass


class HttpContract:
    table_type = HashTable

    def setUp(self):
        self.server = SimpleNamespace(app=Shortener(self.table_type))

    def request(self, method, path, url=None):
        body = urlencode([("url", url)]).encode() if url is not None else b""
        req = f"{method} {path} HTTP/1.0\r\nContent-Length: {len(body)}\r\n\r\n"
        sock = MemorySocket(req.encode() + body)
        QuietHandler(sock, ("127.0.0.1", 10000), self.server)
        return sock.output.decode()

    def test_form_and_redirect(self):
        self.assertIn('action="/shorten"', self.request("GET", "/"))
        url = "https://example.org/a?x=2&y=3#page"
        self.assertIn('href="/1"', self.request("POST", "/shorten", url))
        response = self.request("GET", "/1")
        self.assertIn("302 Found", response)
        self.assertIn("Location: " + url + "\r\n", response)
        table = self.request("GET", "/table")
        self.assertIn("호너 해시 계산", table)
        self.assertIn("x=2&amp;y=3", table)

    def test_unencodable_host_rejected_before_issuing_code(self):
        url = "https://" + "a" * 64 + ".org/x"
        self.assertIn("400", self.request("POST", "/shorten", url).splitlines()[0])
        self.assertIn('href="/1"', self.request("POST", "/shorten", "https://example.org"))

    def test_international_redirect(self):
        self.request("POST", "/shorten", "https://예시.kr/한글")
        self.assertIn("Location: https://xn--vv4b11d.kr/%ED%95%9C%EA%B8%80", self.request("GET", "/1"))

    def test_http_errors(self):
        self.assertIn("404", self.request("GET", "/unknown").splitlines()[0])
        self.assertIn("400", self.request("POST", "/shorten", "ftp://x.org").splitlines()[0])


class ChainHttpTests(HttpContract, unittest.TestCase):
    pass
