---
"bolt-python": patch
---

`AsyncApp` OAuth now completes org-wide installs that return no bot token, instead of failing the callback with an `UnboundLocalError`.
