# CLAUDE.md

<!-- TEMPLATE: Before starting a project, rewrite this file for that project.
     Fill in "Project context" from the project and the user's description, adapt the
     examples in the other sections to the project's domain, and delete this comment. -->

## Priorities

Learning, understanding and debugging come first. Finishing fast does not.

- When fixing a bug or refactoring, point to the exact `file:line`, explain *why* it was wrong
  and name the concept involved, so the user learns from the fix.
- If a request is ambiguous, ask one short question instead of guessing. State any assumption you make.
- Verify before claiming something works: run the code (e.g. iterate a data loader, check shapes
  and dtypes) and report the actual output. If you could not run it, say so.

## Debugging protocol (most important part)

The user learns by debugging. When something is wrong or needs checking, write a **standalone
script** in `debug/` (e.g. `debug/check_<thing>.py`) and run it with `uv run python debug/<name>.py`.
The script:

- **imports** the logic under test. It never copies it, because a copy can hide the bug.
- uses small, deterministic inputs (fixed random seeds, tiny sizes so prints can be checked by hand).
- prints intermediate results, with shapes/types where relevant.
- `assert`s the assumptions the theory or spec implies, for example:
  - output shapes at each step,
  - invariants (e.g. probabilities sum to 1, no NaNs),
  - agreement with a slow, obviously-correct reference (explicit loop vs the vectorized version).
- prints `PASS`/`FAIL` for each check with a one-line explanation of what it tests and why, then a
  summary, and exits non-zero if any check failed.

Keep debug scripts after the bug is fixed, because they record what was checked.

## Code style

Code is written to be easy to read and understand, not to be clever or compact.
All code, whether new, fixed or refactored, follows this style:

- Readable over compact: split logic over a few clear lines with intermediate variables instead
  of packing it into one complex expression (nested comprehensions, chained one-liners, clever tricks).
- One class/function per concept, with explicit and verbose names.
- Shape comments on tensor/array operations:
  `# (batch_size, seq_len, head_dim) @ (batch_size, head_dim, seq_len) -> (batch_size, seq_len, seq_len)`
- Keyword arguments at call sites (`self.ff(x=ff_input)`).

## Explaining

- No metaphors. Say exactly what is computed, with shapes or concrete values.
- Use tiny numeric examples the user can check by hand.
- Always separate **what the code computes** from **what the theory says in the ideal case**, and
  label which is which. Presenting the ideal case as fact has caused confusion before.
- If unsure about a claim, say so. Don't present a guess as fact.

## Tooling and repo

- Python only through uv: `uv run ...`, `uv add <pkg>`, `uv add --dev <pkg>`. Never `pip install`.
- Production-ready structure: `pyproject.toml`, `uv.lock`, `src/<package>/`, `debug/`, `tests/`,
  `.gitignore` (`.venv/`, caches, data, checkpoints, logs).
- Ruff for the whole project: `uv run ruff check .` and `uv run ruff format .`
- Don't commit or push unless the user asks.
- Disk space matters to the user. Never download all datasets at once.

## Project context

- Goal:
- Domain background the user already knows well (no need to explain basics):
- Key concepts, notation and data shapes:
- How to run / train / test: