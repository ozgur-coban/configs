"""SessionStart hook: tell Claude the git state before any work starts.

Gives the branch and the uncommitted files, so Claude can ask the user to commit their own
work and branch off before starting a task (a clean tree makes `git diff` show only the
agent's changes).
"""

import json
import subprocess
import sys
from pathlib import Path

MAX_FILES_LISTED = 15


def run_git(arguments: list[str], working_directory: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *arguments],
        cwd=working_directory,
        capture_output=True,
        text=True,
    )


def main() -> int:
    hook_input = json.load(sys.stdin)
    working_directory = Path(hook_input.get("cwd") or ".")

    if run_git(["rev-parse", "--is-inside-work-tree"], working_directory).returncode != 0:
        return 0

    branch_result = run_git(["symbolic-ref", "--short", "HEAD"], working_directory)
    branch = branch_result.stdout.strip() if branch_result.returncode == 0 else "(detached HEAD)"

    status_lines = run_git(["status", "--porcelain"], working_directory).stdout.splitlines()

    lines = [f"Git state at session start: branch '{branch}'."]
    if status_lines:
        lines.append(f"{len(status_lines)} uncommitted change(s):")
        lines.extend(status_lines[:MAX_FILES_LISTED])
        if len(status_lines) > MAX_FILES_LISTED:
            lines.append(f"... and {len(status_lines) - MAX_FILES_LISTED} more")
        lines.append(
            "Before starting a task that edits files, tell the user about these changes and "
            "ask them to commit (or stash) first, so the task's diff stays separate."
        )
    else:
        lines.append("Working tree is clean.")
    if branch in {"main", "master"}:
        lines.append("Edits on this branch are blocked by a hook: create a task branch first.")

    context = {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "\n".join(lines),
        }
    }
    print(json.dumps(context))
    return 0


if __name__ == "__main__":
    sys.exit(main())
