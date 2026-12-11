"""Module the SpotifyDevice media player

Classes:
    - SpotifyDevice
"""

from logging import getLogger

from homeassistant.components.media_player import MediaPlayerEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.const import (
    STATE_ON,
    STATE_OFF,
    STATE_UNAVAILABLE
)
from homeassistant.util import slugify

from custom_components.spotcast.media_player import MediaPlayer
from custom_components.spotcast.spotify import SpotifyAccount
from custom_components.spotcast import DOMAIN

LOGGER = getLogger(__name__)


# The entity mirrors the full Spotify Connect device state, which
# requires more attributes than the pylint default.
class SpotifyDevice(  # pylint: disable=too-many-instance-attributes
    MediaPlayer,
    MediaPlayerEntity,
):
    """Representation of a device in spotify

    Attributes:
        - entity_id(str): Entity Id of the device in Home Assistant
        - device_info(DeviceInfo): the device information linked to the
            media player

    Properties:
        - unique_id(str): the unique identifier for Home Assistant
        - account(SpotifyAccount): the account the device belongs to
        - id(str): the spotify device id in spotify for the device
        - name(str): the name as reported by Spotify
        - icon(str): the icon of the device based on the state
        - state(str): the current state of the device
    """

    INTEGRATION = DOMAIN

    def __init__(
        self,
        account: SpotifyAccount,
        device_data: dict,
        identity_key: str | None = None,
    ):
        """Initialize the spotify device

        Args:
            - account(SpotifyAccount): the account the device is linked
                to.
            - device_data(dict): the information related to device
                provided by the Spotify API
            - identity_key(str, optional): the stable key to base the
                unique id, entity id and device registry entry on. When
                omitted it is derived from the device name and account,
                which is what keeps the entity stable across the Spotify
                Connect device id changing between sessions (see #580,
                #586). The DeviceManager passes an explicit key when a
                name collision requires disambiguation.
        """
        self.device_data: dict = device_data
        self._attr_extra_state_attributes = self.device_data
        self._account: SpotifyAccount = account
        self._identity_key = identity_key or self.compute_identity_key(
            device_data["name"], account.id
        )
        self._attr_unique_id = f"{self._identity_key}_spotcast_device"
        self.entity_id = self._define_entity_id()
        self.is_unavailable = False
        self.playback_state: dict = {}

        self.device_info = DeviceInfo(
            identifiers={self.registry_identifier},
            manufacturer="Spotify AB",
            model=f"Spotify Connect {self.device_data['type']}",
            name=self.name,
        )

    @staticmethod
    def compute_identity_key(name: str, account_id: str) -> str:
        """The stable identity key for a device. Based on the device
        name (which is stable) rather than the Spotify Connect device id
        (which changes between sessions for some devices)."""
        return f"{slugify(name)}_{account_id}"

    @property
    def registry_identifier(self) -> tuple[str, str]:
        """The identifier of this device's device registry entry.
        Exposed so callers never read it back out of `device_info`,
        which HA turned into a dataclass in 2026.12 (see #108)."""
        return (DOMAIN, self._identity_key)

    @property
    def account(self) -> SpotifyAccount:
        """The Spotcast account this device belongs to. A Spotify
        Connect device is signed in to a single account, so only that
        account can target this entity."""
        return self._account

    @property
    def id(self) -> str:
        """The Spotify Device id from the API"""
        return self.device_data["id"]

    @property
    def name(self):
        """The name of the device as reported by Spotify"""
        name = self.device_data["name"]
        return f"Spotcast ({self._account.name}) - {name}"

    @property
    def icon(self):
        """The icon to show in Home Assistant based on the state"""

        icon_map = {
            "Computer": "mdi:laptop",
            "Smartphone": "mdi:cellphone",
            "web_player": "mdi:web",
            "*": "mdi:speaker"
        }

        try:
            icon = icon_map[self.device_data["type"]]
        except KeyError:
            icon = icon_map["*"]

        if self.state == STATE_OFF:
            icon += "-off"

        return icon

    @property
    def state(self):
        """The current state of the player"""

        if self.is_unavailable:
            return STATE_UNAVAILABLE

        is_active = self.device_data["is_active"]

        return STATE_ON if is_active else STATE_OFF

    def _define_entity_id(self):
        """Define the entity ID from the stable identity key. The key
        embeds the raw Spotify account id, which can contain characters
        that are invalid in an entity id (the `.` and `-` in an id like
        `first.last-xx`), so the whole key is slugified (see #76)."""

        return f"media_player.{slugify(self._identity_key)}_spotcast"
