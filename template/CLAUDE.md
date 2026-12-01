# CLAUDE.md

Claude setup for this project, all in this folder and **git-ignored on purpose** (local to this
machine; never `git add` it): this file, `.claude/rules/` (loaded only when matching files are
touched: `ml-testing.md` for tests, `ml-training.md` for training/config/CLI code), and
`.claude/hooks/` (registered in `.claude/settings.json`):

| Hook | Effect |
|---|---|
| SessionStart | reports branch and uncommitted files |
| PreToolUse on edits | blocks edits to tracked files while `main`/`master` is checked out |
| PostToolUse on `.py` edits | runs ruff (fix + format), reports what it cannot fix |
| Stop | if Claude edited `.py` files this session, runs `uv run pytest -q -x`; failures send Claude back to work (max 3 times) |

## Project context

**What this is.** {{WHAT_THIS_IS}}

**Goals.** The full list with done criteria is `docs/ROADMAP.md` §0; it is the source of truth.
Before saying a phase is finished, check its boxes there and tick them with evidence.

**User background.** {{USER_BACKGROUND}}

**Hardware.** Local machine: Windows 11, NVIDIA RTX 2060 with 6 GB (Turing, sm_75).
- fp16 autocast + `GradScaler` is the local mixed-precision mode. **bf16 has no hardware support
  on Turing.** Never default to bf16 locally; check `torch.cuda.is_bf16_supported()`.
- 6 GB fits a full fine-tune of a ~135M model with fp16 AMP, a small micro-batch and gradient
  accumulation. Models of 0.5B parameters or more do not fit for full fine-tuning.
- The cluster (Linux, Apptainer) usually has bf16. Before container work, read `docs/container.md`.

**Current state** (update this paragraph when it changes). {{CURRENT_STATE}} Before starting a
phase, re-read `docs/ROADMAP.md`. If a decision listed there as open is needed, ask; don't pick
silently.

## Project conventions

Conventions that prevent silent bugs in this project (data shapes, mask direction, label
handling, loss normalization, ...). Add each one when it is decided, with the reason.

## Testing

The general checklist in `.claude/rules/ml-testing.md` applies. Project-specific invariants go
here as the project defines them. A test that fails because of a known bug is marked
`xfail(reason="ROADMAP: <item>", strict=True)` so fixing the bug forces removing the marker.

## Packaging and commands

- `pyproject.toml` is the only project config: build backend (`uv_build`), runtime deps, the dev
  group, `[tool.ruff]`, `[tool.pytest.ini_options]` (markers `slow`, `gpu`; excluded by
  default), and `[project.scripts]` once entry points exist.
- PyTorch comes from the dependency groups `cu132` (default, local and cluster) or `cpu` (CI);
  they conflict by design. CI (`.github/workflows/ci.yml`) runs ruff and the fast tests on
  pull requests into `main` and on pushes to `main`; keep the fast suite CPU-only so CI stays
  meaningful.
- New modules are added to `PACKAGE_MODULES` in `tests/test_smoke.py`.
- Every finished run gets a row in the README results table: date, commit hash, exact command,
  metrics. After a run, offer the error analysis described in `.claude/rules/ml-training.md`.

```
uv sync                                   # reproduce the environment from uv.lock
uv run pre-commit install                 # once per clone; ruff, uv.lock and large-file checks on commit
uv run pytest -q                          # fast CPU suite
uv run pytest -q -m slow                  # downloads / real data / GPU
uv run ruff check . ; uv run ruff format .
```

## How to work with the user

Learning, understanding and debugging come first. Finishing fast does not.

- When fixing a bug or refactoring, point to the exact `file:line`, explain *why* it was wrong
  and name the concept involved.
- If a request is ambiguous, ask one short question. State any assumption you make.
- Verify before claiming something works: run it and report the actual output. If you could not
  run it, say so.
- No metaphors. Say exactly what is computed, with shapes or concrete values; use tiny numeric
  examples the user can check by hand.
- Separate **what the code computes** from **what the theory says in the ideal case**, and label
  which is which.
- Don't present a guess as fact. For library behavior, read the installed source
  (`.venv/Lib/site-packages/...`) and cite `file:line`.

## Code style

- Readable over compact: a few clear lines with intermediate variables, not nested
  comprehensions or chained one-liners. One class/function per concept, explicit names.
- Shape comments on tensor ops: `# (batch, seq, d_model) @ (d_model, vocab) -> (batch, seq, vocab)`.
- Keyword arguments at call sites. Type hints on public functions.
- No debug prints in `src/`; use `logging`.

## Debugging protocol (most important part)

- Exploration goes in standalone `debug/<check_name>.py` scripts that **import** the code under
  test (never copy it: a copy can hide the bug), use tiny deterministic inputs, print intermediate
  shapes/dtypes/values, `assert` what the theory implies, print PASS/FAIL per check and exit
  non-zero on failure. Keep them after the fix.
- Once a debug script establishes a fact, encode it as a fast test in `tests/`.

## Git workflow

- Never edit on `main` (hook-enforced). One branch per task, not per edit:
  `fix/…`, `refactor/…`, `feat/…`, `exp/…`, `build/…`; a branch holds as many commits as the task needs.
- If the tree has uncommitted changes the user made, say so and ask them to commit before
  starting, so `git diff` shows only your changes.
- Atomic commits; never mix a refactor with a behavior or experiment change. Prefixes: `fix:`,
  `refactor:`, `feat:`, `test:`, `exp:`, `docs:`, `build:`.
- Propose each commit (files + message); commit only after the user agrees. Never push unless asked.

## Environment, tests, experiments

- Python only through uv (`uv sync`, `uv run`, `uv add`, `uv add --dev`); never `pip install`.
  `uv.lock` is committed; package installed editable; no `sys.path` hacks. `pathlib` for paths.
- **No code edit is finished until `uv run pytest` passes** (the Stop hook enforces it). Fix the
  cause; never weaken, skip or delete a test to get green. A known bug you are not fixing now gets
  `xfail(strict=True, reason=...)` and is reported to the user.
- No hardcoded hyperparameters, no experiments in notebooks: YAML config + CLI overrides. Every
  run records commit, dirty flag + diff, seeds, resolved config, command, hardware
  (details: `.claude/rules/ml-training.md`).
- Every reported number lists its commit hash and exact command; no results from a dirty tree.
- Download one dataset at a time into the git-ignored `data/`. Disk space is limited.
