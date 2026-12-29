# Radio Browser API Implementation Plan

> Execute inline with the executing-plans skill and test-driven development.

**Goal:** Restore browsing, name search and playback using the current Radio Browser API.

**Architecture:** Add a small standard-library HTTPS client with documented server discovery and failover. Adapt the existing Board feed to map bounded JSON responses to `RadioStation`, and adapt UI search, status and playback to use the current station UUID and human-readable names. Preserve existing cached user data and the separate Icecast feed.

**Tech stack:** Python 3, urllib, JSON, PyGObject, unittest.

**Spec:** `docs/superpowers/specs/2026-12-28-radio-browser-api-design.md`.

## Global constraints

- Initial list and search are bounded to 500; no full database download or pagination.
- Preserve bookmarks, recently played stations, existing Icecast behavior, and the previous initialization fix.
- Use HTTPS, descriptive user agent, finite request timeouts, server discovery and failover.
- Clearly distinguish a network error from an empty result and local filtering from API search.
- Do not use sudo or overwrite unrelated installed files.

## Review focus

- One API server times out or returns invalid data: try the next discovered server.
- All servers fail: expose an error instead of presenting a successful empty result.
- Unicode and absent optional station fields: preserve text and safely default absent values.
- Existing saved integer IDs and new UUIDs: keep saved stations playable and use names as titles.
- Search result arrives after a newer search: prevent stale results replacing newer results.

### Task 1: API client and Board feed

**Files:** create `radio_browser_api.py`, `tests/test_radio_browser_api.py`; modify `board_handler.py`, `radio_station.py` as needed.

- [ ] Write failing tests for discovery/failover, 500-item popular list, server-side name search, UTF-8 fields, missing optional fields and UUID mapping.
- [ ] Run tests and confirm they fail against the existing code.
- [ ] Implement a discover-and-failover JSON API client and adapt `FeedBoard.entries()` / `FeedBoard.search(term)` to map API records into existing `RadioStation` objects.
- [ ] Run the focused tests and verify they pass.

### Task 2: UI search and playback integration

**Files:** modify `radio_browser_source.py`, `radio_station.ui`; add `tests/test_radio_browser_integration.py`.

- [ ] Write failing tests for station name playback, legacy saved station support, error reporting, bounded-list labels and stale search result handling.
- [ ] Run tests and confirm the intended failures.
- [ ] Integrate feed errors and asynchronous search results into the UI, update labels and current API click statistics, and use station names for titles.
- [ ] Run focused and full unittest discovery and verify results.

### Task 3: Live and installation verification

**Files:** installed copies of modified/new plugin files only.

- [ ] Query a small station sample from the real API and verify the resulting feed mapping and search.
- [ ] Verify installed files have not changed unexpectedly; copy only changed plugin files.
- [ ] Run tests against installed code, compile changed Python files, and check `git diff --check`.
- [ ] Report any GUI or stream-playback verification limitations and ask for a Rhythmbox restart.
