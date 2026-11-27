import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qsl, quote, urlsplit, urlunsplit

from .hash_table import HashTable
from .probing_table import ProbingTable
from .shortener import Shortener

CSS = """
*{box-sizing:border-box}body{margin:0;background:#f4f6f4;color:#172d2d;font:16px/1.55 system-ui,sans-serif}
main{max-width:850px;margin:auto;padding:32px 20px}nav{display:flex;gap:14px;flex-wrap:wrap;padding-bottom:15px;border-bottom:1px solid #b8cac5}
a{color:#00695e}h1{line-height:1.25;font-size:clamp(26px,5vw,38px);margin:28px 0 16px}label{display:block;font-weight:650}
form,article,.result{background:white;border:1px solid #d2ded9;border-radius:10px;padding:16px;margin:12px 0}
input{margin:8px 0;width:100%;padding:12px;font:inherit;border:1px solid #84988e;border-radius:6px}
button{background:#075d52;color:white;border:0;border-radius:6px;padding:10px 20px;font:inherit;cursor:pointer}
article.empty{padding:6px 16px;color:#526861;background:transparent}details{margin-top:6px}summary{cursor:pointer}
code,li,p{overflow-wrap:anywhere}.entry{padding:8px 0}.path{color:#674624;font-weight:600}ol{font:14px/1.5 monospace}
"""


def page(title, body, prefix=""):
    return (f'<!doctype html><html lang="ko"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{title}</title><style>{CSS}</style><main><nav>'
            f'<a href="{prefix}/">주소 줄이기</a><a href="{prefix}/table">해시 테이블</a>'
            '<a href="/chain/">체이닝 홈</a><a href="/linear/">선형 탐지 홈</a></nav>'
            f'<h1>{title}</h1>{body}</main></html>')


def editor(message="", prefix="", method="개별 체이닝"):
    return page(method + " URL 단축기", message + f'<form method="post" action="{prefix}/shorten">'
                '<label for="url">원래 주소</label><input id="url" name="url" type="url" '
                'maxlength="2048" placeholder="https://example.org/article" required>'
                '<button>줄이기</button></form>', prefix)


def entry_html(key, code, capacity, path="", prefix=""):
    h = 0
    steps = []
    for char in key:
        previous = h
        h = (h * 31 + ord(char)) % capacity
        steps.append(f"<li>{escape(repr(char))}　({previous} × 31 + {ord(char)}) % {capacity} = {h}</li>")
    return (f'<div class="entry"><code>{escape(key)}</code> → <a href="{prefix}/{code}">{prefix}/{code}</a>'
            f'<div class="path">{path}</div><details><summary>호너 해시 계산 · 시작 칸 {h}</summary>'
            f'<ol>{"".join(steps)}</ol></details></div>')


def table_html(table, prefix=""):
    rows = []
    for i in range(table.capacity):
        if isinstance(table, ProbingTable):
            pair = table.slots[i]
            entries = []
            if pair is not None:
                route = " → ".join(str(slot) for slot in table.path(pair[0]))
                entries.append(entry_html(*pair, table.capacity, "방문 칸 " + route, prefix))
            heading = f"{i}번 칸 · 선형 탐지"
            ending = ""
        else:
            entries = [entry_html(n.key, n.value, table.capacity, prefix=prefix) for n in table.bucket(i)]
            heading = f"{i}번 칸 · 체인 길이 {len(entries)}"
            ending = " → NULL"
        if entries:
            rows.append(f"<article><b>{heading}</b>" + " ↓ ".join(entries) + ending + "</article>")
        else:
            rows.append(f'<article class="empty">{i}번 칸 · 비어 있음</article>')
    method = "선형 탐지" if isinstance(table, ProbingTable) else "개별 체이닝"
    return page("해시 테이블", f'<p>{method} · {len(table)}개 주소 / {table.capacity}칸'
                f' · 적재율 {table.load_factor:.3f}</p>' + "".join(rows), prefix)


def redirect_location(url):
    parts = urlsplit(url)
    host = parts.hostname.encode("idna").decode("ascii")
    if ":" in host:
        host = "[" + host + "]"
    if parts.port is not None:
        host += f":{parts.port}"
    return urlunsplit((parts.scheme, host, quote(parts.path, safe="/%:@!$&'()*+,;="),
                       quote(parts.query, safe="/?%:@!$&'()*+,;="),
                       quote(parts.fragment, safe="/?%:@!$&'()*+,;=")))


def method_name(app):
    return "선형 탐지" if isinstance(app.by_url, ProbingTable) else "개별 체이닝"


class Handler(BaseHTTPRequestHandler):
    def send_page(self, status, content):
        data = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def route(self):
        path = urlsplit(self.path).path
        for prefix, name in [("/linear", "probe"), ("/chain", "chain")]:
            if path == prefix or path.startswith(prefix + "/"):
                app = getattr(self.server, name)
                return prefix, path[len(prefix):] or "/", app
        return "", path, self.server.app

    def do_GET(self):
        prefix, path, app = self.route()
        if path == "/":
            self.send_page(200, editor(prefix=prefix, method=method_name(app)))
        elif path == "/table":
            self.send_page(200, table_html(app.by_url, prefix))
        else:
            url = app.expand(path[1:])
            if url is None:
                self.send_page(404, page("코드를 찾을 수 없어요", '<a href="/">처음으로</a>'))
                return
            self.send_response(302)
            self.send_header("Location", redirect_location(url))
            self.end_headers()

    def do_POST(self):
        prefix, path, app = self.route()
        if path != "/shorten":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 25000:
                raise ValueError("입력 크기를 확인하세요.")
            fields = parse_qsl(self.rfile.read(size).decode(), keep_blank_values=True)
            if len(fields) != 1 or fields[0][0] != "url":
                raise ValueError("주소 한 개를 입력하세요.")
            code = app.shorten(fields[0][1])
        except ValueError as err:
            self.send_page(400, editor(f'<p role="alert">{escape(str(err))}</p>', prefix, method_name(app)))
            return
        self.send_page(200, editor(f'<section class="result">짧은 링크　'
                                   f'<a id="short" href="{prefix}/{code}">{prefix}/{code}</a></section>'
                                   '<script>const a=document.getElementById("short");'
                                   'a.textContent=a.href;</script>', prefix, method_name(app)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--table", choices=["chain", "probe"], default="chain")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with HTTPServer(("", args.port), Handler) as server:
        server.chain = Shortener(HashTable, capacity=8)
        server.probe = Shortener(ProbingTable, capacity=8)
        server.app = server.probe if args.table == "probe" else server.chain
        print(f"http://localhost:{args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
