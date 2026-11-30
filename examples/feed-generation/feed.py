import json
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from xml.etree import ElementTree

FIXTURE = Path(__file__).with_name("notices.json")


@lru_cache(maxsize=1)
def render_feed(payload: bytes) -> bytes:
    rss = ElementTree.Element("rss", version="2.0")
    channel = ElementTree.SubElement(rss, "channel")
    ElementTree.SubElement(channel, "title").text = "Sample lab notices"
    ElementTree.SubElement(channel, "link").text = "https://feed.example.test/"
    ElementTree.SubElement(channel, "description").text = "Updates from a fixture."
    for notice in json.loads(payload)["items"]:
        item = ElementTree.SubElement(channel, "item")
        for field in ("title", "link", "description"):
            ElementTree.SubElement(item, field).text = notice[field]
        ElementTree.SubElement(item, "guid", isPermaLink="false").text = notice["id"]
    return ElementTree.tostring(rss, encoding="utf-8", xml_declaration=True)


class FeedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            self.send_response(204)
            self.end_headers()
            return
        if self.path != "/feed.xml":
            self.send_error(404)
            return

        hits = render_feed.cache_info().hits
        data = render_feed(FIXTURE.read_bytes())
        cached = render_feed.cache_info().hits > hits
        self.send_response(200)
        self.send_header("Content-Type", "application/rss+xml; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Feed-Cache", "hit" if cached else "miss")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    HTTPServer(("", 8080), FeedHandler).serve_forever()
