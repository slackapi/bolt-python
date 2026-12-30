---
"bolt-python": patch
---

Fix `say()` and `get_thread_context()` raising `KeyError: 'channel_id'` in a DM thread when the app's first reply was sent with its own `metadata` using [`chat.postMessage`](https://docs.slack.dev/reference/methods/chat.postMessage).
