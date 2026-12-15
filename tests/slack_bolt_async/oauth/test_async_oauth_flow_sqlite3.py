import pytest
from slack_sdk.web.async_client import AsyncWebClient

from slack_bolt import BoltResponse
from slack_bolt.oauth.async_callback_options import (
    AsyncFailureArgs,
    AsyncSuccessArgs,
    AsyncCallbackOptions,
)
from slack_bolt.oauth.async_oauth_flow import AsyncOAuthFlow
from slack_bolt.request.async_request import AsyncBoltRequest
from tests.mock_web_api_server import (
    cleanup_mock_web_api_server_async,
    setup_mock_web_api_server_async,
)


class TestAsyncOAuthFlowSQLite3:
    @pytest.fixture(scope="function", autouse=True)
    def setup_teardown(self):
        setup_mock_web_api_server_async(self)
        try:
            yield  # run the test here
        finally:
            cleanup_mock_web_api_server_async(self)

    def next(self):
        pass

    @pytest.mark.asyncio
    async def test_instantiation(self, tmp_path):
        oauth_flow = AsyncOAuthFlow.sqlite3(
            database=str(tmp_path / "test_db"),
            client_id="111.222",
            client_secret="xxx",
            scopes=["chat:write", "commands"],
        )
        assert oauth_flow is not None
        assert oauth_flow.logger is not None
        assert oauth_flow.client is not None

    @pytest.mark.asyncio
    async def test_instantiation_token_rotation_expiration_minutes(self, tmp_path):
        oauth_flow = AsyncOAuthFlow.sqlite3(
            database=str(tmp_path / "test_db"),
            client_id="111.222",
            client_secret="xxx",
            scopes=["chat:write", "commands"],
            token_rotation_expiration_minutes=30,
        )
        assert oauth_flow.settings.token_rotation_expiration_minutes == 30
        assert oauth_flow.settings.authorize.token_rotation_expiration_minutes == 30

    @pytest.mark.asyncio
    async def test_handle_installation(self, tmp_path):
        oauth_flow = AsyncOAuthFlow.sqlite3(
            database=str(tmp_path / "test_db"),
            client_id="111.222",
            client_secret="xxx",
            scopes=["chat:write", "commands"],
        )
        req = AsyncBoltRequest(body="")
        resp = await oauth_flow.handle_installation(req)
        assert resp.status == 200
        assert resp.headers.get("content-type") == ["text/html; charset=utf-8"]
        assert "https://slack.com/oauth/v2/authorize?state=" in resp.body

    @pytest.mark.asyncio
    async def test_handle_callback(self, tmp_path):
        oauth_flow = AsyncOAuthFlow.sqlite3(
            database=str(tmp_path / "test_db"),
            client=AsyncWebClient(base_url=self.mock_api_server_base_url),
            client_id="111.222",
            client_secret="xxx",
            scopes=["chat:write", "commands"],
            success_url="https://www.example.com/completion",
            failure_url="https://www.example.com/failure",
        )
        state = await oauth_flow.issue_new_state(None)
        req = AsyncBoltRequest(
            body="",
            query=f"code=foo&state={state}",
            headers={"cookie": [f"{oauth_flow.settings.state_cookie_name}={state}"]},
        )
        resp = await oauth_flow.handle_callback(req)
        assert resp.status == 200
        assert "https://www.example.com/completion" in resp.body

    @pytest.mark.asyncio
    async def test_handle_callback_invalid_state(self, tmp_path):
        oauth_flow = AsyncOAuthFlow.sqlite3(
            database=str(tmp_path / "test_db"),
            client_id="111.222",
            client_secret="xxx",
            scopes=["chat:write", "commands"],
        )
        state = await oauth_flow.issue_new_state(None)
        req = AsyncBoltRequest(
            body="",
            query=f"code=foo&state=invalid",
            headers={"cookie": [f"{oauth_flow.settings.state_cookie_name}={state}"]},
        )
        resp = await oauth_flow.handle_callback(req)
        assert resp.status == 400

    @pytest.mark.asyncio
    async def test_handle_callback_using_options(self, tmp_path):
        async def success(args: AsyncSuccessArgs) -> BoltResponse:
            assert args.request is not None
            return BoltResponse(status=200, body="customized")

        async def failure(args: AsyncFailureArgs) -> BoltResponse:
            assert args.request is not None
            assert args.reason is not None
            return BoltResponse(status=502, body="customized")

        oauth_flow = AsyncOAuthFlow.sqlite3(
            client=AsyncWebClient(base_url=self.mock_api_server_base_url),
            database=str(tmp_path / "test_db"),
            client_id="111.222",
            client_secret="xxx",
            scopes=["chat:write", "commands"],
            callback_options=AsyncCallbackOptions(
                success=success,
                failure=failure,
            ),
        )
        state = await oauth_flow.issue_new_state(None)
        req = AsyncBoltRequest(
            body="",
            query=f"code=foo&state={state}",
            headers={"cookie": [f"{oauth_flow.settings.state_cookie_name}={state}"]},
        )
        resp = await oauth_flow.handle_callback(req)
        assert resp.status == 200
        assert resp.body == "customized"

        req = AsyncBoltRequest(
            body="",
            query=f"code=foo&state=invalid",
            headers={"cookie": [f"{oauth_flow.settings.state_cookie_name}={state}"]},
        )
        resp = await oauth_flow.handle_callback(req)
        assert resp.status == 502
        assert resp.body == "customized"
