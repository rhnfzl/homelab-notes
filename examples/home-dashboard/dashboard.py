from html import escape
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from json import load
from pathlib import Path
from urllib.parse import urlsplit

CONFIG = Path(__file__).with_name("directory.json")
BIND_NAME = "dashboard.example.test"
PORT = 8080
ALLOWED_HOSTS = {"127.0.0.1:13006", f"{BIND_NAME}:{PORT}"}


def read_directory():
    with CONFIG.open(encoding="utf-8") as source:
        entries = load(source)
    for entry in entries:
        link = urlsplit(entry["link"])
        if (
            link.scheme != "https"
            or not (link.hostname or "").endswith(".example.test")
            or link.username is not None
        ):
            raise ValueError("Use an HTTPS example.test subdomain for every card link")
    return entries


def fixture_available():
    connection = HTTPConnection("fixture.example.test", PORT, timeout=1)
    try:
        connection.request("GET", "/")
        reply = connection.getresponse()
        return reply.status == 200 and b"Directory fixture is available." in reply.read(
            1024
        )
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def render_directory(entries):
    statuses = {
        "available": "Available",
        "unavailable": "Unavailable",
        "unchecked": "No check",
    }
    available = fixture_available()
    cards = []
    for entry in entries:
        state = "unchecked"
        if entry["check_fixture"]:
            state = "available" if available else "unavailable"
        cards.append(
            '<li class="card">'
            f'<p class="category">{escape(entry["category"])}</p>'
            f'<a href="{escape(entry["link"])}">{escape(entry["title"])}</a>'
            f'<p class="status" data-status="{state}">{statuses[state]}</p>'
            "</li>"
        )
    return PAGE.replace("{{cards}}", "".join(cards)).encode("utf-8")


PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Example service directory</title>
<style>
  :root { color-scheme: light dark; font-family: system-ui, sans-serif; }
  body { margin: 0; }
  main { margin: 4rem auto; max-width: 56rem; padding: 0 1rem; }
  h1 { margin: 0 0 1.5rem; font-size: clamp(1.75rem, 5vw, 3rem); }
  ul { list-style: none; padding: 0; display: grid; gap: 1rem; }
  @media (min-width: 36rem) { ul { grid-template-columns: 1fr 1fr; } }
  .card { border: 1px solid GrayText; border-radius: .75rem; padding: 1.25rem; }
  .category { margin: 0 0 .5rem; color: GrayText; }
  .card a { font-size: 1.25rem; font-weight: 600; }
  .status { margin: .75rem 0 0; }
  .status[data-status=available] { color: #4e9a67; }
  .status[data-status=unavailable] { color: #d85959; }
</style>
<main>
<h1>Example service directory</h1>
<ul>{{cards}}</ul>
</main>
</html>
"""


class DirectoryHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") not in ALLOWED_HOSTS:
            self.send_error(400, "Unexpected Host")
            return
        if self.path == "/live":
            self.send_response(204)
            self.end_headers()
            return
        if self.path != "/":
            self.send_error(404)
            return

        body = render_directory(self.server.entries)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    directory = read_directory()
    with ThreadingHTTPServer((BIND_NAME, PORT), DirectoryHandler) as server:
        server.entries = directory
        server.serve_forever()
