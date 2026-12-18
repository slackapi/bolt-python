---
"bolt-python": minor
---

`App` and `AsyncApp` now parse request bodies in a new built-in `RequestParsing` middleware that runs after `RequestVerification`, so unsigned requests get a 401 instead of crashing the app before verification. A `BoltRequest` or `AsyncBoltRequest` created from a raw HTTP body now has an empty `body` and a context without the body's values until it is dispatched: dispatch it, or run `RequestParsing` on it.
