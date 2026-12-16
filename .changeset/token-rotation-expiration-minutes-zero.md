---
"bolt-python": patch
---

`InstallationStoreAuthorize` and `AsyncInstallationStoreAuthorize` now keep a `token_rotation_expiration_minutes` of `0` instead of replacing it with the 120-minute default, so tokens refresh only once they expire.
