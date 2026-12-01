"""PostToolUse hook (Edit|Write): after Claude edits a Python file.

1. Records that Claude edited Python in this session, so the Stop hook knows to run pytest.
   (Your own uncommitted edits never trigger the Stop hook.)
2. Runs the project's own ruff on the file: safe lint fixes, then formatting. Lint errors
   ruff cannot fix are sent back to Claude. Uses the ruff pinned in uv.lock (`uv run --no-sync`);
   does nothing if the project environment has no ruff.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path


def edit_marker_file(session_id: str) -> Path:
    state_directory = Path(tempfile.gettempdir()) / "claude_hooks"
    state_directory.mkdir(exist_ok=True)
    return state_directory / f"{session_id}.python_edited"


def find_project_root(start: Path) -> Path | None:
    for directory in [start, *start.parents]:
        if (directory / "pyproject.toml").exists():
            return directory
    return None


def run_ruff(arguments: list[str], project_root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["uv", "run", "--no-sync", "--quiet", "ruff", *arguments],
        cwd=project_root,
        capture_output=True,
        text=True,
    )


def main() -> int:
    hook_input = json.load(sys.stdin)
    tool_input = hook_input.get("tool_input", {})
    raw_path = tool_input.get("file_path")
    if not raw_path or not raw_path.endswith((".py", ".pyi")):
        return 0

    session_id = hook_input.get("session_id", "unknown")
    edit_marker_file(session_id).touch()

    file_path = Path(raw_path)
    project_root = find_project_root(file_path.parent)
    if project_root is None:
        return 0
    if run_ruff(["--version"], project_root).returncode != 0:
        return 0

    # Lint fixes first (they can delete lines), then format the result.
    check_result = run_ruff(
        ["check", "--fix", "--output-format", "concise", str(file_path)], project_root
    )
    run_ruff(["format", str(file_path)], project_root)
    if check_result.returncode == 0:
        return 0

    remaining_errors = (check_result.stdout + check_result.stderr).strip()
    feedback = {
        "decision": "block",
        "reason": f"ruff found lint errors it could not fix in {file_path.name}:\n"
        f"{remaining_errors}\nFix them before moving on.",
    }
    print(json.dumps(feedback))
    return 0


if __name__ == "__main__":
    sys.exit(main())
