"""Module to test the _update_from_coordinator function"""

from unittest import TestCase
from unittest.mock import MagicMock

from custom_components.spotcast.coordinator import SpotcastCoordinator
from custom_components.spotcast.spotify import SpotifyAccount
from custom_components.spotcast.sensor.spotify_followers_sensor import (
    SpotifyFollowersSensor,
)


class TestSuccessfulUpdate(TestCase):

    def setUp(self):

        self.coordinator = MagicMock(spec=SpotcastCoordinator)
        self.coordinator.account = MagicMock(spec=SpotifyAccount)
        self.coordinator.account.name = "Dummy Account"
        self.coordinator.data = {
            "profile": {
                "followers": {
                    "total": 2
                }
            }
        }

        self.sensor = SpotifyFollowersSensor(self.coordinator)
        self.sensor._update_from_coordinator()

    def test_attribute_state_was_set_to_follower_count(self):
        self.assertEqual(self.sensor.state, 2)


class TestFollowersNotReturned(TestCase):
    """Development Mode apps no longer get `followers` (Feb 2026)"""

    def test_state_unknown(self):
        coordinator = MagicMock(spec=SpotcastCoordinator)
        coordinator.account = MagicMock(spec=SpotifyAccount)
        coordinator.account.name = "Dummy Account"
        coordinator.data = {"profile": {"id": "dummy_id"}}

        sensor = SpotifyFollowersSensor(coordinator)
        sensor._update_from_coordinator()

        self.assertIsNone(sensor.state)
