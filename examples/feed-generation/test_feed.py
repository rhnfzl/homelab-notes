import json
import unittest
from xml.etree import ElementTree

from feed import FIXTURE, render_feed


class FeedTest(unittest.TestCase):
    def test_fixture_rendering_and_cache_replacement(self):
        render_feed.cache_clear()
        payload = FIXTURE.read_bytes()
        baseline = render_feed(payload)
        rss = ElementTree.fromstring(baseline)
        self.assertEqual(rss.get("version"), "2.0")
        self.assertEqual(
            [item.findtext("title") for item in rss.findall("channel/item")],
            ["Test meter reading", "Backup & restore drill"],
        )

        self.assertEqual(render_feed(payload), baseline)
        self.assertEqual(render_feed.cache_info().hits, 1)

        fixture = json.loads(payload)
        fixture["items"][0]["title"] = "Updated sample"
        updated = render_feed(json.dumps(fixture).encode())
        self.assertEqual(
            ElementTree.fromstring(updated).findtext("channel/item/title"),
            "Updated sample",
        )
        self.assertEqual(render_feed.cache_info().currsize, 1)


if __name__ == "__main__":
    unittest.main()
