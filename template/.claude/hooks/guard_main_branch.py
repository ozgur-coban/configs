"""PreToolUse hook (Edit|Write|NotebookEdit): refuse edits to tracked files on main/master.

Why: when work starts from a clean tree on its own branch, `git diff` shows exactly what the
agent changed, and the change can be reviewed or reverted without touching anything else.

Allowed: files outside any git repo, git-ignored files, detached HEAD, any non-main branch.
"""

import json
import subprocess
import sys
from pathlib import Path

PROTECTED_BRANCHES = {"main", "master"}


def run_git(arguments: list[str], working_directory: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *arguments],
        cwd=working_directory,
        capture_output=True,
        text=True,
    )


def main() -> int:
    hook_input = json.load(sys.stdin)
    tool_input = hook_input.get("tool_input", {})
    raw_path = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not raw_path:
        return 0

    target_path = Path(raw_path)
    # The file may not exist yet (Write creates it); walk up to an existing directory.
    directory = target_path.parent
    while not directory.exists() and directory != directory.parent:
        directory = directory.parent

    inside_repo = run_git(["rev-parse", "--is-inside-work-tree"], directory)
    if inside_repo.returncode != 0:
        return 0

    ignored = run_git(["check-ignore", "-q", str(target_path)], directory)
    if ignored.returncode == 0:
        return 0

    # symbolic-ref also works on an unborn branch (repo with no commits yet).
    branch_result = run_git(["symbolic-ref", "--short", "HEAD"], directory)
    if branch_result.returncode != 0:
        return 0  # detached HEAD
    branch = branch_result.stdout.strip()
    if branch not in PROTECTED_BRANCHES:
        return 0

    reason = (
        f"Edit blocked by the user's hook: the repo is on '{branch}'. "
        "Do not edit on main. Ask the user to commit any work of their own first, "
        "then create a branch for this task (e.g. `git checkout -b fix/<topic>` or "
        "`exp/<name>`) and retry the edit."
    )
    decision = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
    print(json.dumps(decision))
    return 0


if __name__ == "__main__":
    sys.exit(main())
