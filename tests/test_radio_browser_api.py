import io
import json
import unittest
from unittest.mock import patch
from urllib.error import URLError
from urllib.parse import parse_qs, urlparse

import gi

gi.require_version("Gtk", "3.0")

from board_handler import FeedBoard


STATION = {
    "stationuuid": "4e6d6891-14d0-41bd-b445-385644329840",
    "name": "Café 音楽",
    "url": "https://example.test/stream",
    "url_resolved": "https://example.test/resolved",
    "tags": "jazz,ambient",
    "country": None,
    "language": "日本語",
    "bitrate": 128,
    "codec": "MP3",
    "favicon": None,
}


def response(data):
    return io.BytesIO(json.dumps(data, ensure_ascii=False).encode("utf-8"))


class RadioBrowserAPITest(unittest.TestCase):
    def test_popular_stations_are_bounded_and_mapped(self):
        def open_url(request, timeout):
            url = request.full_url
            if url.endswith("/json/servers"):
                return response([{"name": "first.api.radio-browser.info"}])
            parsed = urlparse(url)
            self.assertEqual(parsed.path, "/json/stations/topclick/500")
            self.assertGreater(timeout, 0)
            return response([STATION])

        with patch("urllib.request.urlopen", side_effect=open_url):
            feed = FeedBoard("/unused", lambda *args: None)
            station = feed.entries()[0]
        self.assertEqual(station.server_name, "Café 音楽")
        self.assertEqual(station.id, STATION["stationuuid"])
        self.assertEqual(station.country, "")
        self.assertEqual(station.language, "日本語")
        self.assertEqual(station.bitrate, "128")
        self.assertEqual(station.listen_url, "https://example.test/resolved")

    def test_refresh_reloads_popular_stations_from_api(self):
        feed = FeedBoard("/unused", lambda *args: None)
        feed.loaded = True
        feed.handler.entries = ["old"]
        feed.api.get = lambda path: [STATION]
        self.assertTrue(feed.download())
        self.assertEqual(feed.entries()[0].server_name, "Café 音楽")

    def test_search_queries_api_with_name_and_limit(self):
        def open_url(request, timeout):
            url = request.full_url
            if url.endswith("/json/servers"):
                return response([{"name": "first.api.radio-browser.info"}])
            parsed = urlparse(url)
            self.assertEqual(parsed.path, "/json/stations/search")
            self.assertEqual(parse_qs(parsed.query)["name"], ["jazz & café"])
            self.assertEqual(parse_qs(parsed.query)["limit"], ["500"])
            return response([STATION])

        with patch("urllib.request.urlopen", side_effect=open_url):
            result = FeedBoard("/unused", lambda *args: None).search("jazz & café")
        self.assertEqual(result[0].server_name, "Café 音楽")

    def test_failed_server_is_retried_on_another_server(self):
        from radio_browser_api import RadioBrowserAPI

        def open_url(request, timeout):
            url = request.full_url
            if url.endswith("/json/servers"):
                return response([{"name": "first.api.radio-browser.info"}, {"name": "second.api.radio-browser.info"}])
            if "first.api" in url:
                raise URLError("offline")
            return response([STATION])

        with patch("urllib.request.urlopen", side_effect=open_url), patch("random.shuffle"):
            result = RadioBrowserAPI().get("/json/stations/topclick/500")
        self.assertEqual(result[0]["stationuuid"], STATION["stationuuid"])

    def test_all_servers_failing_raises_an_error(self):
        from radio_browser_api import RadioBrowserAPI, RadioBrowserError

        def open_url(request, timeout):
            if request.full_url.endswith("/json/servers"):
                return response([{"name": "first.api.radio-browser.info"}])
            raise URLError("offline")

        with patch("urllib.request.urlopen", side_effect=open_url):
            with self.assertRaises(RadioBrowserError):
                RadioBrowserAPI().get("/json/stations/topclick/500")
