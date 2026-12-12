<img alt="Spotcast" src="https://raw.githubusercontent.com/Mincka/spotcast/main/assets/images/logo/green/128.png">

------------------------------------------------------------------------------

[![release](https://img.shields.io/github/v/release/Mincka/spotcast?include_prereleases)](https://github.com/Mincka/spotcast/releases)
[![tests](https://github.com/Mincka/spotcast/actions/workflows/unittest.yml/badge.svg?branch=main)](https://github.com/Mincka/spotcast/actions/workflows/unittest.yml)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue)](https://github.com/Mincka/spotcast/blob/main/LICENSE)
![maintenance](https://img.shields.io/maintenance/yes/2026.svg)

Spotcast is a Home Assistant custom integration that starts Spotify playback on an idle Chromecast or Spotify Connect device, so your automations can target both device families the same way.

> [!IMPORTANT]
> Spotcast requires a **Spotify Premium** account and Home Assistant `2026.8` or later.

## Installation

Spotcast is in the catalog of the Home Assistant Marketplace (previously known as HACS):

1. Go to **Settings > Marketplace**.
2. Search for **Spotcast** and open it.
3. Select **Install**, then **Install** again in the dialog.
4. Restart Home Assistant if a repair asks you to.

Or open its page directly:

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Mincka&repository=spotcast&category=integration)

Home Assistant refreshes the catalog when it starts and every 6 hours. If Spotcast does not show up, restart Home Assistant.

You can also [install it manually](./docs/config/manual_installation.md).

### Coming from the original fondberg/spotcast?

Follow the [migration guide](./docs/config/migration.md) to switch to this version.

## Setup

1. Create an app in the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) with `https://my.home-assistant.io/redirect/oauth` as a **Redirect URI**, or reuse the one you created for the official Spotify integration.
2. Add the Spotcast integration in Home Assistant:

   [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=spotcast)

3. Enter the Client ID and Client Secret of your app, then follow the steps on screen.

The [configuration guide](./docs/config/spotcast_configuration.md) explains each step in detail. Entered the wrong Client ID or Client Secret? Home Assistant keeps them outside the integration, so see [changing or resetting the application credentials](./docs/config/spotcast_configuration.md#changing-or-resetting-the-application-credentials).

The [official Spotify integration](https://www.home-assistant.io/integrations/spotify/) is not required, except for media browsing.

## Options

Each account exposes options under **Settings > Devices & services > Spotcast > Configure**:

| Option | Description |
| :--- | :--- |
| Set as default account | Which account actions use when none is specified. |
| Base Refresh Rate | How often (seconds) Spotcast polls Spotify. Default `30`. |
| Days before removing unavailable devices | Grace period before a vanished Spotify Connect device (ended Jam session, absent phone) and its entity are removed. Default `7`, `0` = immediately. Survives restarts and also cleans up leftovers from previous versions. |
| Device filter mode + patterns | Deny or allow list of device-name patterns (case-insensitive, `*` wildcards) controlling which Spotify Connect devices get a `media_player` entity, e.g. `*Jam*`. |

See [Integration Options](./docs/config/spotcast_configuration.md#integration-options) for details and examples.

## Actions

| Action                                                                 | Description                                                                                          |
| :---                                                                   | :---                                                                                                 |
| [spotcast.play_media](./docs/services/play_media.md)                   | Starts playback on a Chromecast or Spotify Connect device using the provided URI as context.         |
| [spotcast.play_liked_songs](./docs/services/play_liked_songs.md)       | Starts playback on a Chromecast or Spotify Connect device using the user's saved tracks as context.  |
| [spotcast.play_dj](./docs/services/play_dj.md)                         | Starts playback on a Chromecast or Spotify Connect device using the DJ feature as context.           |
| [spotcast.play_from_search](./docs/services/play_from_search.md)       | Starts playback on a Chromecast or Spotify Connect device using a search result as context.          |
| [spotcast.play_custom_context](./docs/services/play_custom_context.md) | Starts playback on a Chromecast or Spotify Connect device using a list of URIs as context.           |
| [spotcast.play_saved_episodes](./docs/services/play_saved_episodes.md) | Plays the podcast episodes from the user's `Saved Episodes` list.                                    |
| [spotcast.transfer_playback](./docs/services/transfer_playback.md)     | Transfers the active or most recent playback to the provided device.                                 |
| [spotcast.add_to_queue](./docs/services/add_to_queue.md)               | Adds songs to the playback queue. Fails and returns an error if there is no active playback.         |
| [spotcast.like_media](./docs/services/like_media.md)                   | Adds a list of media URIs to the user's liked content.                                               |
| [spotcast.unlike_media](./docs/services/unlike_media.md)               | Removes a list of track URIs from the user's liked content.                                          |

Actions that take a URI also accept a link copied from Spotify's **Share** menu. See [Getting a Spotify URI](./docs/spotify_uris.md).

### Data

Playback actions accept a common `data` section. Here is a list of the common options; some actions have additional options, see each action's documentation for details.

| Option          | Type                      | Default | Description                                                                                                          |
| :---:           | :---:                     | :---:   | :---                                                                                                                 |
| `position`      | `positive_float`          | `0.000` | The position (in seconds) at which to start playback of the first item in the context.                              |
| `offset`        | `positive_int`            | `0`     | The item in the context to start playback at. Zero based and cannot be negative.                                     |
| `volume`        | `int`, `range 0-100`      | `null`  | The volume percentage (as an integer) to start playback at. Volume is kept unchanged if `null`.                      |
| `repeat`        | `track \| context \| off` | `null`  | The repeat mode. Kept unchanged if `null`.                                                                           |
| `shuffle`       | `bool`                    | `null`  | Sets the playback to shuffle if `True`. Kept unchanged if `null`.                                                    |
| `limit`         | `positive_int`            | `null`  | The maximum number of items retrieved from a Spotify API endpoint. Retrieves all items if `null`.                    |
| `random`        | `bool`                    | `False` | Starts the context playback at a random item. Only available for albums, playlists and custom contexts.              |
| `track_context` | `track \| album \| context URI` | `album` | Sets the context of a track. With `album`, the rest of the album plays after the song ends; with `track`, playback stops; with an album or playlist URI (e.g. `spotify:playlist:xxxx`), the track plays inside that context and the context continues afterwards. The track must be part of the context. |

## Entities

Spotcast creates multiple entities for each Spotify account.

### Sensors

| Example name                        | Description                                                                            | States          |
| :---                                | :---                                                                                   | :---:           |
| `sensor.[...]_spotify_profile`      | Reports the profile of the Spotify account. Provides attributes linked to the account. | `ok\|unknown`   |
| `sensor.[...]_spotify_devices`      | Tracks the number of devices available for the account.                                | `int`           |
| `sensor.[...]_spotify_followers`    | Tracks the number of followers the account has. `unknown` for Spotify apps in Development Mode, which no longer get it since February 2026. | `int\|unknown`  |
| `sensor.[...]_spotify_liked_songs`  | Tracks the number of songs liked by the account.                                       | `int`           |
| `sensor.[...]_spotify_playlists`    | Tracks the number of playlists created by the account.                                 | `int`           |
| `sensor.[...]_spotify_current_playlist` | Reports the name of the playlist currently playing, resolved through Spotify's internal endpoint so it also works for editorial playlists. | `str\|unknown`  |
| `sensor.[...]_spotify_account_type` | Diagnostic sensor that reports the type of account connected through Spotcast.         | `user`          |
| `sensor.[...]_spotify_product`      | Diagnostic sensor that reports the subscription level of the account. `unknown` for Spotify apps in Development Mode, which no longer get it since February 2026. | `premium\|free\|unknown` |

### Binary sensors

| Example name                                      | Description                                                                                    |
| :---                                              | :---                                                                                           |
| `binary_sensor.[...]_is_default_spotcast_account` | Diagnostic sensor that confirms if the account is currently the default account for Spotcast.  |
| `binary_sensor.[...]_spotify_profile_malfunction` | Diagnostic error sensor that turns on when a connection issue happens with the API.            |

### Media players

Spotcast creates `media_player` entities and devices to represent Spotify Connect devices linked to a Spotcast account. These media players do not implement any playback functionality and are meant to be used in action calls when starting playback on a Spotify Connect device.

Each of these entities belongs to the account named in it (`Spotcast (<account>) - <device>`) and can only be targeted with that account. A Spotify Connect device is signed in to a single Spotify account, and Spotify offers no way to change that remotely, so a call from another account fails with an explicit error. To use a Chromecast with another Spotcast account, target its Google Cast `media_player` entity instead: Spotcast relaunches the Spotify app there, signed in with the calling account.

## WebSocket API

Spotcast provides multiple WebSocket API endpoints, used for example by companion frontend cards:

| Endpoint                                                    | Description                                                                                                                                     |
| :---                                                        | :---                                                                                                                                            |
| [`spotcast/accounts`](./docs/websocket/accounts.md)         | Provides a list of accounts linked to Spotcast.                                                                                                 |
| [`spotcast/castdevices`](./docs/websocket/cast_devices.md)  | Provides a list of Chromecast devices available in Home Assistant.                                                                              |
| [`spotcast/categories`](./docs/websocket/categories.md)     | **Deprecated.** Provides a list of Browse categories an account has access to. Empty for Spotify applications created after 2026-02-11 (endpoint removed by Spotify with no replacement).  |
| [`spotcast/devices`](./docs/websocket/devices.md)           | Provides a list of Spotify Connect devices available to the account.                                                                            |
| [`spotcast/liked_media`](./docs/websocket/liked_media.md)   | Provides the list of liked tracks for an account.                                                                                               |
| [`spotcast/player`](./docs/websocket/player.md)             | Provides the playback state of an account.                                                                                                      |
| [`spotcast/playlists`](./docs/websocket/playlists.md)       | Provides the list of the user's playlists.                                                                                                      |
| [`spotcast/search`](./docs/websocket/search.md)             | Searches Spotify for playlists, tracks, albums or artists.                                                                                      |
| [`spotcast/tracks`](./docs/websocket/tracks.md)             | Provides the list of tracks in a playlist.                                                                                                      |

## Project scope

Spotcast focuses on one thing and aims to do it well: **starting and transferring Spotify playback from Home Assistant automations**, including on devices that are not signed into your Spotify account (like Chromecast speakers). It intentionally keeps side features minimal.

If you are looking for comprehensive Spotify control from Home Assistant (full media player, browsing, favorites management, near-complete Web API coverage), have a look at [SpotifyPlus](https://github.com/thlucas1/homeassistantcomponent_spotifyplus) and its companion [SpotifyPlus Card](https://github.com/thlucas1/spotifyplus_card) - they complement Spotcast rather than compete with it.

## Projects using Spotcast

- [Google Home Resume](https://github.com/TheFes/Google-Home-Resume) by [TheFes](https://github.com/TheFes) - resumes what was playing on Google Home speakers after a TTS message or another interruption, including Spotify through `spotcast.transfer_playback`.
- [Room Music Follow - Spotify](https://github.com/fixtse/blueprints/blob/main/follow_spotify.yaml) by [fixtse](https://github.com/fixtse) - a script blueprint that starts a playlist on a speaker or moves the current Spotify playback to it, with `spotcast.play_media` and `spotcast.transfer_playback`.

Built something on Spotcast? Open an issue or a pull request to add it here.

## Related projects

- [SpotifyPlus](https://github.com/thlucas1/homeassistantcomponent_spotifyplus) and [SpotifyPlus Card](https://github.com/thlucas1/spotifyplus_card) - a comprehensive Spotify integration and card, recommended when you need full Spotify control beyond starting playback.

## Contributing

Contributions are welcome! Please read the [contributing guidelines](./CONTRIBUTING.md) for the branch model, development setup and quality gates (test coverage and pylint score). For a technical overview of how the integration works (the two Spotify tokens, the Chromecast handshake, and how it relates to the built-in Spotify integration), see the [architecture document](./docs/architecture.md).

## Credits

Spotcast was created by [Niklas Fondberg](https://github.com/fondberg), who passed away in 2024. This project continues in his memory. It was maintained, including the complete v5/v6 rewrite, by [Felix Cusson](https://github.com/fcusson). Thanks to them and to all the [contributors](https://github.com/Mincka/spotcast/graphs/contributors) who made this project possible. It is now maintained by [Julien Ehrhart](https://github.com/Mincka).

## License

[Apache 2.0](./LICENSE) - see also the [NOTICE](./NOTICE) file.
