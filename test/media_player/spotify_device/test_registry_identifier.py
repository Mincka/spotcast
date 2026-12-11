"""Module to test the registry_identifier property of SpotifyDevice"""

from unittest import TestCase
from unittest.mock import MagicMock, patch

from custom_components.spotcast.media_player.spotify_player import (
    SpotifyDevice,
    SpotifyAccount,
)

TEST_MODULE = "custom_components.spotcast.media_player.spotify_player"


def build_device(identity_key: str | None = None) -> SpotifyDevice:
    account = MagicMock(spec=SpotifyAccount)
    account.id = "dummy"
    return SpotifyDevice(
        account,
        {"id": "12345", "name": "Living Room", "type": "Speaker"},
        identity_key,
    )


class TestDerivedKey(TestCase):

    def setUp(self):
        self.device = build_device()

    def test_identifier_built_from_identity_key(self):
        self.assertEqual(
            self.device.registry_identifier,
            ("spotcast", "living_room_dummy"),
        )

    @patch(f"{TEST_MODULE}.DeviceInfo")
    def test_device_info_registers_the_same_identifier(self, mock_info):
        # the device manager removes registry entries by this identifier,
        # so it must be the one the entity registers under. Checked on
        # the constructor call: reading device_info back is what #108
        # removed.
        device = build_device()
        self.assertEqual(
            mock_info.call_args.kwargs["identifiers"],
            {device.registry_identifier},
        )


class TestExplicitKey(TestCase):

    def test_explicit_identity_key_used(self):
        device = build_device("living_room_dummy_2")
        self.assertEqual(
            device.registry_identifier,
            ("spotcast", "living_room_dummy_2"),
        )
