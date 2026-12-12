# Changelog

This repository is the continuation of the original [fondberg/spotcast](https://github.com/fondberg/spotcast) project. For the history of releases prior to v6, see the [original project's releases](https://github.com/fondberg/spotcast/releases). Releases v6.3.0 through v6.5.2 are documented in the [GitHub release notes](https://github.com/Mincka/spotcast/releases).

## Unreleased

### Fixes

- Links copied from Spotify in a localized web player, such as `https://open.spotify.com/intl-fr/track/...`, now work in every action that takes a Spotify URI or link. The language part ended up in the URI (`spotify:intl-fr:track:...`), which Spotify does not recognize.

### Documentation

- New guide: [Getting a Spotify URI](docs/spotify_uris.md).

## v6.6.12 (2026-12-11)

### Fixes

- Home Assistant 2026.12 no longer logs "Detected that custom integration 'spotcast' calls `device_registry.async_get_device`" or "reads `DeviceInfo['identifiers']`". Spotcast looked up its device registry entries with a call Home Assistant deprecated (it stops working in 2027.8.0), and read a device's identifiers back out of its device info, which Home Assistant turned into a dataclass (that stops working in 2027.12.0). It now looks devices up within its own config entry and keeps the identifier itself. Both warnings came from the code that removes a Spotify Connect device once it is gone; the same change covers the cleanup of devices unavailable for longer than the stale device timeout, and the one-time migration of devices created by older versions (thanks @Sansverg0gne and @Booyaka101, [#108](https://github.com/Mincka/spotcast/issues/108)).

### Changes

- Spotcast now requires Home Assistant 2026.8 or later, the first version with the per-config-entry device lookup.

## v6.6.11 (2026-12-08)

### Fixes

- Spotcast loads again for Spotify apps in Development Mode. Since Spotify's February 2026 update their profile no longer includes the subscription `product`, and the Spotcast account device still read it, so every sensor and binary sensor failed to set up with `KeyError: 'product'`. The device model now reads "Spotify" when Spotify does not send the product (thanks @nareso, [#104](https://github.com/Mincka/spotcast/issues/104)).
- **Reconfigure** works on Spotcast entries. Home Assistant added a reconfigure step to its Spotify integration, which Spotcast builds on, and that step looked for data Spotcast stores elsewhere, so opening Reconfigure failed with "500 Internal Server Error". Spotcast now has its own step: it runs both Spotify authorizations again, lets you pick other application credentials when you have several, refuses a different Spotify account, and updates the entry in place ([#104](https://github.com/Mincka/spotcast/issues/104)).
- A Spotify account without a display name is now named after its id when it is added, instead of getting an empty title.

## v6.6.10 (2026-12-08)

### Fixes

- `spotcast.transfer_playback` resumes the track that was playing when its playback had no context. After Spotify's autoplay, or a track started on its own, the last known playback has a track but no album or playlist, and Spotcast started liked songs instead. It now resumes that track (or episode) at the same position, and only falls back to liked songs when nothing playable is known. It also no longer fails when the last known playback was an ad (thanks @drkdw, [#98](https://github.com/Mincka/spotcast/issues/98)).
- `spotcast/tracks` works again for Spotify apps in Development Mode. Spotify's February 2026 update renamed the `track` field of playlist entries to `item`, so every call failed with `KeyError: 'track'`. The same rename made `spotcast.play_media` with a playlist `track_context` report that the track was not part of the playlist. Both now read the new and the old field (thanks @froling, [#101](https://github.com/Mincka/spotcast/issues/101)).
- The followers, product and profile sensors no longer fail on every update for Spotify apps in Development Mode, which no longer get `followers`, `product` and `explicit_content` from Spotify since February 2026. The followers and product sensors report `unknown`, and the profile sensor keeps the attributes Spotify still sends ([#102](https://github.com/Mincka/spotcast/pull/102)).
- Unavailable items in Spotify's answers no longer break Spotcast: a removed track in a playlist, an unavailable saved episode or liked song, a missing image list in search results, or a device reported without id are now skipped ([#100](https://github.com/Mincka/spotcast/pull/100)).

## v6.6.9 (2026-12-07)

### Fixes

- `spotcast.transfer_playback` resumes an album on the track that was playing. When nothing was playing anymore and Spotcast rebuilt the playback from the last known state, an album restarted one track early, and if the first track (or a queued track that is the first of its own album) was playing, the call failed with `"position" can't be negative`. Albums now resume at the track itself, like playlists and liked songs already did, which also saves one or two calls to Spotify (thanks @drkdw, [#95](https://github.com/Mincka/spotcast/issues/95)).

## v6.6.8 (2026-11-27)

### Fixes

- Spotcast now recovers on its own when Spotify cannot be reached while Home Assistant starts. A timeout, a DNS or connection error, or a server error from Spotify during setup left the integration in "Failed to set up", Home Assistant never retried it, and every `spotcast.*` action failed with "Action spotcast.play_media not found" until the integration was reloaded by hand or Home Assistant restarted. Spotcast now tells Home Assistant to retry the setup in these cases, and it loads as soon as Spotify answers again. This covers the Spotify API, the token endpoint and Spotify rate limits; an authorization error still stops the setup, since a retry would not fix it (thanks @michaelarnauts, [#92](https://github.com/Mincka/spotcast/issues/92)).

## v6.6.7 (2026-11-10)

### Fixes

- Home Assistant 2026.11 no longer logs "The deprecated constant CONN_CLASS_CLOUD_POLL was used from spotcast" at startup. The config flow still declared a connection class that Home Assistant stopped reading long ago (it comes from `iot_class` in the manifest), and the constant it used is removed in Home Assistant 2027.5.0, which would have stopped Spotcast from loading. The declaration is gone and nothing else changes (thanks @tschoehuijs, [#83](https://github.com/Mincka/spotcast/issues/83)).

## v6.6.5 (2026-10-27)

### Fixes

- Casting to a Google Cast device no longer leaves a connection open on the device after every call. Each play service call that targeted a Cast entity opened a new connection to the device to launch Spotify, and nothing ever closed it, so the connection kept reconnecting in the background for as long as Home Assistant ran. A speaker that received a few plays a day collected dozens of them, until it refused new connections and every later cast to it failed until Home Assistant was restarted. Spotcast now closes the connection once Spotify has taken over playback, and also when the launch or the playback request fails. Spotify keeps playing on the device after the connection closes (thanks @algovera, [#80](https://github.com/Mincka/spotcast/issues/80)).

### Project changes

- HACS now installs Spotcast from a `spotcast.zip` file attached to each GitHub release instead of the source archive of the tag. Nothing changes for users, and the download count of that file shows how many installs and updates each release gets ([#79](https://github.com/Mincka/spotcast/pull/79)).

## v6.6.4 (2026-09-22)

### Fixes

- Targeting a `*_spotcast` media player with a Spotcast account it does not belong to now fails immediately with "`media_player.x` is the Spotify Connect device of account `A` and cannot be used by account `B`" and points at the device's Google Cast entity. A Spotify Connect device is signed in to a single account, so the other account's command got a 404 from Spotify, and Spotcast waited 12 seconds for the device to appear before giving up with "not available on Spotify Connect" (or, for `transfer_playback`, the raw "Device not found"). The transfer path now also waits and retries once when a device is still registering, as `play_media` already did, and the timeout message names the account ([#76](https://github.com/Mincka/spotcast/issues/76)).
- Newly created `*_spotcast` entities get a valid entity id when the Spotify account id contains a dot or a dash: an id like `first.last-xx` produced `media_player.<device>_first.last-xx_spotcast`, which Home Assistant flags as invalid and will refuse from 2027.2. Entities already in the registry keep their stored entity id ([#76](https://github.com/Mincka/spotcast/issues/76)).

## v6.6.3 (2026-09-19)

### Fixes

- A wrong Client ID or Client Secret no longer strands the setup on Spotify's error page. Home Assistant stores application credentials outside the integration and never checks them, so a typo sent the user to Spotify's own "INVALID_CLIENT" page, the flow never heard back, and reinstalling Spotcast did not bring the credentials form back. Spotcast now asks Spotify to validate the stored pair before the redirect, both on setup and on reauthentication, and aborts with "Spotify rejected the Client ID or Client Secret stored in Home Assistant" plus a direct link to the Application credentials panel where they can be deleted. The first setup screen also links to the new [changing or resetting the application credentials](docs/config/spotcast_configuration.md#changing-or-resetting-the-application-credentials) section of the guide ([#73](https://github.com/Mincka/spotcast/issues/73)).

## v6.6.2 (2026-09-07)

### Fixes

- A cast to an unreachable or refusing Chromecast now fails with a clear error instead of hanging the service call. Spotcast waited on the device with no timeout, both when building the player and again inside the app launch, so a powered-down or unreachable device blocked `spotcast.play` indefinitely. Every wait is now bounded to 20 seconds and reports "Could not connect to `<device>` within 20s". Separately, when the device refused the Spotify credentials, the refusal was raised on pychromecast's socket thread where it was logged and discarded, and the launch loop kept polling for an answer that had already arrived, so the caller only ever saw "Timeout when waiting for status response from Spotify app". The refusal is now recorded and raised to the caller with the device's own account of it, for example "Spotify refused the credentials for this device (status=108, statusString=ERROR-CANNOT-LOAD, spotifyError=409)" (thanks @chsienki, [#67](https://github.com/Mincka/spotcast/pull/67)).

### Project changes

- The development environment now tracks Home Assistant 2026.9.1 (from 2026.7.2) and the PyJWT override in `pyproject.toml` is gone, since Home Assistant pins PyJWT 2.13.0 itself from 2026.8.0 onward. A dependency audit of the locked environment found no known vulnerabilities, and every runtime dependency (spotipy 2.26.0, RapidFuzz 3.14.6, PyChromecast 14.0.10) is at its latest release.

## v6.6.1 (2026-08-23)

### Fixes

- A Spotify rate limit (`429`) no longer blocks Home Assistant for hours. spotipy retried a `429` by sleeping the full `Retry-After` (up to 6 hours, up to 3 times) inside a Home Assistant worker thread, once per account and once per action call, so a rate limit left coordinator refreshes and `play_media` calls hanging for hours and every waking thread immediately re-knocked on a door that had already said no. Spotcast now disables spotipy's `429` retry, reads `Retry-After` once and pauses every account sharing the client id until the window expires: refreshes fail fast with "Spotify rate limit active ... paused for N s (until HH:MM:SS)", action calls return "Spotify is rate limiting this client id. Try again in N s", system health shows a `Rate Limit` row, and everything resumes on its own ([#68](https://github.com/Mincka/spotcast/issues/68)).

## v6.6.0 (2026-07-25)

### Changes

- The integration is now available in German. The configuration flow, the options form and all ten service definitions are translated, bringing the shipped languages to English, French and German (thanks @vlntnwbr, [#63](https://github.com/Mincka/spotcast/pull/63)).

### Project changes

- Translation files are covered by a consistency test. `strings.json` and `translations/en.json` must stay identical, and every other language file must expose the same keys with the same `{placeholder}` tokens and no blank strings. New languages are picked up automatically, so a missing key can no longer fall back to English unnoticed ([#64](https://github.com/Mincka/spotcast/pull/64)).

## v6.5.4 (2026-07-21)

### Fixes

- A `401` from the Spotify API on a token the session still considers valid no longer surfaces as a coordinator error: the account forces a token refresh and retries the call once. Spotify occasionally rejects a freshly refreshed token (`Access token missing`), which previously failed the whole update cycle.
- The desktop session keeps its refresh token when Spotify omits `refresh_token` from a refresh response. The response replaced the stored token wholesale, which would have left the session permanently unable to refresh.

## v6.5.3 (2026-07-16)

### Fixes

- The playlists and liked songs count lookups are cached (5 minutes at the default refresh rate) instead of hitting the Spotify API on every update cycle, cutting steady-state API calls per account by roughly 40%. Liking or unliking media refreshes the cached count on the next cycle ([#54](https://github.com/Mincka/spotcast/issues/54)).
- When Spotify's API returns repeated server errors, the coordinator now reports "Spotify API temporarily unavailable (server errors)" instead of echoing the misleading `http status: 429` that the spotipy library hard-codes on retry exhaustion ([#54](https://github.com/Mincka/spotcast/issues/54), [spotipy-dev/spotipy#805](https://github.com/spotipy-dev/spotipy/issues/805)). Genuine rate limits keep the previous message.
- A failed refresh logs one error instead of two: the profile malfunction binary sensor no longer duplicates the coordinator's error line ([#54](https://github.com/Mincka/spotcast/issues/54)).
- A server error (5xx) from Spotify's token endpoint (`accounts.spotify.com`) is now treated as a temporary outage like any other Spotify 5xx: one clear error line and a 30 second refresh backoff, instead of the misleading `Token request for spotcast failed (unknown): unknown_error` followed by a raw `503, message='Service Unavailable'` error on every cycle. Genuine token failures (4xx) now include the HTTP status in the log.
- The device manager applies the same 30 second backoff after a failed device refresh: it previously set the retry supervisor's internal health flag directly, which bypassed both the backoff scheduling and the error de-duplication reset on recovery.
- The stale-device purge survives Home Assistant restarts (unavailability timestamps are persisted) and now also removes devices left over from previous Spotcast versions once they exceed the timeout ([#56](https://github.com/Mincka/spotcast/issues/56)).
- System health no longer leaks Spotify account ids or usernames into bug reports: accounts are reported as `Account 1`, `Account 2`, and so on.
- The `Device Registration Endpoint` system health check reported `unreachable` for everyone: it passed a bare hostname instead of a URL, so the request never started. It now checks the full address.

### Changes

- New per-account options: the number of days before unavailable devices are removed (default 7, 0 = immediately), and a device filter (deny or allow mode, with case-insensitive name patterns such as `*Jam*`) controlling which Spotify Connect devices get a `media_player` entity ([#56](https://github.com/Mincka/spotcast/issues/56)). See the [configuration guide](./docs/config/spotcast_configuration.md#integration-options).
- Migrated off the Spotify Web API endpoints removed by the [February 2026 platform changes](https://developer.spotify.com/documentation/web-api/references/changes/february-2026), which are rejected for Spotify applications created after 2026-02-11 ([#57](https://github.com/Mincka/spotcast/issues/57)): `like_media`/`unlike_media` now use `/me/library`, and playlist track listing uses `/playlists/{id}/items`. Both replacements also work for older applications.
- Removed the unused artist top-tracks helper; its endpoint was removed by Spotify with no replacement.

### Deprecations

- The `spotcast/categories` WebSocket endpoint is **deprecated**: Spotify removed Browse categories with no replacement for applications created after 2026-02-11 (older applications are grandfathered for now). The endpoint returns an empty list with a warning instead of raising for applications without access, and will be removed in a future release once grandfathered applications lose access.

## v6.2.0 (2026-07-12)

### Fixes

- Reauthentication no longer crashes on accounts created by older versions: legacy or malformed config entries missing `external_api` fields now fall back gracefully and show the reauth form instead of raising ([fondberg/spotcast#571](https://github.com/fondberg/spotcast/issues/571)).
- `transfer_playback` resumes at the currently playing track by passing its URI directly, instead of paginating through the whole context to find its position. Transferring playback of a large playlist is now a single request rather than dozens ([fondberg/spotcast#582](https://github.com/fondberg/spotcast/issues/582)).
- Starting playback on a device that Spotify Connect reports as momentarily unavailable now waits for it and retries once, instead of surfacing an immediate 404 popup. If the device stays unavailable, the error message is clear about the cause ([fondberg/spotcast#572](https://github.com/fondberg/spotcast/issues/572)).
- Spotify Connect devices keep a stable Home Assistant identity across reconnects. Entities and devices are now keyed on the device name and account rather than the ephemeral Spotify Connect device id, so a device that reconnects with a new id reuses its existing entity instead of spawning `_2`..`_6` duplicates ([fondberg/spotcast#580](https://github.com/fondberg/spotcast/issues/580), [fondberg/spotcast#586](https://github.com/fondberg/spotcast/issues/586)).
- `random` start on a Spotify editorial or algorithmic playlist now spans the whole playlist. The real track count is resolved through Spotify's internal metadata endpoint (which, unlike the public Web API, does not 404 on those playlists), falling back to the previous pseudo-random window only when that endpoint is unavailable ([fondberg/spotcast#569](https://github.com/fondberg/spotcast/issues/569)).

### Changes

- Desktop token authorization no longer requires the relay server. During setup you can now choose to authorize in the browser, copy the resulting address-bar URL, and paste it back into Home Assistant, which completes the token exchange itself. The relay server remains available as an optional automatic path.
- Reauthentication dialog strings are inlined (fixing a missing label in the reauth popup), and a mismatched French step key was corrected.

### Branding

- The integration now ships its own green Spotcast icon and logo through the local `brand/` folder, so it is no longer visually confused with the official Spotify integration.
- Package metadata capitalizes "Chromecast" and "Spotify Connect" correctly.

## v6.1.0 (2026-07-12)

### Changes

- Entity updates are now driven by a per-account `DataUpdateCoordinator`. Sensors, binary sensors and the Spotify Connect device manager refresh in a single API burst per update interval instead of polling individually, eliminating the "Updating spotcast sensor took longer than the scheduled update interval" log spam ([fondberg/spotcast#608](https://github.com/fondberg/spotcast/issues/608)).
- The `base_refresh_rate` option now controls the actual update cadence and applies immediately when changed, without the previous hidden 30 second polling floor ([fondberg/spotcast#592](https://github.com/fondberg/spotcast/issues/592)). Values as low as 5 seconds are accepted.
- Calling `homeassistant.update_entity` on a Spotcast entity now triggers a real refresh through the coordinator.
- Spotcast devices can now be deleted from the Home Assistant UI, and devices unavailable for more than 7 days are removed automatically. Spotify session devices (Jams) no longer accumulate forever ([fondberg/spotcast#608](https://github.com/fondberg/spotcast/issues/608)).
- Granted OAuth scopes are validated at setup: if a newer version requires additional permissions, Home Assistant now prompts for reauthentication instead of failing with unexplained 403 errors ([fondberg/spotcast#601](https://github.com/fondberg/spotcast/issues/601)).
- `play_media` accepts an album or playlist URI in `track_context`, playing the track inside that context (feature designed in [fondberg/spotcast#551](https://github.com/fondberg/spotcast/issues/551), thanks @sermayoral).
- `play_from_search` and search endpoints tolerate a null item list from Spotify (thanks @iammoen, [fondberg/spotcast#604](https://github.com/fondberg/spotcast/pull/604)); `random` start handles playlist payloads with an `items` key (thanks @superbullock, [fondberg/spotcast#609](https://github.com/fondberg/spotcast/pull/609)).

### Documentation

- The README and the configuration guide now state that part of the authentication uses the official Spotify desktop application's identity and may break without notice if Spotify changes its systems.
- One consolidated bug-report template (stable and pre-release), with links to the configuration and debug-log guides.

## v6.0.0 (2026-07-11)

Spotcast v6 is a complete rewrite of the integration. It requires **Home Assistant 2026.4 or newer**.

### Highlights

- **New configuration flow**: accounts are set up through the UI using OAuth application credentials and a one-time desktop token relay. The `sp_dc`/`sp_key` YAML configuration is gone. See the [configuration guide](./docs/config/spotcast_configuration.md).
- **New actions**: the `spotcast.start` service is replaced by dedicated actions - `play_media`, `play_liked_songs`, `play_dj`, `play_from_search`, `play_custom_context`, `play_saved_episodes`, `transfer_playback`, `add_to_queue` and `like_media`.
- **WebSocket API**: endpoints for accounts, devices, cast devices, categories, playlists, tracks, liked media, search, views and playback state, usable by frontend cards.
- **Entities**: sensors, binary sensors and media players are created for each Spotify account.
- **Multi-account support** with a default account and per-call account selection.

### Changes consolidated from the original repository's pending pull requests

- Removed deprecated Spotify Web API usage (audio features, category playlists - `spotcast.play_category` is gone) and modernized the integration for recent Home Assistant and Python versions ([fondberg/spotcast#610](https://github.com/fondberg/spotcast/pull/610)).
- Graceful handling of Spotify 404 responses on editorial/algorithmic playlists ([fondberg/spotcast#611](https://github.com/fondberg/spotcast/pull/611)).
- Dead code cleanup ([fondberg/spotcast#612](https://github.com/fondberg/spotcast/pull/612)).
- Device names are sanitized into valid entity IDs, fixing accounts and devices with non-ASCII characters ([fondberg/spotcast#614](https://github.com/fondberg/spotcast/pull/614)).
- `play_from_search` no longer fails when Spotify search results contain null entries ([fondberg/spotcast#616](https://github.com/fondberg/spotcast/pull/616)).

### Removed

- The legacy cookie-based (`sp_dc`/`sp_key`) private API machinery is gone entirely: v6 authenticates through OAuth application credentials and a desktop token. This also removes the `pyotp` dependency and the cookie-extraction documentation.

### Project changes

- The project is now maintained at [Mincka/spotcast](https://github.com/Mincka/spotcast); see the [NOTICE](./NOTICE) file for attribution.
- The PowerShell relay server script is now part of the repository (`scripts/relay_server.ps1`).
- Installation is done through HACS as a custom repository until the project is accepted into the HACS default store.
