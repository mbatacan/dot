# Test behavior

Assert on what the code returns or writes, against a literal expected value.

- Call it the way a user does.
- If the test would still pass with the function body replaced by `pass`, rewrite it.
- A small test that shows what broke beats a clever one.
- A mock returns or raises only what the real dependency would: take it from a recorded response, its docs, or its types.

Rule behind it: Testing in `rules/python.md`.
