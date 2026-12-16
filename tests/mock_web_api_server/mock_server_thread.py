import asyncio
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
from queue import Queue
from typing import Type, Union

from .mock_handler import MockHandler


class MockServerThread(threading.Thread):
    def __init__(self, queue: Union[Queue, asyncio.Queue], handler: Type[SimpleHTTPRequestHandler] = MockHandler):
        threading.Thread.__init__(self)
        self.server = HTTPServer(("127.0.0.1", 0), handler)
        self.server.queue = queue
        self.mock_api_server_base_url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def run(self):
        try:
            self.server.serve_forever(0.05)
        finally:
            self.server.server_close()

    def stop(self):
        with self.server.queue.mutex:
            del self.server.queue
        self.server.shutdown()
        self.join()

    def stop_unsafe(self):
        del self.server.queue
        self.server.shutdown()
        self.join()
