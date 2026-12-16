import asyncio
import gc
import logging
import weakref

import pytest

from slack_bolt.lazy_listener import asyncio_runner
from slack_bolt.lazy_listener.asyncio_runner import AsyncioLazyListenerRunner
from slack_bolt.request.async_request import AsyncBoltRequest


class TestAsyncioLazyListenerRunner:
    @pytest.mark.asyncio
    async def test_running_lazy_listener_survives_garbage_collection(self):
        awaited = []
        handled = []

        async def lazy_listener():
            future = asyncio.get_running_loop().create_future()
            awaited.append(weakref.ref(future))
            await future
            handled.append("lazy_listener")

        runner = AsyncioLazyListenerRunner(logger=logging.getLogger(__name__))
        request = AsyncBoltRequest(
            body="{}",
            query={},
            headers={"content-type": ["application/json"]},
            context={},
        )
        tasks_before = set(asyncio_runner._running_lazy_listener_tasks)
        runner.start(function=lazy_listener, request=request)
        started_tasks = asyncio_runner._running_lazy_listener_tasks - tasks_before
        await asyncio.sleep(0)

        gc.collect()
        future = awaited[0]()
        assert future is not None, "the running lazy listener was garbage-collected"

        future.set_result(None)
        await asyncio.gather(*started_tasks)
        assert handled == ["lazy_listener"]
        assert started_tasks.isdisjoint(asyncio_runner._running_lazy_listener_tasks), (
            "a finished lazy listener task was kept"
        )
