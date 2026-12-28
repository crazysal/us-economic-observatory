# Tests

Run python -m unittest discover -s tests with the interpreter in [.python-version](../.python-version). Tests cover the shared bundle schema, vintage integrity, comparison semantics, export identities and SVG missingness using synthetic fixtures. Run the [release replay](../tools/README.md) for end-to-end accepted artifact equivalence. Neither is independent source or economic claim verification.

Run `python research/v2026.12/INT-01/test_integration.py` for composite behavior tests; run the [integration builder](../research/v2026.12/INT-01/README.md) for replay. Product-specific behavioral, accessibility and build tests are added with the first real vertical slice, not dummy scaffolding.
