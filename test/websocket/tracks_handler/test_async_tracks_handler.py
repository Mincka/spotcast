"""Module to test the async_tracks_handler function"""

from unittest import IsolatedAsyncioTestCase
from unittest.mock import MagicMock, AsyncMock, patch

from custom_components.spotcast.spotify.account import SpotifyAccount
from custom_components.spotcast.websocket.tracks_handler import (
    async_tracks_handler,
    HomeAssistant,
    ActiveConnection,
)

from test.websocket.tracks_handler import TEST_MODULE


class TestBasicRequest(IsolatedAsyncioTestCase):

    @patch(f"{TEST_MODULE}.async_get_account")
    async def asyncSetUp(self, mock_account: AsyncMock):

        mock_account.return_value = MagicMock(spec=SpotifyAccount)

        self.mocks = {
            "hass": MagicMock(spec=HomeAssistant),
            "connection": MagicMock(spec=ActiveConnection),
            "account": mock_account.return_value,
        }

        self.mocks["account"].id = "12345"
        self.mocks["account"].async_get_playlist_tracks = AsyncMock(
            return_value=[
                {
                    "track": {
                        "id": "foo",
                        "name": "Foo",
                        "uri": "spotify:track:foo",
                        "album": {"uri": "spotify:album:foo"},
                        "artists": [
                            {"uri": "spotify:artist:foo"}
                        ]
                    }
                },
                {
                    "track": {
                        "id": "bar",
                        "name": "Bar",
                        "uri": "spotify:track:bar",
                        "album": {"uri": "spotify:album:bar"},
                        "artists": [
                            {"uri": "spotify:artist:bar"}
                        ]
                    }
                },
                {
                    "track": {
                        "id": "baz",
                        "name": "Baz",
                        "uri": "spotify:track:baz",
                        "album": {"uri": "spotify:album:baz"},
                        "artists": [
                            {"uri": "spotify:artist:baz"}
                        ]
                    }
                },
            ],
        )

        await async_tracks_handler(
            self.mocks["hass"],
            self.mocks["connection"],
            {"id": 1, "playlist_id": "spotify:playlist:foo"}
        )

    def test_result_properly_sent(self):
        try:
            self.mocks["connection"].send_result.assert_called_with(
                1,
                {
                    "total": 3,
                    "account": "12345",
                    "tracks": [
                        {
                            "id": "foo",
                            "name": "Foo",
                            "uri": "spotify:track:foo",
                            "album": {"uri": "spotify:album:foo"},
                            "artists": [
                                {"uri": "spotify:artist:foo"}
                            ]
                        },
                        {
                            "id": "bar",
                            "name": "Bar",
                            "uri": "spotify:track:bar",
                            "album": {"uri": "spotify:album:bar"},
                            "artists": [
                                {"uri": "spotify:artist:bar"}
                            ]
                        },
                        {
                            "id": "baz",
                            "name": "Baz",
                            "uri": "spotify:track:baz",
                            "album": {"uri": "spotify:album:baz"},
                            "artists": [
                                {"uri": "spotify:artist:baz"}
                            ]
                        },
                    ]
                }
            )
        except AssertionError:
            self.fail()


class TestUnavailableTrackSkipped(IsolatedAsyncioTestCase):
    """A null playlist entry (unavailable or removed track) is skipped"""

    @patch(f"{TEST_MODULE}.async_get_account")
    async def test_null_track_skipped(self, mock_account: AsyncMock):
        account = MagicMock(spec=SpotifyAccount)
        account.id = "12345"
        account.async_get_playlist_tracks = AsyncMock(return_value=[
            {"track": None},
            {"track": {"id": "foo", "uri": "spotify:track:foo"}},
        ])
        mock_account.return_value = account
        connection = MagicMock(spec=ActiveConnection)

        await async_tracks_handler(
            MagicMock(spec=HomeAssistant),
            connection,
            {"id": 1, "playlist_id": "spotify:playlist:foo"},
        )

        result = connection.send_result.call_args.args[1]
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["tracks"][0]["uri"], "spotify:track:foo")


class TestItemRename(IsolatedAsyncioTestCase):
    """Development Mode apps get `item` instead of `track` (#101)"""

    @patch(f"{TEST_MODULE}.async_get_account")
    async def test_item_entries_listed(self, mock_account: AsyncMock):
        account = MagicMock(spec=SpotifyAccount)
        account.id = "12345"
        account.async_get_playlist_tracks = AsyncMock(return_value=[
            {"item": {"id": "foo", "uri": "spotify:track:foo"}},
            {"item": None},
            {"item": {"id": "bar", "uri": "spotify:episode:bar"}},
        ])
        mock_account.return_value = account
        connection = MagicMock(spec=ActiveConnection)

        await async_tracks_handler(
            MagicMock(spec=HomeAssistant),
            connection,
            {"id": 1, "playlist_id": "spotify:playlist:foo"},
        )

        result = connection.send_result.call_args.args[1]
        self.assertEqual(
            [x["uri"] for x in result["tracks"]],
            ["spotify:track:foo", "spotify:episode:bar"],
        )
