import pytest
from slack_sdk.web.async_client import AsyncWebClient
from slack_sdk.oauth.installation_store import FileInstallationStore
from slack_sdk.oauth.state_store import FileOAuthStateStore

from slack_bolt.app.async_app import AsyncApp
from slack_bolt.oauth.async_oauth_flow import AsyncOAuthFlow
from slack_bolt.oauth.async_oauth_settings import AsyncOAuthSettings
from tests.utils import remove_os_env_temporarily, restore_os_env


class TestAsyncAppOAuthClient:
    signing_secret = "secret"

    @pytest.fixture(scope="function", autouse=True)
    def setup_teardown(self):
        old_os_env = remove_os_env_temporarily()
        try:
            yield
        finally:
            restore_os_env(old_os_env)

    @pytest.mark.asyncio
    async def test_oauth_settings_token_rotator_uses_app_client(self, tmp_path):
        client = AsyncWebClient(base_url="http://localhost:8888/api/")
        app = AsyncApp(
            signing_secret=self.signing_secret,
            client=client,
            oauth_settings=AsyncOAuthSettings(
                client_id="111.222",
                client_secret="secret",
                installation_store=FileInstallationStore(base_dir=str(tmp_path / "installations")),
                state_store=FileOAuthStateStore(expiration_seconds=120, base_dir=str(tmp_path / "states")),
            ),
        )
        assert app.oauth_flow.client is client
        assert app._async_authorize.token_rotator.client is client

    @pytest.mark.asyncio
    async def test_oauth_flow_sqlite3_uses_app_client(self, tmp_path):
        client = AsyncWebClient(base_url="http://localhost:8888/api/")
        app = AsyncApp(
            signing_secret=self.signing_secret,
            client=client,
            oauth_flow=AsyncOAuthFlow.sqlite3(
                database=str(tmp_path / "bolt.db"),
                client_id="111.222",
                client_secret="secret",
            ),
        )
        assert app.oauth_flow.client is client
        assert app._async_authorize.token_rotator.client is client

    @pytest.mark.asyncio
    async def test_oauth_flow_sqlite3_without_app_has_client(self, tmp_path):
        flow = AsyncOAuthFlow.sqlite3(
            database=str(tmp_path / "bolt.db"),
            client_id="111.222",
            client_secret="secret",
        )
        assert flow.client is not None
