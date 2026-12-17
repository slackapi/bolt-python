from typing import Optional, Tuple
from unittest.mock import MagicMock

import pytest

from slack_bolt.context.assistant.async_assistant_utilities import AsyncAssistantUtilities
from slack_bolt.context.assistant.thread_context import AssistantThreadContext
from slack_bolt.context.assistant.thread_context_store.async_store import AsyncAssistantThreadContextStore
from slack_bolt.context.async_context import AsyncBoltContext


class _MemoryAsyncThreadContextStore(AsyncAssistantThreadContextStore):
    def __init__(self, context: Optional[AssistantThreadContext] = None):
        self._context = context

    async def save(self, *, channel_id: str, thread_ts: str, context: AssistantThreadContext) -> None:
        self._context = context

    async def find(self, *, channel_id: str, thread_ts: str) -> Optional[AssistantThreadContext]:
        return self._context


class TestAsyncAssistantUtilities:
    def _make_utilities(self, thread_context: Optional[AssistantThreadContext]) -> Tuple[AsyncAssistantUtilities, MagicMock]:
        mock_post_message = MagicMock()

        async def fake_post_message(**kwargs):
            return mock_post_message(**kwargs)

        client = MagicMock()
        client.chat_postMessage = fake_post_message
        context = AsyncBoltContext()
        context["client"] = client
        payload = {"channel": "D111", "thread_ts": "1726133698.626339"}
        store = _MemoryAsyncThreadContextStore(thread_context)
        utilities = AsyncAssistantUtilities(payload=payload, context=context, thread_context_store=store)
        return utilities, mock_post_message

    @pytest.mark.asyncio
    async def test_say_omits_metadata_when_thread_context_is_none(self):
        utilities, mock_post_message = self._make_utilities(thread_context=None)
        await utilities.say("Hello")
        mock_post_message.assert_called_once()
        assert mock_post_message.call_args[1]["metadata"] is None

    @pytest.mark.asyncio
    async def test_say_includes_metadata_when_thread_context_is_present(self):
        thread_context = AssistantThreadContext({"channel_id": "C222", "team_id": "T111", "enterprise_id": None})
        utilities, mock_post_message = self._make_utilities(thread_context=thread_context)
        await utilities.say("Hello")
        mock_post_message.assert_called_once()
        assert mock_post_message.call_args[1]["metadata"] == {
            "event_type": "assistant_thread_context",
            "event_payload": thread_context,
        }
