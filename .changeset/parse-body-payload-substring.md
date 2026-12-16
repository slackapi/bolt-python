---
"bolt-python": patch
---

Slash commands and other form-encoded requests with the word `payload` in a value, such as a command's text, now reach their listeners in `App` and `AsyncApp` instead of being parsed as an empty body.
