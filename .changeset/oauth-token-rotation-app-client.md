---
"bolt-python": patch
---

Token rotation now uses the app's `client` when the app is built with `oauth_settings` or `oauth_flow`, and `OAuthFlow.sqlite3()` and `AsyncOAuthFlow.sqlite3()` no longer replace a missing `client` with a default `WebClient`.
