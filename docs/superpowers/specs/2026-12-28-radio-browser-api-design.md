# Radio Browser API integration

## Goal

Restore station discovery and playback in the Rhythmbox plugin using the current radio-browser.info API, without downloading and building a tree for the entire station directory.

## Approach

The alternatives considered were downloading the full directory and retaining local search, or loading a bounded initial selection and searching the API. The user chose the bounded selection and API search because it avoids loading tens of thousands of stations into the existing tree.

## Behavior

- The Stations tab loads an initial bounded selection of 500 stations, ordered by popularity; its existing local filters and category tree apply only to that selection.
- The Search tab queries the Radio Browser API by station name, including stations outside the initial selection, and returns at most 500 results. The interface makes the result limit and the distinction between local filtering and API search clear.
- Station names, genres, country, language, format, bitrate, icon, stream URL, and UUID are mapped from current API responses. Unicode text is preserved. Playback uses an appropriate stream URL and displays the station's name.
- The client follows the API's published server-discovery guidance, uses HTTPS and a descriptive user agent, and tries other discovered servers if one fails. Requests are bounded by timeouts and report failures rather than silently presenting them as an empty result.
- Existing bookmarks and recently played data are not deleted or overwritten by migration; previously saved stations continue to be usable where their stored stream URLs still work.
- Existing Icecast functionality stays separate. Repairing the upstream Icecast directory, redesigning the plugin UI, downloading the full Radio Browser database, and adding pagination are out of scope.

## Verification

Add offline regression tests for bounded listing, remote search, API response mapping and Unicode, UUID handling, server failure and fallback, error reporting, and legacy station compatibility. Exercise the real API with a small read-only query and verify the installed plugin where the local environment permits. Preserve the existing status-initialization fix.
