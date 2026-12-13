---
"bolt-python": patch
---

`token_rotation_expiration_minutes` from your OAuth settings is now applied when `App` or `AsyncApp` receives both `oauth_flow` and `installation_store`, and in `LambdaS3OAuthFlow`, instead of falling back to 120 minutes.
