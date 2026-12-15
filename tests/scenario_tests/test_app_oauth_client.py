from slack_sdk import WebClient
from slack_sdk.oauth.installation_store import FileInstallationStore
from slack_sdk.oauth.state_store import FileOAuthStateStore

from slack_bolt import App
from slack_bolt.oauth import OAuthFlow
from slack_bolt.oauth.oauth_settings import OAuthSettings
from tests.utils import remove_os_env_temporarily, restore_os_env


class TestAppOAuthClient:
    signing_secret = "secret"

    def setup_method(self):
        self.old_os_env = remove_os_env_temporarily()

    def teardown_method(self):
        restore_os_env(self.old_os_env)

    def test_oauth_settings_token_rotator_uses_app_client(self, tmp_path):
        client = WebClient(base_url="http://localhost:8888/api/")
        app = App(
            signing_secret=self.signing_secret,
            client=client,
            oauth_settings=OAuthSettings(
                client_id="111.222",
                client_secret="secret",
                installation_store=FileInstallationStore(base_dir=str(tmp_path / "installations")),
                state_store=FileOAuthStateStore(expiration_seconds=120, base_dir=str(tmp_path / "states")),
            ),
        )
        assert app.oauth_flow.client is client
        assert app._authorize.token_rotator.client is client

    def test_oauth_flow_sqlite3_uses_app_client(self, tmp_path):
        client = WebClient(base_url="http://localhost:8888/api/")
        app = App(
            signing_secret=self.signing_secret,
            client=client,
            oauth_flow=OAuthFlow.sqlite3(
                database=str(tmp_path / "bolt.db"),
                client_id="111.222",
                client_secret="secret",
            ),
        )
        assert app.oauth_flow.client is client
        assert app._authorize.token_rotator.client is client

    def test_oauth_flow_sqlite3_without_app_has_client(self, tmp_path):
        flow = OAuthFlow.sqlite3(
            database=str(tmp_path / "bolt.db"),
            client_id="111.222",
            client_secret="secret",
        )
        assert flow.client is not None
