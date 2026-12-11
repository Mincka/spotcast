"""Module to test the remove_device function"""

from unittest import TestCase
from unittest.mock import MagicMock, patch

from homeassistant.helpers.device_registry import DeviceRegistry, DeviceEntry
from homeassistant.core import HomeAssistant

from custom_components.spotcast.media_player.device_manager import (
    DeviceManager,
    SpotifyAccount,
    AddEntitiesCallback
)


from test.media_player.device_manager import TEST_MODULE

# deprecated in HA 2026.12, must not be used (see #108)
DEPRECATED = AssertionError("deprecated async_get_device used")


class TestDeviceFound(TestCase):

    @patch(f"{TEST_MODULE}.async_get_dr")
    def setUp(self, mock_registry: MagicMock):

        self.mocks = {
            "account": MagicMock(spec=SpotifyAccount),
            "callback": MagicMock(spec=AddEntitiesCallback),
            "registry": mock_registry.return_value,
            "device": MagicMock(spec=DeviceEntry),
        }

        self.mocks["device"].id = "foo"
        self.mocks["account"].hass = MagicMock(spec=HomeAssistant)
        self.mocks["account"].entry_id = "entry"

        self.mocks["registry"].async_get_device_by_identifier\
            .return_value = self.mocks["device"]
        self.mocks["registry"].async_get_device.side_effect = DEPRECATED

        self.manager = DeviceManager(
            self.mocks["account"],
            self.mocks["callback"],
        )

        self.manager.remove_device(("spotcast", "1234"))

    def test_device_looked_up_within_the_config_entry(self):
        try:
            self.mocks["registry"].async_get_device_by_identifier\
                .assert_called_once_with(("spotcast", "1234"), "entry")
        except AssertionError:
            self.fail()

    def test_get_device_properly_called(self):
        try:
            self.mocks["registry"].async_remove_device.assert_called_with(
                "foo"
            )
        except AssertionError:
            self.fail()


class TestDeviceNotFound(TestCase):

    @patch(f"{TEST_MODULE}.async_get_dr")
    def test_error_raised(self, mock_registry: MagicMock):

        self.mocks = {
            "account": MagicMock(spec=SpotifyAccount),
            "callback": MagicMock(spec=AddEntitiesCallback),
            "registry": mock_registry.return_value,
            "device": MagicMock(spec=DeviceEntry),
        }

        self.mocks["device"].id = "foo"
        self.mocks["account"].hass = MagicMock(spec=HomeAssistant)
        self.mocks["account"].entry_id = "entry"

        self.mocks["registry"].async_get_device_by_identifier\
            .return_value = None
        self.mocks["registry"].async_get_device.side_effect = DEPRECATED

        self.manager = DeviceManager(
            self.mocks["account"],
            self.mocks["callback"],
        )

        with self.assertRaises(KeyError):
            self.manager.remove_device(("spotcast", "1234"))
