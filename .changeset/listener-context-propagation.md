---
"bolt-python": patch
---

Listeners and lazy listeners that `App` runs on its `listener_executor`, including the Django adapter's lazy listeners, now see context variables set in middleware, and values a listener sets no longer carry over to the next listener on the same thread.
