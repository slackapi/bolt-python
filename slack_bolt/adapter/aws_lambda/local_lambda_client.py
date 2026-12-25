import json
import logging
import threading

from chalice.app import Chalice
from chalice.config import Config
from chalice.test import BaseClient, LambdaContext, InvokeResponse

logger = logging.getLogger(__name__)


class LocalLambdaClient(BaseClient):
    """Lambda client implementing `invoke` for use when running with Chalice CLI."""

    def __init__(self, app: Chalice, config: Config) -> None:
        self._app = app
        self._config = config if config else Config()
        self._env_lock = threading.Lock()

    def invoke(
        self,
        FunctionName: str,
        InvocationType: str = "Event",
        Payload: str = "{}",
    ) -> InvokeResponse:
        if InvocationType == "Event":
            # Real Lambda "Event" invocations are asynchronous: the caller gets
            # a response immediately while the function runs separately. Lazy
            # listeners rely on this to ack Slack within 3 seconds, so running
            # the payload inline here would block the ack on the lazy listener
            # (https://github.com/slackapi/bolt-python/issues/490).
            thread = threading.Thread(
                target=self._invoke,
                args=(FunctionName, Payload),
                daemon=True,
            )
            thread.start()
            return InvokeResponse(payload={})
        return InvokeResponse(payload=self._invoke(FunctionName, Payload))

    def _invoke(self, FunctionName: str, Payload: str):
        scoped = self._config.scope(self._config.chalice_stage, FunctionName)
        lambda_context = LambdaContext(FunctionName, memory_size=scoped.lambda_memory_size)

        try:
            # _patched_env_vars swaps the global os.environ, so serialize
            # invocations: overlapping lazy listeners restoring it out of
            # order would leave stage env vars stuck in a plain dict.
            with self._env_lock, self._patched_env_vars(scoped.environment_variables):
                return self._app(json.loads(Payload), lambda_context)
        except Exception:
            logger.exception("Local Lambda invocation failed for %s", FunctionName)
            raise
