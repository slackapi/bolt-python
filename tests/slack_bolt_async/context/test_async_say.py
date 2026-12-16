import pytest
from slack_sdk.web.async_client import AsyncWebClient
from slack_sdk.web.async_slack_response import AsyncSlackResponse

from slack_bolt.context.say.async_say import AsyncSay
from tests.mock_web_api_server import cleanup_mock_web_api_server_async, setup_mock_web_api_server_async
from tests.utils import remove_os_env_temporarily, restore_os_env


class TestAsyncSay:
    @pytest.fixture(scope="function", autouse=True)
    def setup_teardown(self):
        old_os_env = remove_os_env_temporarily()
        setup_mock_web_api_server_async(self)
        valid_token = "xoxb-valid"
        mock_api_server_base_url = "http://localhost:8888"
        try:
            self.web_client = AsyncWebClient(token=valid_token, base_url=mock_api_server_base_url)
            yield  # run the test here
        finally:
            cleanup_mock_web_api_server_async(self)
            restore_os_env(old_os_env)

    @pytest.mark.asyncio
    async def test_say(self):
        say = AsyncSay(client=self.web_client, channel="C111")
        response: AsyncSlackResponse = await say(text="Hi there!")
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_say_markdown_text(self):
        say = AsyncSay(client=self.web_client, channel="C111")
        response: AsyncSlackResponse = await say(markdown_text="**Greetings!**")
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_say_unfurl_options(self):
        say = AsyncSay(client=self.web_client, channel="C111")
        response: AsyncSlackResponse = await say(text="Hi there!", unfurl_links=True, unfurl_media=True)
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_say_reply_in_thread(self):
        say = AsyncSay(client=self.web_client, channel="C111")
        response: AsyncSlackResponse = await say(text="Hi there!", thread_ts="111.222", reply_broadcast=True)
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_say_dict(self):
        say = AsyncSay(client=self.web_client, channel="C111")
        response: AsyncSlackResponse = await say({"text": "Hi!"})
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_say_dict_channel(self):
        say = AsyncSay(client=self.web_client, channel="C111")
        response: AsyncSlackResponse = await say({"text": "Hi!", "channel": "C111"})
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_say_dict_metadata(self, monkeypatch):
        calls = []

        async def chat_postMessage(**kwargs):
            calls.append(kwargs)

        monkeypatch.setattr(self.web_client, "chat_postMessage", chat_postMessage)
        default_metadata = {"event_type": "default", "event_payload": {}}
        metadata = {"event_type": "explicit", "event_payload": {}}
        in_dict = {"event_type": "in_dict", "event_payload": {}}

        say = AsyncSay(client=self.web_client, channel="C111")
        await say({"text": "Hi!"}, metadata=metadata)
        await say({"text": "Hi!"})
        await say({"text": "Hi!", "metadata": in_dict}, metadata=metadata)
        assert [c["metadata"] for c in calls] == [metadata, None, in_dict]

        async def build_metadata():
            return default_metadata

        calls.clear()
        say = AsyncSay(client=self.web_client, channel="C111", build_metadata=build_metadata)
        await say({"text": "Hi!"}, metadata=metadata)
        await say({"text": "Hi!"})
        assert [c["metadata"] for c in calls] == [metadata, default_metadata]

    @pytest.mark.asyncio
    async def test_say_invalid(self):
        say = AsyncSay(client=self.web_client, channel="C111")
        with pytest.raises(ValueError):
            await say([])

    @pytest.mark.asyncio
    async def test_say_shared_dict_as_arg(self):
        # this shared dict object must not be modified by say method
        shared_template_dict = {"text": "Hi there!"}
        say = AsyncSay(client=self.web_client, channel="C111")
        response: AsyncSlackResponse = await say(shared_template_dict)
        assert response.status_code == 200
        assert shared_template_dict.get("channel") is None

        say = AsyncSay(client=self.web_client, channel="C222")
        response: AsyncSlackResponse = await say(shared_template_dict)
        assert response.status_code == 200
        assert shared_template_dict.get("channel") is None
