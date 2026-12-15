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
        runner.start(function=lazy_listener, request=request)
        await asyncio.sleep(0)

        gc.collect()
        future = awaited[0]()
        assert future is not None, "the running lazy listener was garbage-collected"

        future.set_result(None)
        await asyncio.gather(*asyncio_runner._running_lazy_listener_tasks)
        assert handled == ["lazy_listener"]
        assert asyncio_runner._running_lazy_listener_tasks == set(), "a finished lazy listener task was kept"
