"""The SpotifyFollowersSensor object

Classes:
    - SpotifyFollowersSensor
"""

from logging import getLogger

from custom_components.spotcast.sensor.abstract_sensor import SpotcastSensor

LOGGER = getLogger(__name__)


class SpotifyFollowersSensor(SpotcastSensor):
    """A Home Assistant sensor reporting the number of followers for
    an account

    properties:
        - state_class(str): the state class of the sensor

    Methods:
        - _update_from_coordinator
    """

    GENERIC_NAME = "Spotify Followers"
    ICON = "mdi:account-multiple"
    ICON_OFF = ICON
    UNITS_OF_MEASURE = "followers"

    def _update_from_coordinator(self):
        """Updates the number of followers from the coordinator data"""
        profile = self.coordinator.data["profile"]

        # `followers` is no longer returned to Development Mode apps
        # since Spotify's February 2026 update
        follower_count = (profile.get("followers") or {}).get("total")

        LOGGER.debug(
            "Found %s followers for spotify account `%s`",
            follower_count,
            self.account.name
        )

        self._attr_state = follower_count
