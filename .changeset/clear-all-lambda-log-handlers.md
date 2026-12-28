---
"bolt-python": patch
---

Remove every root logger handler in `clear_all_log_handlers()` of the AWS Lambda and Chalice adapters, not only every other one.
