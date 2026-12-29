"""Small client for the public Radio Browser directory."""

import json
import random
import urllib.parse
import urllib.request

from constants import _Const


class RadioBrowserError(Exception):
    """The directory could not be contacted or returned invalid data."""


class RadioBrowserAPI:
    DISCOVERY_URL = "https://all.api.radio-browser.info/json/servers"
    TIMEOUT = 10

    def __init__(self):
        self.servers = None

    def _read_json(self, url):
        request = urllib.request.Request(url, headers={"User-Agent": _Const().USER_AGENT})
        with urllib.request.urlopen(request, timeout=self.TIMEOUT) as response:
            return json.load(response)

    def _discover(self):
        try:
            entries = self._read_json(self.DISCOVERY_URL)
            if not isinstance(entries, list):
                raise ValueError("server discovery did not return a list")
            servers = []
            for entry in entries:
                name = entry.get("name", "") if isinstance(entry, dict) else ""
                if isinstance(name, str) and name.endswith(".api.radio-browser.info") and all(
                    c.isalnum() or c in ".-" for c in name
                ):
                    servers.append("https://" + name)
            if not servers:
                raise ValueError("no Radio Browser servers discovered")
            random.shuffle(servers)
            self.servers = servers
        except (OSError, ValueError, TypeError) as exc:
            raise RadioBrowserError("Radio Browser server discovery failed: " + str(exc)) from exc

    def get(self, path, params=None, expected_type=list):
        if self.servers is None:
            self._discover()
        query = "?" + urllib.parse.urlencode(params) if params else ""
        errors = []
        for server in self.servers:
            try:
                data = self._read_json(server + path + query)
                if not isinstance(data, expected_type):
                    raise ValueError("API returned an unexpected response")
                return data
            except (OSError, ValueError, TypeError) as exc:
                errors.append(str(exc))
        self.servers = None
        raise RadioBrowserError("Radio Browser request failed: " + "; ".join(errors))
