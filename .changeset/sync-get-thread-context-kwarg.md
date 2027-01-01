---
"bolt-python": patch
---

`App` listeners and middleware that declare `get_thread_context` now receive `None` outside an assistant thread without a `get_thread_context is not a valid argument` warning, as in `AsyncApp`.
