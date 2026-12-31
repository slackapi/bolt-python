# bolt-python

## 1.31.3

### Patch Changes

- ae700e3: Dispatch file-only messages with empty text to matching `app.message()` listeners in sync and async apps.

## 1.31.2

### Patch Changes

- 6f3c6c8: `AsyncApp` OAuth now completes org-wide installs that return no bot token, instead of failing the callback with an `UnboundLocalError`.
- 20b9002: `AsyncApp` now keeps a reference to each running listener and lazy listener task, so a pending listener can no longer be garbage-collected mid-execution.
- 6461790: Listeners and lazy listeners that `App` runs on its `listener_executor`, including the Django adapter's lazy listeners, now see context variables set in middleware, and values a listener sets no longer carry over to the next listener on the same thread.
- 59a39d3: `App` and `AsyncApp` OAuth now set `enterprise_url` from the user token's [`auth.test`](https://docs.slack.dev/reference/methods/auth.test) on org-wide installs without a bot token, so the default success page opens the organization's add to workspaces page instead of `slack://open`.
- 6b3c456: Slash commands and other form-encoded requests with the word `payload` in a value, such as a command's text, now reach their listeners in `App` and `AsyncApp` instead of being parsed as an empty body.
- 5732548: `InstallationStoreAuthorize` and `AsyncInstallationStoreAuthorize` now keep a `token_rotation_expiration_minutes` of `0` instead of replacing it with the 120-minute default, so tokens refresh only once they expire.
- 73592d9: `token_rotation_expiration_minutes` from your OAuth settings is now applied when `App` or `AsyncApp` receives both `oauth_flow` and `installation_store`, and in `LambdaS3OAuthFlow`, instead of falling back to 120 minutes.

## 1.31.1

### Patch Changes

- ca0f4df: Token rotation now uses the app's `client` when the app is built with `oauth_settings` or `oauth_flow`, and `OAuthFlow.sqlite3()` and `AsyncOAuthFlow.sqlite3()` no longer replace a missing `client` with a default `WebClient`.
