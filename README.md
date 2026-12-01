# minimal_setups

My starting template for ML research projects, set up for working with Claude Code.

## Start a new project

1. Create the project folder (empty, or with existing code) and open Claude Code in it.
2. Give Claude this folder and tell it to follow the instructions, for example:

   > Set up this project from the template in `C:\Users\ozgur\projects\minimal_setups`
   > (or the GitHub URL). Follow its `NEW_PROJECT.md`.

   Claude asks for the project name, description, goals and your background, copies
   `template/`, fills in the placeholders, runs `uv sync` and all checks, and proposes the first
   commit.
3. Start a **new** Claude session in the project so the hooks load.

## What a project gets (`template/`)

| Part | What it does |
|---|---|
| `CLAUDE.md` | Rules Claude reads every session: how to explain, code style, debugging protocol, git workflow, uv, tests as the feedback loop. Project context is filled in per project |
| `.claude/hooks/` + `settings.json` | Session start: report branch and uncommitted files. Before edits: block editing on `main`. After `.py` edits: ruff fix + format. Before finishing: run pytest if Claude edited Python, send failures back |
| `.claude/rules/` | Loaded only when Claude touches matching files: the standard ML test checklist (`tests/`, `debug/`) and training/provenance rules (training, config, CLI code) |
| `pyproject.toml` | uv project, `src/` layout, CUDA torch by default (`cu132` group), CPU torch for CI (`cpu` group), ruff and pytest config |
| `.pre-commit-config.yaml` | On every commit: ruff (version from `uv.lock`), `uv.lock` in sync, no files over 1 MB, YAML/TOML syntax, whitespace |
| `.github/workflows/ci.yml` | On pull requests into `main` and pushes to `main`: clean Linux machine, `uv sync --locked` with CPU torch, ruff, pytest |
| `tests/test_smoke.py` | The package and torch import from a fresh environment |
| `docs/ROADMAP.md` | Goals with done criteria, known issues, phases, decisions |
| `docs/container.md` | Apptainer rules for cluster runs |
| `gitignore.project` | Becomes `.gitignore`; ignores data, runs, checkpoints, and `CLAUDE.md`/`.claude/` |

In projects, `CLAUDE.md` and `.claude/` are git-ignored (local to the machine). This repository
tracks them so the template can be pushed to GitHub.

## Updating the template

Edit files in `template/`, then test as described in `CLAUDE.md` before committing.
