"""The SpotifyProfileSensor object

Classes:
    - SpotifyProfileSensor
"""

from logging import getLogger

from homeassistant.const import STATE_OK

from custom_components.spotcast.utils import copy_to_dict
from custom_components.spotcast.sensor.abstract_sensor import (
    SpotcastSensor
)

LOGGER = getLogger(__name__)


class SpotifyProfileSensor(SpotcastSensor):
    """A Home Assistant sensor reporting information about the profile
    of a Spotify Account

    Properties:
        - entity_picture(str): the link to the entity picture for the
            sensor

    Methods:
        - _update_from_coordinator
    """

    GENERIC_NAME = "Spotify Profile"
    ICON = "mdi:account"
    DEFAULT_ATTRIBUTES = {}
    STATE_CLASS = None

    @property
    def entity_picture(self) -> str:
        """Link to the entity picture for the sensor"""
        if self.state == STATE_OK:
            return self.account.image_link

        return None

    @property
    def _default_attributes(self) -> dict:
        """Builds a set of default attributes for the sensor"""
        return {}

    def _update_from_coordinator(self):
        """Updates the profile from the coordinator data"""
        profile = copy_to_dict(self.coordinator.data["profile"])

        LOGGER.debug(
            "Profile retrieve for account id `%s`", profile["id"],
        )

        self._attributes = self._clean_profile(profile)
        self._attributes["entry_id"] = self.account.entry_id
        self._attr_state = STATE_OK

    @staticmethod
    def _clean_profile(profile: dict) -> dict:
        """Cleans the profile for a better attributes result in Home
        Assistant

        Args:
            - profile(dict): the raw profile from Spotify API

        Returns:
            - dict: a clean profile for better
        """

        # `explicit_content`, `followers`, `country`, `email` and
        # `product` are no longer returned to Development Mode apps since
        # Spotify's February 2026 update: keep only what is there
        explicit_content = profile.pop("explicit_content", None)

        if explicit_content is not None:
            profile["filter_explicit_enabled"] = explicit_content.get(
                "filter_enabled"
            )
            profile["filter_explicit_locked"] = explicit_content.get(
                "filter_locked"
            )

        followers = profile.pop("followers", None)

        if followers is not None:
            profile["followers_count"] = followers.get("total")

        for key in ("href", "external_urls", "images"):
            profile.pop(key, None)

        return profile
