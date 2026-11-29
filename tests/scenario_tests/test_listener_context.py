from concurrent.futures import ThreadPoolExecutor
from contextvars import Context, ContextVar
from threading import get_ident

from slack_bolt import App, BoltRequest
from slack_bolt.authorization import AuthorizeResult


def test_middleware_context_in_threaded_listeners():
    request_id = ContextVar("request_id", default=None)
    dispatch_context = Context()
    seen = {}

    with ThreadPoolExecutor(max_workers=1) as executor:
        worker_thread = executor.submit(get_ident).result(timeout=5)
        app = App(
            authorize=lambda: AuthorizeResult(enterprise_id=None, team_id="T111", bot_token="xoxb-valid"),
            listener_executor=executor,
        )

        @app.middleware
        def set_request_id(next):
            request_id.set("request-1")
            next()

        def handle_ack(ack):
            seen["ack"] = (get_ident(), request_id.get())
            request_id.set("from-ack")
            ack()

        def handle_lazy():
            seen["lazy"] = (get_ident(), request_id.get())
            request_id.set("from-lazy")

        app.shortcut("test-shortcut")(ack=handle_ack, lazy=[handle_lazy])
        request = BoltRequest(
            mode="socket_mode",
            body={"type": "shortcut", "callback_id": "test-shortcut", "team": {"id": "T111"}, "user": {"id": "U111"}},
        )

        response = dispatch_context.run(app.dispatch, request)
        # This task waits behind both listeners on the same worker.
        worker_request_id = executor.submit(request_id.get).result(timeout=5)

    assert response.status == 200
    assert seen == {"ack": (worker_thread, "request-1"), "lazy": (worker_thread, "request-1")}
    assert worker_request_id is None
    assert dispatch_context[request_id] == "request-1"
