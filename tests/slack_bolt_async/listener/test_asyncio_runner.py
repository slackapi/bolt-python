import asyncio
import gc
import logging
import weakref

import pytest

from slack_bolt.lazy_listener.asyncio_runner import AsyncioLazyListenerRunner
from slack_bolt.listener import asyncio_runner
from slack_bolt.listener.async_listener import AsyncCustomListener
from slack_bolt.listener.async_listener_completion_handler import AsyncDefaultListenerCompletionHandler
from slack_bolt.listener.async_listener_error_handler import AsyncDefaultListenerErrorHandler
from slack_bolt.listener.async_listener_start_handler import AsyncDefaultListenerStartHandler
from slack_bolt.listener.asyncio_runner import AsyncioListenerRunner
from slack_bolt.request.async_request import AsyncBoltRequest
from slack_bolt.response import BoltResponse


def build_listener_runner(logger: logging.Logger) -> AsyncioListenerRunner:
    return AsyncioListenerRunner(
        logger=logger,
        process_before_response=False,
        listener_error_handler=AsyncDefaultListenerErrorHandler(logger=logger),
        listener_start_handler=AsyncDefaultListenerStartHandler(logger=logger),
        listener_completion_handler=AsyncDefaultListenerCompletionHandler(logger=logger),
        lazy_listener_runner=AsyncioLazyListenerRunner(logger=logger),
    )


class TestAsyncioListenerRunner:
    @pytest.mark.asyncio
    async def test_running_listener_survives_garbage_collection_after_ack(self):
        logger = logging.getLogger(__name__)
        awaited = []
        handled = []

        async def listener_function(ack):
            await ack()
            future = asyncio.get_running_loop().create_future()
            awaited.append(weakref.ref(future))
            await future
            handled.append("listener_function")

        listener = AsyncCustomListener(
            app_name="test",
            ack_function=listener_function,
            lazy_functions=[],
            matchers=[],
            middleware=[],
            base_logger=logger,
        )
        request = AsyncBoltRequest(
            body="{}",
            query={},
            headers={"content-type": ["application/json"]},
            context={},
        )
        tasks_before = set(asyncio_runner._running_listener_tasks)
        response = await build_listener_runner(logger).run(
            request=request,
            response=BoltResponse(status=200, body=""),
            listener_name="listener_function",
            listener=listener,
        )
        assert response.status == 200
        started_tasks = asyncio_runner._running_listener_tasks - tasks_before

        gc.collect()
        future = awaited[0]()
        assert future is not None, "the running listener was garbage-collected after ack"

        future.set_result(None)
        await asyncio.gather(*started_tasks)
        assert handled == ["listener_function"]
        assert started_tasks.isdisjoint(asyncio_runner._running_listener_tasks), "a finished listener task was kept"
