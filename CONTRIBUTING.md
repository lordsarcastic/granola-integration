# Contributing

Use Python 3.12 or 3.13 and Poetry.

```bash
poetry install
make lint
make test
```

Keep the Granola client generic. Put resource behavior in an exporter. Add tests
for changes to API requests, pagination, mappings, or webhook security.

For a release, update the version in `pyproject.toml` and `CHANGELOG.md`. Push a
matching tag in the form `vX.Y.Z` only after all checks pass.
