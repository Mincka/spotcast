"""The SpotifyPlaylistsSensor object

Classes:
    - SpotifyPlaylistsSensor
"""

from logging import getLogger

from custom_components.spotcast.sensor.abstract_sensor import SpotcastSensor

LOGGER = getLogger(__name__)


class SpotifyPlaylistsSensor(SpotcastSensor):
    """A Home Assistant sensor reporting available playlists for a
    Spotify Account

    Properties:
        - state_class(str): the state class of the entity

    Methods:
        - _update_from_coordinator
    """

    GENERIC_NAME = "Spotify Playlists"
    ICON = "mdi:playlist-music"
    ICON_OFF = ICON
    UNITS_OF_MEASURE = "playlists"

    def _update_from_coordinator(self):
        """Updates the playlist count from the coordinator data"""

        count = self.coordinator.data["playlists_count"]

        LOGGER.debug(
            "Found %d playlist for spotify account `%s`",
            count,
            self.account.name
        )

        self._attr_state = count
