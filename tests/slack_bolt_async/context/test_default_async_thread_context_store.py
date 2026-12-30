from unittest.mock import MagicMock

import pytest

from slack_bolt.context.assistant.thread_context_store.default_async_store import DefaultAsyncAssistantThreadContextStore
from slack_bolt.context.async_context import AsyncBoltContext


class TestDefaultAsyncAssistantThreadContextStore:
    async def find(self, metadata):
        first_reply = {"user": "W111", "text": "Hi!", "ts": "1.1"}
        if metadata is not None:
            first_reply["metadata"] = metadata

        async def conversations_replies(**kwargs):
            return {"messages": [{"user": "W222", "text": "Hey", "ts": "1.0"}, first_reply]}

        client = MagicMock(conversations_replies=conversations_replies)
        store = DefaultAsyncAssistantThreadContextStore(AsyncBoltContext({"client": client, "bot_user_id": "W111"}))
        return await store.find(channel_id="D111", thread_ts="1.0")

    @pytest.mark.asyncio
    async def test_find(self):
        thread_context = {"channel_id": "C222", "team_id": "T111", "enterprise_id": None}
        assert await self.find({"event_type": "assistant_thread_context", "event_payload": thread_context}) == thread_context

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
    @pytest.mark.asyncio
    async def test_find_without_thread_context(self, metadata):
        assert await self.find(metadata) is None
