---
"bolt-python": patch
---

`App` and `AsyncApp` OAuth now set `enterprise_url` from the user token's [`auth.test`](https://docs.slack.dev/reference/methods/auth.test) on org-wide installs without a bot token, so the default success page opens the organization's add to workspaces page instead of `slack://open`.
