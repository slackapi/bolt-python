---
"bolt-python": patch
---

`say()` in `AsyncApp` listeners for direct message threads, including `AsyncAssistant` listeners, now posts without `assistant_thread_context` metadata when no thread context is found, as `App` already does, instead of sending metadata with a null `event_payload`.
