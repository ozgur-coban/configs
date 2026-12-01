# CLAUDE.md (template repository)

This repository is a **project template**, not a project. Everything a new project receives is
in `template/`; the files at the root describe and maintain the template.

- **Starting a new project** from this template: follow `NEW_PROJECT.md` exactly.
- **Editing the template**: change files in `template/`. Keep them free of project-specific
  details (no project names, datasets or models). Placeholders are uppercase `{{NAME}}` in file
  contents (GitHub Actions' own `${{ ... }}` in `ci.yml` is not one) and `__package_name__` in paths; every file must stay valid TOML/Python/YAML before the
  placeholders are filled.
- `template/CLAUDE.md` and `template/.claude/rules/` are instructions **for future projects**.
  They do not apply to work in this repository; `template/.claude/settings.json` hooks are not
  active here.
- `template/gitignore.project` becomes the project's `.gitignore` (it ignores `CLAUDE.md` and
  `.claude/`). The root `.gitignore` must never ignore anything under `template/`.
- After any change to `template/`, test it: create a scratch folder outside this repo, follow
  `NEW_PROJECT.md` steps 3–4 with dummy answers, and confirm `uv sync`, ruff, pytest and
  `pre-commit run --all-files` pass. Delete the scratch folder afterwards.
- Propose each commit (files + message); commit only after the user agrees. Never push unless asked.
