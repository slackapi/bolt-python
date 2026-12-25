from unittest.mock import MagicMock

import pytest

from slack_bolt import BoltContext
from slack_bolt.context.assistant.thread_context_store.default_store import DefaultAssistantThreadContextStore


class TestDefaultAssistantThreadContextStore:
    def find(self, metadata):
        first_reply = {"user": "W111", "text": "Hi!", "ts": "1.1"}
        if metadata is not None:
            first_reply["metadata"] = metadata
        client = MagicMock()
        client.conversations_replies.return_value = {"messages": [{"user": "W222", "text": "Hey", "ts": "1.0"}, first_reply]}
        store = DefaultAssistantThreadContextStore(BoltContext({"client": client, "bot_user_id": "W111"}))
        return store.find(channel_id="D111", thread_ts="1.0")

    def test_find(self):
        thread_context = {"channel_id": "C222", "team_id": "T111", "enterprise_id": None}
        assert self.find({"event_type": "assistant_thread_context", "event_payload": thread_context}) == thread_context

    @pytest.mark.parametrize(
        "metadata",
        [
            None,
            {"event_type": "assistant_thread_context", "event_payload": {}},
            {"event_type": "assistant_thread_context", "event_payload": {"team_id": "T111"}},
            {"event_type": "ticket_created", "event_payload": {"ticket_id": 123}},
            {"event_type": "ticket_created", "event_payload": {"channel_id": "C333"}},
        ],
    )
    def test_find_without_thread_context(self, metadata):
        assert self.find(metadata) is None
