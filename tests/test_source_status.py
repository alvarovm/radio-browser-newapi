import unittest

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("RB", "3.0")
from gi.repository import Gtk

from radio_browser_source import RadioBrowserSource


class SourceStatusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not Gtk.init_check()[0]:
            raise unittest.SkipTest("GTK display is required")

    def test_status_is_available_before_source_is_selected(self):
        source = RadioBrowserSource()
        self.assertEqual(source.do_get_status(), ("", "", 1))

    def test_status_reports_an_active_update(self):
        source = RadioBrowserSource()
        source.updating = True
        source.load_status = "Loading stations"
        self.assertEqual(source.do_get_status(), ("Loading stations", "", 1))


if __name__ == "__main__":
    unittest.main()
