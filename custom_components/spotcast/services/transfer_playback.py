"""Module for the transfer_playback service

Functions:
    - async_transfer_playback
"""

from logging import getLogger

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv
from homeassistant.util.read_only_dict import ReadOnlyDict
import voluptuous as vol


from custom_components.spotcast.spotify.account import SpotifyAccount
from custom_components.spotcast.services.play_media import async_play_media
from custom_components.spotcast.services.utils import EXTRAS_SCHEMA
from custom_components.spotcast.utils import copy_to_dict, get_account_entry

LOGGER = getLogger(__name__)

TRANSFER_PLAYBACK_SCHEMA = vol.Schema({
    vol.Required("media_player"): cv.ENTITY_SERVICE_FIELDS,
    vol.Optional("account"): cv.string,
    vol.Optional("data"): EXTRAS_SCHEMA,
})


async def async_transfer_playback(hass: HomeAssistant, call: ServiceCall):
    """Service to start playing media

    Args:
        - hass(HomeAssistant): the Home Assistant Instance
        - call(ServiceCall): the service call data pack
    """

    # get the current playback
    account_id = call.data.get("account")

    entry = get_account_entry(hass, account_id)

    LOGGER.debug("Loading Spotify Account for User `%s`", account_id)
    account = await SpotifyAccount.async_from_config_entry(
        hass=hass,
        entry=entry
    )

    playback_state = await account.async_playback_state(force=True)
    call_data = copy_to_dict(call.data)
    call_data["data"] = call_data.get("data", {})
    last_playback_state = await account.async_last_playback_state()

    # check if no active playback
    if playback_state == {} and not _is_resumable(last_playback_state):
        LOGGER.warning("No known playback state. Defaults back to liked songs")
        call_data["spotify_uri"] = account.liked_songs_uri
    elif playback_state != {}:
        call_data["spotify_uri"] = None
    else:
        call_data = await async_rebuild_playback(call_data, account)

    call.data = ReadOnlyDict(call_data)

    await async_play_media(hass, call)


def _get_context_uri(playback_state: dict) -> str:
    """Returns the uri of the playback context from the playback state
    provided. Returns None if not context exist"""
    context: dict = playback_state.get("context")

    if context is None:
        context = {}

    return context.get("uri")


def _get_item_uri(playback_state: dict) -> str | None:
    """Returns the uri of the track or episode in the playback state
    provided, if Spotify can start it on its own. Returns None for no
    item, an ad or a local file"""
    item: dict = playback_state.get("item") or {}
    uri: str = item.get("uri") or ""

    if uri.startswith(("spotify:track:", "spotify:episode:")):
        return uri

    return None


def _is_resumable(playback_state: dict) -> bool:
    """Checks if a playback can be rebuilt from the playback state
    provided: it needs a context, or at least a track or episode"""
    return (
        _get_context_uri(playback_state) is not None
        or _get_item_uri(playback_state) is not None
    )


async def async_rebuild_playback(
    call_data: dict,
    account: SpotifyAccount,
) -> dict:
    """Adds detail to the service call to restart the playback from
    the last known playback state

    Args:
        - call_data(dict): the data part of the service call
        - account(SpotifyAccount): the spotify account to rebuild
            playback from

    Return:
        - dict: the call_data modified with the last known state
            information
    """
    last_playback_state: dict = await account.async_last_playback_state()
    context_uri = _get_context_uri(last_playback_state)
    extras = call_data.get("data", {})

    # without a context (Spotify's autoplay, or a track started on its
    # own), resume the track or episode that was playing (#98)
    if context_uri is None:
        item_uri = _get_item_uri(last_playback_state)
        call_data["spotify_uri"] = item_uri

        # play the track alone, not from its album
        if item_uri.startswith("spotify:track:"):
            extras.setdefault("track_context", "track")
    else:
        call_data["spotify_uri"] = context_uri

    # set extras if not set by user. Spotify may report no progress
    # (an ad, an unknown item), then playback starts at the beginning
    repeat = last_playback_state.get("repeat_state")
    shuffle = last_playback_state.get("shuffle_state")
    progress_ms = last_playback_state.get("progress_ms")

    if extras.get("repeat") is None and repeat is not None:
        extras["repeat"] = repeat

    if extras.get("shuffle") is None and shuffle is not None:
        extras["shuffle"] = shuffle

    if extras.get("position") is None and progress_ms is not None:
        extras["position"] = progress_ms/1000

    # ensure modification are set in main call data
    call_data["data"] = extras

    if context_uri is None or extras.get("offset") is not None:
        return call_data

    context_type: str = last_playback_state["context"].get("type")
    item_uri = (last_playback_state.get("item") or {}).get("uri")

    # no item to resume at (an ad, an unknown item): start the context
    if item_uri is None:
        call_data["data"]["offset"] = 0
        return call_data

    # set the offset according to the context type. Albums, playlists and
    # liked songs resume at the current track's uri: Spotify starts that
    # exact track, and a queued track from outside the context plays, then
    # the context restarts from its first track. A numeric index needed
    # extra API calls and was off by one for albums (#95, #582).
    if context_type in ("album", "playlist", "collection"):
        call_data["data"]["offset"] = item_uri
    # change the context to the episode if context is show
    elif context_type == "show":
        call_data["spotify_uri"] = item_uri
        call_data["data"]["offset"] = 0
    elif context_type == "artist":
        call_data["data"]["offset"] = None
    else:
        call_data["data"]["offset"] = 0

    return call_data
