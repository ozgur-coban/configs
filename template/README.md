# {{PROJECT_NAME}}

{{DESCRIPTION}}

## Setup

Requires [uv](https://docs.astral.sh/uv/). The exact environment is pinned in `uv.lock`:

```bash
uv sync                        # create .venv with the locked dependencies (CUDA 13.2 torch)
uv run pre-commit install      # once per clone: lint/format checks on every commit
```

`uv sync` installs the CUDA build of PyTorch by default. For a CPU-only machine:
`uv sync --no-default-groups --group dev --group cpu`.

## Development

```bash
uv run pytest -q               # fast CPU test suite
uv run ruff check . && uv run ruff format .
uv run pre-commit run --all-files
```

CI (`.github/workflows/ci.yml`) runs the same lint and fast tests on GitHub for every pull
request into `main` and every push to `main`, installing from `uv.lock` on a clean Linux
machine with CPU PyTorch.

## Results

Every reported number lists the commit hash and the exact command that produced it.

| Date | Commit | Command | Result |
|---|---|---|---|
