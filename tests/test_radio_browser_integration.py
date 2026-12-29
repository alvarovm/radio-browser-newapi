import builtins
import types
import unittest
from unittest.mock import Mock, patch

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("RB", "3.0")
from gi.repository import Gtk

import radio_browser_source as source_module
from radio_browser_source import RadioBrowserSource
from radio_station import RadioStation


class RadioBrowserIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not Gtk.init_check()[0]:
            raise unittest.SkipTest("GTK display is required")

    def test_playback_uses_name_not_uuid_as_entry_title(self):
        station = RadioStation()
        station.id = "4e6d6891-14d0-41bd-b445-385644329840"
        station.server_name = "Café 音楽"
        station.listen_url = "https://example.test/stream"
        station.type = "Board"
        db = Mock()
        db.entry_lookup_by_location.return_value = None
        player = Mock()
        source = types.SimpleNamespace(
            updating=False, plugin=types.SimpleNamespace(download_trys=1),
            cache_dir="/unused", load_from_file=lambda filename: {},
            save_to_file=lambda *args: None, tree_store=Mock(), recently_iter=None,
            notify_status_changed=lambda: None, shell=types.SimpleNamespace(
                props=types.SimpleNamespace(shell_player=player)), db=db,
            entry_type=object(), transmit_station=lambda station: None,
        )
        entry = object()
        rb = types.SimpleNamespace(
            RhythmDBEntry=types.SimpleNamespace(new=lambda *args: entry),
            RhythmDBPropType=types.SimpleNamespace(TITLE="title"),
        )
        with patch.object(source_module, "RB", rb), \
             patch.object(source_module.Gdk, "threads_enter"), \
             patch.object(source_module.Gdk, "threads_leave"), \
             patch.object(source_module.threading, "Thread"), \
             patch.object(builtins, "_", lambda text: text, create=True):
            RadioBrowserSource.play_uri_(source, station)
        db.entry_set.assert_called_once_with(entry, "title", "Café 音楽")
        player.play_entry.assert_called_once_with(entry, source)

    def test_browse_tree_includes_current_api_station(self):
        from board_handler import FeedBoard
        from gi.repository import GdkPixbuf

        station = FeedBoard.station_from_api({
            "stationuuid": "4e6d6891-14d0-41bd-b445-385644329840",
            "name": "Café 音楽", "url": "https://example.test/stream",
            "tags": "jazz", "country": "France", "bitrate": 128, "codec": "MP3",
        })
        feed = types.SimpleNamespace(name=lambda: "Board", entries=lambda: [station])
        source = types.SimpleNamespace(
            plugin=object(), load_icon_file=lambda *args: None,
            get_station_icon=lambda *args: None, notify_status_changed=lambda: None,
            tree_store=Gtk.TreeStore(str, object),
            icon_view_store=Gtk.ListStore(str, object, GdkPixbuf.Pixbuf), genre_list={},
        )
        with patch.object(source_module.rb, "find_plugin_file", return_value=""), \
             patch.object(source_module.Gdk, "threads_enter"), \
             patch.object(source_module.Gdk, "threads_leave"), \
             patch.object(builtins, "_", lambda text: text, create=True):
            count = RadioBrowserSource.insert_feed(source, feed, None)
        self.assertEqual(count, 1)
        self.assertIn("maximum 500", source.tree_store[source.tree_store.get_iter_first()][0])
        self.assertEqual(source.icon_view_store[0][0], "Café 音楽")

    def test_click_tracking_uses_uuid_and_api_client(self):
        station = RadioStation()
        station.type = "Board"
        station.id = "4e6d6891-14d0-41bd-b445-385644329840"
        api = Mock()
        source = types.SimpleNamespace(feeds=[types.SimpleNamespace(name=lambda: "Board", api=api)])
        RadioBrowserSource.transmit_station(source, station)
        api.get.assert_called_once_with("/json/url/" + station.id, expected_type=dict)

    def test_legacy_numeric_id_does_not_attempt_click_tracking(self):
        station = RadioStation()
        station.type = "Board"
        station.id = "123"
        api = Mock()
        source = types.SimpleNamespace(feeds=[types.SimpleNamespace(name=lambda: "Board", api=api)])
        RadioBrowserSource.transmit_station(source, station)
        api.get.assert_not_called()

    def test_radio_browser_search_results_are_delivered_before_icecast(self):
        board = types.SimpleNamespace(name=lambda: "Board", search=lambda term: ["station"])
        icecast = types.SimpleNamespace(name=lambda: "Icecast", search=lambda term: [])
        source = types.SimpleNamespace(feeds=[icecast, board], receive_search_result=Mock())
        with patch.object(source_module.GLib, "idle_add") as idle_add:
            RadioBrowserSource.doSearchThread(source, "jazz", 1)
        self.assertEqual(idle_add.call_args_list[0].args[2], "Board")
        self.assertEqual(idle_add.call_args_list[0].args[3], ["station"])

    def test_outdated_search_results_do_not_replace_newer_search(self):
        source = types.SimpleNamespace(search_generation=2, result_box=Mock())
        with patch.object(builtins, "_", lambda text: text, create=True):
            RadioBrowserSource.show_search_results(source, 1, {"Board": []}, {})
        source.result_box.set_model.assert_not_called()

    def test_search_failure_is_shown_in_results(self):
        source = types.SimpleNamespace(search_generation=1, result_box=Mock())
        with patch.object(builtins, "_", lambda text: text, create=True):
            RadioBrowserSource.show_search_results(source, 1, {}, {"Board": "offline"})
        model = source.result_box.set_model.call_args.args[0]
        self.assertIn("offline", model[model.get_iter_first()][0])
