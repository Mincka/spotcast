"""Module to test the reconfigure flow (issue #104)"""

from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch, MagicMock, AsyncMock, PropertyMock

from homeassistant.config_entries import SOURCE_RECONFIGURE
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import AbortFlow

from custom_components.spotcast.config_flow_classes.config_flow_handler \
    import (
        SpotcastFlowHandler,
        Spotify,
    )

from test.config_flow_classes.config_flow_handler import TEST_MODULE


def build_handler(hass: MagicMock) -> SpotcastFlowHandler:
    """A handler past both authorizations of a reconfigure flow."""
    handler = SpotcastFlowHandler()
    handler.hass = hass
    handler.data = {
        "name": "",
        "version": handler.version,
        "external_api": {
            "auth_implementation": "spotcast_abc",
            "token": {"access_token": "foo"},
        },
        "desktop_api": {"token": {"access_token": "bar"}},
    }
    hass.async_add_executor_job = AsyncMock()
    hass.async_add_executor_job.return_value = {
        "id": "dummy_id",
        "display_name": "Dummy",
    }
    return handler


class TestStepReconfigure(IsolatedAsyncioTestCase):
    """The step must not read the entry data the way the Spotify
    integration does: spotcast entries have no top-level
    `auth_implementation`, which raised a KeyError (500)."""

    @patch.object(SpotcastFlowHandler, "_get_reconfigure_entry")
    @patch.object(SpotcastFlowHandler, "async_step_pick_implementation")
    async def test_picks_implementation_without_reading_entry(
        self,
        mock_pick: AsyncMock,
        mock_entry: MagicMock,
    ):
        mock_entry.return_value.data = {"external_api": {}}
        handler = SpotcastFlowHandler()

        result = await handler.async_step_reconfigure()

        mock_pick.assert_called_once_with()
        self.assertIs(result, mock_pick.return_value)

    def test_spotify_step_overridden(self):
        self.assertIn("async_step_reconfigure", vars(SpotcastFlowHandler))


class TestSuccessfulReconfigure(IsolatedAsyncioTestCase):

    @patch.object(
        SpotcastFlowHandler, "_get_reconfigure_entry", new_callable=MagicMock
    )
    @patch.object(
        SpotcastFlowHandler,
        "async_update_reload_and_abort",
        new_callable=MagicMock,
    )
    @patch.object(SpotcastFlowHandler, "source", new_callable=PropertyMock)
    @patch.object(SpotcastFlowHandler, "async_set_unique_id")
    @patch.object(
        SpotcastFlowHandler,
        "_abort_if_unique_id_mismatch",
        new_callable=MagicMock,
    )
    @patch(f"{TEST_MODULE}.Spotify", new_callable=MagicMock)
    async def asyncSetUp(
        self,
        mock_spotify: MagicMock,
        mock_mismatch: MagicMock,
        _mock_set_id: AsyncMock,
        mock_source: PropertyMock,
        mock_update: MagicMock,
        mock_entry: MagicMock,
    ):
        mock_spotify.return_value = MagicMock(spec=Spotify)
        mock_source.return_value = SOURCE_RECONFIGURE

        self.mocks = {
            "mismatch": mock_mismatch,
            "update": mock_update,
            "entry": mock_entry,
        }
        self.handler = build_handler(MagicMock(spec=HomeAssistant))

        self.result = await self.handler.async_oauth_create_entry({})

    def test_mismatch_checked_with_reconfigure_reason(self):
        self.mocks["mismatch"].assert_called_once_with(
            reason="reconfigure_account_mismatch"
        )

    def test_reconfigured_entry_updated(self):
        self.mocks["update"].assert_called_once_with(
            self.mocks["entry"].return_value,
            title="Dummy",
            data=self.handler.data,
        )

    def test_result_returned(self):
        self.assertIs(self.result, self.mocks["update"].return_value)


class TestReconfigureOtherAccount(IsolatedAsyncioTestCase):

    @patch.object(SpotcastFlowHandler, "_get_reconfigure_entry")
    @patch.object(SpotcastFlowHandler, "source", new_callable=PropertyMock)
    @patch(f"{TEST_MODULE}.Spotify", new_callable=MagicMock)
    async def test_aborts(
        self,
        _mock_spotify: MagicMock,
        mock_source: PropertyMock,
        mock_entry: MagicMock,
    ):
        mock_source.return_value = SOURCE_RECONFIGURE
        mock_entry.return_value.unique_id = "another_account"
        handler = build_handler(MagicMock(spec=HomeAssistant))
        handler.context = {"source": SOURCE_RECONFIGURE}

        with self.assertRaises(AbortFlow) as ctx:
            await handler.async_oauth_create_entry({})

        self.assertEqual(ctx.exception.reason, "reconfigure_account_mismatch")


class TestNullDisplayName(IsolatedAsyncioTestCase):
    """`display_name` can be present and null: the title must fall back
    to the account id."""

    @patch.object(
        SpotcastFlowHandler, "async_create_entry", new_callable=MagicMock
    )
    @patch.object(SpotcastFlowHandler, "async_set_unique_id")
    @patch(f"{TEST_MODULE}.Spotify", new_callable=MagicMock)
    async def test_title_is_account_id(
        self,
        _mock_spotify: MagicMock,
        _mock_set_id: AsyncMock,
        mock_create: MagicMock,
    ):
        hass = MagicMock(spec=HomeAssistant)
        hass.config_entries.async_entries.return_value = []
        handler = build_handler(hass)
        hass.async_add_executor_job.return_value = {
            "id": "dummy_id",
            "display_name": None,
        }
        handler.context = {"source": "user"}

        await handler.async_oauth_create_entry({})

        self.assertEqual(mock_create.call_args.kwargs["title"], "dummy_id")
