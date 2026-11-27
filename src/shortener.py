from urllib.parse import urlsplit
from .base62 import encode
from .hash_table import HashTable


def check_url(url):
    if not isinstance(url, str) or len(url) > 2048 or any(
        c.isspace() or ord(c) < 32 or ord(c) == 127 or c == "\\" for c in url
    ):
        raise ValueError("공백 없이 2,048자 이하의 웹 주소를 입력하세요.")
    try:
        parts = urlsplit(url)
        valid = (parts.scheme in ("http", "https") and parts.hostname
                 and parts.username is None and parts.port != 0)
        if valid:
            parts.hostname.encode("idna")
    except ValueError:
        valid = False
    if not valid:
        raise ValueError("호스트가 있는 http 또는 https 주소를 입력하세요.")


class Shortener:
    def __init__(self, table_type=HashTable, capacity=16):
        self.by_url = table_type(capacity)
        self.by_code = table_type(capacity)

    def shorten(self, url):
        check_url(url)
        code = self.by_url.get(url)
        if code is None:
            code = encode(len(self.by_url) + 1)
            self.by_url.put(url, code)
            self.by_code.put(code, url)
        return code

    def expand(self, code):
        return self.by_code.get(code)
