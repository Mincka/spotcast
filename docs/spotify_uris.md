# Getting a Spotify URI

Several Spotcast actions need to know *what* to play. You can give them either a Spotify link or a Spotify URI, whichever is easier for you to copy:

| | Example |
| :--- | :--- |
| Link | `https://open.spotify.com/album/1chw1DFmefTueG1VbNVoGN?si=...` |
| URI | `spotify:album:1chw1DFmefTueG1VbNVoGN` |

Both contain the same ID, and Spotcast converts links to URIs for you.

> [!NOTE]
> The [`track_context`](./services/play_media.md#data-dict) option is the exception: it only accepts a URI.

## Copy a link

This is the easiest way, and it works in every Spotify app.

- **Phone or tablet:** tap the three dots next to the song, album, playlist, artist or podcast, then **Share > Copy link**.
- **Desktop app or web player:** right-click the item, then **Share > Copy link** (the exact name depends on the item, for example **Copy Song Link**).
- **Browser:** open the item on [open.spotify.com](https://open.spotify.com) and copy the address from the address bar.

Paste the link as is. You can leave the `?si=...` part at the end, as well as the language in links like `https://open.spotify.com/intl-fr/album/...`.

> [!IMPORTANT]
> The link must start with `https://open.spotify.com/`. Spotcast cannot read shortened links such as `https://spotify.link/...`. Open them in a browser first, then copy the address of the page you land on.

## Copy a URI

In the Spotify desktop app:

1. Right-click the item and open the **Share** menu.
2. Hold **Alt** (Windows) or **Option** (Mac) while the menu is open. **Copy link** turns into **Copy Spotify URI**.
3. Click **Copy Spotify URI**.

## Convert a link by hand

Take the type and the ID from the link, and put `spotify:` in front:

`https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M?si=...` becomes `spotify:playlist:37i9dQZF1DXcBWIGoYBM5M`

## Get the URI of what is playing

If you use the official [Spotify integration](https://www.home-assistant.io/integrations/spotify/), its media player has the URI of the current song in its `media_content_id` attribute. You can read it under **Developer tools > States**, or use it in a template. For example, to like the song that is playing:

```yaml
action: spotcast.like_media
data:
    spotify_uris:
        - "{{ state_attr('media_player.spotify_foo', 'media_content_id') }}"
```

## Which URIs work with which action

| Action | Accepts |
| :--- | :--- |
| [`play_media`](./services/play_media.md) | One song, album, playlist, artist, podcast or episode |
| [`play_custom_context`](./services/play_custom_context.md) | A list of songs |
| [`add_to_queue`](./services/add_to_queue.md) | A list of songs or episodes |
| [`like_media`](./services/like_media.md) | A list of songs, albums or playlists |
| [`unlike_media`](./services/unlike_media.md) | A list of songs |

No URI at hand? [`play_from_search`](./services/play_from_search.md) plays the result of a search instead.
