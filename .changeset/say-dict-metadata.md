---
"bolt-python": patch
---

Fix `say()` dropping the `metadata` argument when the message is passed as a dict; the argument is now sent with [`chat.postMessage`](https://docs.slack.dev/reference/methods/chat.postMessage) unless the dict has its own `metadata`.
