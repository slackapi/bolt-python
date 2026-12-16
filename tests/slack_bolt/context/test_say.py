import pytest
from slack_sdk import WebClient
from slack_sdk.web import SlackResponse

from slack_bolt import Say
from tests.mock_web_api_server import cleanup_mock_web_api_server, setup_mock_web_api_server


class TestSay:
    def setup_method(self):
        setup_mock_web_api_server(self)
        valid_token = "xoxb-valid"
        mock_api_server_base_url = "http://localhost:8888"
        self.web_client = WebClient(token=valid_token, base_url=mock_api_server_base_url)

    def teardown_method(self):
        cleanup_mock_web_api_server(self)

    def test_say(self):
        say = Say(client=self.web_client, channel="C111")
        response: SlackResponse = say(text="Hi there!")
        assert response.status_code == 200

    def test_say_markdown_text(self):
        say = Say(client=self.web_client, channel="C111")
        response: SlackResponse = say(markdown_text="**Greetings!**")
        assert response.status_code == 200

    def test_say_unfurl_options(self):
        say = Say(client=self.web_client, channel="C111")
        response: SlackResponse = say(text="Hi there!", unfurl_media=True, unfurl_links=True)
        assert response.status_code == 200

    def test_say_reply_in_thread(self):
        say = Say(client=self.web_client, channel="C111")
        response: SlackResponse = say(text="Hi there!", thread_ts="111.222", reply_broadcast=True)
        assert response.status_code == 200

    def test_say_dict(self):
        say = Say(client=self.web_client, channel="C111")
        response: SlackResponse = say({"text": "Hi!"})
        assert response.status_code == 200

    def test_say_dict_channel(self):
        say = Say(client=self.web_client, channel="C111")
        response: SlackResponse = say({"text": "Hi!", "channel": "C111"})
        assert response.status_code == 200

    def test_say_dict_metadata(self, monkeypatch):
        calls = []
        monkeypatch.setattr(self.web_client, "chat_postMessage", lambda **kwargs: calls.append(kwargs))
        default_metadata = {"event_type": "default", "event_payload": {}}
        metadata = {"event_type": "explicit", "event_payload": {}}
        in_dict = {"event_type": "in_dict", "event_payload": {}}

        say = Say(client=self.web_client, channel="C111", metadata=default_metadata)
        say({"text": "Hi!"}, metadata=metadata)
        say({"text": "Hi!"})
        say({"text": "Hi!", "metadata": in_dict}, metadata=metadata)
        assert [c["metadata"] for c in calls] == [metadata, default_metadata, in_dict]

        calls.clear()
        say = Say(client=self.web_client, channel="C111", build_metadata=lambda: default_metadata)
        say({"text": "Hi!"}, metadata=metadata)
        say({"text": "Hi!"})
        assert [c["metadata"] for c in calls] == [metadata, default_metadata]

    def test_say_invalid(self):
        say = Say(client=self.web_client, channel="C111")
        with pytest.raises(ValueError):
            say([])

    def test_say_shared_dict_as_arg(self):
        # this shared dict object must not be modified by say method
        shared_template_dict = {"text": "Hi there!"}
        say = Say(client=self.web_client, channel="C111")
        response: SlackResponse = say(shared_template_dict)
        assert response.status_code == 200
        assert shared_template_dict.get("channel") is None

        say = Say(client=self.web_client, channel="C222")
        response: SlackResponse = say(shared_template_dict)
        assert response.status_code == 200
        assert shared_template_dict.get("channel") is None
