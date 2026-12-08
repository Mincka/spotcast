"""Module to test the async_transfer_playback"""

from unittest import IsolatedAsyncioTestCase
from unittest.mock import MagicMock, patch, AsyncMock

from homeassistant.config_entries import ConfigEntry
from homeassistant.exceptions import ServiceValidationError

from custom_components.spotcast.services.transfer_playback import (
    async_transfer_playback,
    HomeAssistant,
    ServiceCall,
    SpotifyAccount,
)

from test.services.transfer_playback import TEST_MODULE


class TestTransferOfActivePlayback(IsolatedAsyncioTestCase):

    @patch.object(SpotifyAccount, "async_from_config_entry")
    @patch(f"{TEST_MODULE}.get_account_entry", new_callable=MagicMock)
    @patch(f"{TEST_MODULE}.async_play_media")
    async def asyncSetUp(
            self,
            mock_play: AsyncMock,
            mock_entry: MagicMock,
            mock_account: AsyncMock,
    ):
        mock_account.return_value = MagicMock(spec=SpotifyAccount)
        mock_entry.return_value = MagicMock(spec=ConfigEntry)

        self.mocks = {
            "hass": MagicMock(spec=HomeAssistant),
            "call": MagicMock(spec=ServiceCall),
            "play": mock_play,
            "account": mock_account.return_value,
            "entry": mock_entry.return_value,
        }

        self.mocks["account"].async_playback_state = AsyncMock(
            return_value={
                "device": "foo",
                "context": "bar"
            }
        )

        self.mocks["account"].async_last_playback_state = AsyncMock()
        self.mocks["account"].async_last_playback_state.return_value = {}

        self.mocks["call"].data = {
            "media_player": {
                "entity_id": [
                    "media_player.foo"
                ]
            }
        }

        await async_transfer_playback(self.mocks["hass"], self.mocks["call"])

    def test_call_data_updated(self):
        self.assertEqual(
            self.mocks["call"].data,
            {
                "media_player": {
                    "entity_id": [
                        "media_player.foo"
                    ]
                },
                "spotify_uri": None,
                "data": {}
            }

        )

    def test_play_media_was_called(self):
        try:
            self.mocks["play"].assert_called_with(
                self.mocks["hass"],
                self.mocks["call"],
            )
        except AssertionError:
            self.fail()


class TestTransferOfInactivePlayback(IsolatedAsyncioTestCase):

    @patch(f"{TEST_MODULE}.async_rebuild_playback")
    @patch.object(SpotifyAccount, "async_from_config_entry")
    @patch(f"{TEST_MODULE}.get_account_entry", new_callable=MagicMock)
    @patch(f"{TEST_MODULE}.async_play_media")
    async def asyncSetUp(
            self,
            mock_play: AsyncMock,
            mock_entry: MagicMock,
            mock_account: AsyncMock,
            mock_rebuild: AsyncMock,
    ):
        mock_account.return_value = MagicMock(spec=SpotifyAccount)
        mock_entry.return_value = MagicMock(spec=ConfigEntry)

        self.mocks = {
            "hass": MagicMock(spec=HomeAssistant),
            "call": MagicMock(spec=ServiceCall),
            "play": mock_play,
            "account": mock_account.return_value,
            "entry": mock_entry.return_value,
            "rebuild": mock_rebuild,
        }

        self.mocks["account"].async_playback_state = AsyncMock(
            return_value={}
        )
        self.mocks["account"].async_last_playback_state = AsyncMock()
        self.mocks["account"].async_last_playback_state.return_value = {
            "device": "foo",
            "context": {"uri": "bar"},
        }

        self.mocks["rebuild"].return_value = {"context": "modified"}

        self.mocks["call"].data = {
            "media_player": {
                "entity_id": [
                    "media_player.foo"
                ]
            }
        }

        await async_transfer_playback(self.mocks["hass"], self.mocks["call"])

    def test_call_data_properly_modified(self):
        self.assertEqual(self.mocks["call"].data, {"context": "modified"})

    def test_async_play_media_called(self):
        try:
            self.mocks["play"].assert_called()
        except AssertionError:
            self.fail()


class TestTransferOfMissingPlayback(IsolatedAsyncioTestCase):

    @patch(f"{TEST_MODULE}.async_rebuild_playback")
    @patch.object(SpotifyAccount, "async_from_config_entry")
    @patch(f"{TEST_MODULE}.get_account_entry", new_callable=MagicMock)
    @patch(f"{TEST_MODULE}.async_play_media")
    async def asyncSetUp(
            self,
            mock_play: AsyncMock,
            mock_entry: MagicMock,
            mock_account: AsyncMock,
            mock_rebuild: AsyncMock,
    ):
        mock_account.return_value = MagicMock(spec=SpotifyAccount)
        mock_entry.return_value = MagicMock(spec=ConfigEntry)

        self.mocks = {
            "hass": MagicMock(spec=HomeAssistant),
            "call": MagicMock(spec=ServiceCall),
            "play": mock_play,
            "account": mock_account.return_value,
            "entry": mock_entry.return_value,
            "rebuild": mock_rebuild,
        }

        self.mocks["account"].async_playback_state = AsyncMock(
            return_value={}
        )
        self.mocks["account"].async_last_playback_state = AsyncMock()
        self.mocks["account"].async_last_playback_state.return_value = {}

        self.mocks["rebuild"].return_value = {"context": "modified"}
        self.mocks["account"].liked_songs_uri = "spotify:user:foo:collection"

        self.mocks["call"].data = {
            "media_player": {
                "entity_id": [
                    "media_player.foo"
                ]
            }
        }

        await async_transfer_playback(
            self.mocks["hass"],
            self.mocks["call"],
        )

    def test_play_media_called_with_liked_songs_uri(self):
        self.assertEqual(
            self.mocks["call"].data,
            {
                "media_player": {
                    "entity_id": [
                        "media_player.foo"
                    ]
                },
                "spotify_uri": "spotify:user:foo:collection",
                "data": {}
            },
        )


class TestFallbackWithoutContext(IsolatedAsyncioTestCase):
    """No playback now: a stored item without context is rebuilt, and
    liked songs are only the fallback when nothing playable is known"""

    @patch(f"{TEST_MODULE}.async_rebuild_playback")
    @patch.object(SpotifyAccount, "async_from_config_entry")
    @patch(f"{TEST_MODULE}.get_account_entry", new_callable=MagicMock)
    @patch(f"{TEST_MODULE}.async_play_media")
    async def _transfer(
            self,
            last_state: dict,
            mock_play: AsyncMock,
            mock_entry: MagicMock,
            mock_account: AsyncMock,
            mock_rebuild: AsyncMock,
    ):
        account = MagicMock(spec=SpotifyAccount)
        account.liked_songs_uri = "spotify:user:foo:collection"
        account.async_playback_state = AsyncMock(return_value={})
        account.async_last_playback_state = AsyncMock(
            return_value=last_state
        )
        mock_account.return_value = account
        mock_entry.return_value = MagicMock(spec=ConfigEntry)
        mock_rebuild.return_value = {"rebuilt": True}

        call = MagicMock(spec=ServiceCall)
        call.data = {"media_player": {"entity_id": ["media_player.foo"]}}

        await async_transfer_playback(MagicMock(spec=HomeAssistant), call)
        mock_play.assert_called_once()

        return call.data

    async def test_track_without_context_is_rebuilt(self):
        data = await self._transfer({
            "context": None,
            "item": {"uri": "spotify:track:bar"},
        })

        self.assertEqual(data, {"rebuilt": True})

    async def test_episode_without_context_is_rebuilt(self):
        data = await self._transfer({
            "context": None,
            "item": {"uri": "spotify:episode:bar"},
        })

        self.assertEqual(data, {"rebuilt": True})

    async def test_nothing_known_plays_liked_songs(self):
        data = await self._transfer({})

        self.assertEqual(data["spotify_uri"], "spotify:user:foo:collection")

    async def test_ad_plays_liked_songs(self):
        data = await self._transfer({"context": None, "item": None})

        self.assertEqual(data["spotify_uri"], "spotify:user:foo:collection")

    async def test_local_file_plays_liked_songs(self):
        data = await self._transfer({
            "context": None,
            "item": {"uri": "spotify:local:artist:album:title:180"},
        })

        self.assertEqual(data["spotify_uri"], "spotify:user:foo:collection")
