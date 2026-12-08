"""Runs every consumer of the Spotify profile against the profile shape
Spotify returns to Development Mode apps since February 2026.

`/me` no longer carries `country`, `email`, `explicit_content`,
`followers` and `product`, and `display_name` can be null. Issue #104:
`device_info` still read `product` with a subscript and every sensor
and binary sensor failed to build. The per-entity tests mock the
account, so `device_info` never ran there; this module uses a real
SpotifyAccount and builds the entities the platforms register.
"""

from time import time
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import MagicMock, patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType

from custom_components.spotcast.binary_sensor import BINARY_SENSORS
from custom_components.spotcast.coordinator import SpotcastCoordinator
from custom_components.spotcast.sensor import SENSORS
from custom_components.spotcast.sensor.spotify_followers_sensor import (
    SpotifyFollowersSensor,
)
from custom_components.spotcast.sensor.spotify_product_sensor import (
    SpotifyProductSensor,
)
from custom_components.spotcast.sensor.spotify_profile_sensor import (
    SpotifyProfileSensor,
)
from custom_components.spotcast.sensor.spotify_account_type_sensor import (
    SpotifyAccountTypeSensor,
)
from custom_components.spotcast.sessions import PublicSession, DesktopSession
from custom_components.spotcast.spotify import SpotifyAccount
from custom_components.spotcast.system_health import system_health_info

# A `/me` response for a Development Mode app after February 2026
FEBRUARY_2026_PROFILE = {
    "display_name": "Dummy Account",
    "external_urls": {
        "spotify": "https://open.spotify.com/user/dummyaccount"
    },
    "href": "https://api.spotify.com/v1/users/dummyaccount",
    "id": "dummyaccount",
    "images": [
        {"url": "https://dummy-image.com", "height": 300, "width": 300},
    ],
    "type": "user",
    "uri": "spotify:user:dummyaccount",
}

REMOVED_FIELDS = ("country", "email", "explicit_content", "followers", "product")


@patch("custom_components.spotcast.spotify.account.Store", new=MagicMock())
@patch("custom_components.spotcast.spotify.account.Spotify", new=MagicMock())
def build_account(profile: dict) -> SpotifyAccount:
    """Builds a real account whose cached profile is `profile`."""
    public_session = MagicMock(spec=PublicSession)
    public_session.token = {"access_token": "12345", "expires_at": 12345.6}

    account = SpotifyAccount(
        entry_id="12345",
        hass=MagicMock(spec=HomeAssistant),
        public_session=public_session,
        private_session=MagicMock(spec=DesktopSession),
        is_default=True,
    )
    account._datasets["profile"].expires_at = time() + 999
    account._datasets["profile"]._data = dict(profile)

    return account


def build_coordinator(account: SpotifyAccount) -> MagicMock:
    """Builds a coordinator serving the account's profile."""
    coordinator = MagicMock(spec=SpotcastCoordinator)
    coordinator.account = account
    coordinator.data = {"profile": dict(account.profile)}
    return coordinator


class TestFixtureShape(TestCase):

    def test_fixture_has_none_of_the_removed_fields(self):
        for field in REMOVED_FIELDS:
            self.assertNotIn(field, FEBRUARY_2026_PROFILE)


class TestAccountProperties(TestCase):

    def setUp(self):
        self.account = build_account(FEBRUARY_2026_PROFILE)

    def test_removed_fields_read_as_none(self):
        self.assertIsNone(self.account.product)
        self.assertIsNone(self.account.country)

    def test_device_info_model_falls_back(self):
        device_info = self.account.device_info

        self.assertEqual(device_info["model"], "Spotify")
        self.assertEqual(device_info["name"], "Spotcast Dummy Account")
        self.assertEqual(device_info["entry_type"], DeviceEntryType.SERVICE)

    def test_device_info_keeps_product_when_returned(self):
        account = build_account(FEBRUARY_2026_PROFILE | {"product": "premium"})
        self.assertEqual(account.device_info["model"], "Spotify premium")

    def test_null_display_name_falls_back_to_id(self):
        account = build_account(
            FEBRUARY_2026_PROFILE | {"display_name": None}
        )
        self.assertEqual(account.name, "dummyaccount")
        self.assertEqual(account.device_info["name"], "Spotcast dummyaccount")


class TestEntitiesBuild(TestCase):
    """Every entity the sensor and binary_sensor platforms register
    must build, since the constructor reads the device info."""

    def test_every_entity_builds(self):
        coordinator = build_coordinator(build_account(FEBRUARY_2026_PROFILE))

        for entity_class in (*SENSORS, *BINARY_SENSORS):
            with self.subTest(entity=entity_class.__name__):
                entity = entity_class(coordinator)
                self.assertEqual(entity.device_info["model"], "Spotify")


class TestProfileSensorsUpdate(TestCase):

    def setUp(self):
        self.coordinator = build_coordinator(
            build_account(FEBRUARY_2026_PROFILE)
        )

    def _update(self, entity_class):
        entity = entity_class(self.coordinator)
        entity._update_from_coordinator()
        return entity

    def test_product_unknown(self):
        self.assertIsNone(self._update(SpotifyProductSensor).state)

    def test_followers_unknown(self):
        self.assertIsNone(self._update(SpotifyFollowersSensor).state)

    def test_account_type_reported(self):
        self.assertEqual(self._update(SpotifyAccountTypeSensor).state, "user")

    def test_profile_keeps_remaining_attributes(self):
        attributes = self._update(SpotifyProfileSensor).extra_state_attributes

        self.assertEqual(attributes["id"], "dummyaccount")
        self.assertEqual(attributes["display_name"], "Dummy Account")
        self.assertNotIn("followers_count", attributes)


class TestSystemHealth(IsolatedAsyncioTestCase):

    @patch("custom_components.spotcast.system_health.async_check_can_reach_url")
    async def test_product_reported_as_none(self, _):
        account = build_account(FEBRUARY_2026_PROFILE)
        hass = MagicMock(spec=HomeAssistant)
        hass.data = {"spotcast": {"12345": {"account": account}}}

        result = await system_health_info(hass)

        self.assertIsNone(result["Account 1 Product"])
