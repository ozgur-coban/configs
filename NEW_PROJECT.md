# Start a new project from this template (instructions for Claude)

The user points you at this folder from a **target project folder** (empty, or containing
existing code). Follow these steps in order. `TEMPLATE` below means the `template/` folder next to
this file; `PROJECT` means the target folder (your working directory).

## 1. Ask, in one message

Ask only what you cannot infer from the folder or the user's message:

1. Project name (kebab-case, e.g. `attention-lab`) → `{{PROJECT_NAME}}`. Package name defaults to
   the snake_case form (`attention_lab`) → `{{PACKAGE_NAME}}`.
2. One-line description → `{{DESCRIPTION}}`.
3. What the project is and its goals → `{{WHAT_THIS_IS}}` and the ROADMAP §0 goal list.
4. What the user already knows well and what needs detailed explanation → `{{USER_BACKGROUND}}`.

Do not ask about tooling; the template decides that (uv, ruff, pytest, pre-commit, CI, hooks).

## 2. Look at PROJECT before copying

- `git status` / list files. If PROJECT already has code or files:
  - If it is not a git repo, propose `git init`, then a baseline commit of the existing files
    untouched and a tag `v0-original`. Wait for the user's OK (they approve every commit).
  - If it is a git repo with uncommitted changes, ask the user to commit them first.
  - Never overwrite existing files. For each TEMPLATE file that already exists in PROJECT
    (`pyproject.toml`, `README.md`, `.gitignore`, ...), merge the template's content into it and
    show the user what you merged.
- If PROJECT is empty: `git init -b main` (no commit yet).

## 3. Copy and fill in

1. Copy everything in TEMPLATE into PROJECT, including dotfiles (`.claude/`, `.github/`,
   `.pre-commit-config.yaml`, `.python-version`), without overwriting existing files
   (Git Bash: `cp -rn "<TEMPLATE>/." "<PROJECT>/"`).
2. Rename `gitignore.project` → `.gitignore` (or merge it into an existing `.gitignore`). It is
   stored under another name so that it does not hide `CLAUDE.md`/`.claude/` inside the template
   repo. In projects, `CLAUDE.md` and `.claude/` stay git-ignored on purpose.
3. Rename `src/__package_name__/` → `src/<package_name>/`.
4. Replace every `{{...}}` placeholder in all copied files (`CLAUDE.md`, `pyproject.toml`,
   `README.md`, `docs/ROADMAP.md`, `src/.../__init__.py`, `tests/test_smoke.py`).
   `{{CURRENT_STATE}}`: one or two sentences, e.g. "New project, scaffold only." or a summary of
   the existing code. `{{GOAL}}`: one checkbox line per goal the user gave.
5. Check nothing is left: `grep -rnE "\{\{[A-Z_]+\}\}" . --exclude-dir=.git --exclude-dir=.venv`
   must print nothing. (`${{ github.ref }}` in `ci.yml` is GitHub Actions syntax, not a
   placeholder, and is correctly not matched.)
6. If the existing code has obvious bugs or wrong logic, do not fix them now: list them in
   `docs/ROADMAP.md` §1 with `file:line` and the reason.
7. Delete `docs/container.md` and its pointer in `CLAUDE.md` only if the user says the project will
   never run on the cluster.

## 4. Environment and checks

Run, and report the actual output of each:

```bash
uv sync                          # creates .venv and uv.lock (CUDA torch from the cu132 group)
uv run pre-commit install
uv run ruff check . && uv run ruff format --check .
uv run pytest -q                 # the smoke test must pass
uv run pre-commit run --all-files
```

If `nvidia-smi` shows a driver too old for CUDA 13.2 wheels, tell the user and propose changing the
`cu132` group and index to a matching CUDA version before continuing.

## 5. Commit and hand over

1. Propose the scaffold commit (`build: scaffold from minimal_setups template`) with the file list.
   Commit only after the user agrees. On an empty project this first commit goes on `main`; on a
   project with a baseline commit, put it on a branch `build/scaffold`.
2. Tell the user:
   - **start a new Claude session in PROJECT**, because the hooks in `.claude/settings.json` load at
     session start;
   - after the first commit on `main`, edits on `main` are blocked by the hook: work on branches;
   - CI runs once the repo is on GitHub (pull requests into `main` and pushes to `main`).
