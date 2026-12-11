---
"bolt-python": patch
---

`AsyncApp` now keeps a reference to each running listener and lazy listener task, so a pending listener can no longer be garbage-collected mid-execution.
