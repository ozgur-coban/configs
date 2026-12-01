"""Stop hook: a Python edit by Claude is not finished until the fast pytest suite passes.

Runs only if Claude edited a .py file in this session (marker written by after_python_edit.py),
so questions and your own uncommitted edits never trigger it. Runs the project's default pytest
selection (slow/gpu tests are excluded by pyproject's pytest config). On test failures or
collection errors, blocks the stop and hands the output back to Claude.

Skips quietly when pytest cannot be started (no uv environment, pytest not installed).
To avoid an endless loop on a failure Claude cannot fix, the stop is blocked at most
MAX_BLOCKS times in a row; after that Claude may stop and the user is warned.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_BLOCKS = 3
TEST_TIMEOUT_SECONDS = 240
OUTPUT_TAIL_LINES = 60
# pytest exit codes: 0 passed, 1 tests failed, 2 interrupted (includes collection errors such
# as an ImportError in a test module), 3 internal error, 4 usage error, 5 no tests collected.
PYTEST_EXIT_CODES_THAT_BLOCK = {1, 2}


def state_file(session_id: str, suffix: str) -> Path:
    state_directory = Path(tempfile.gettempdir()) / "claude_hooks"
    state_directory.mkdir(exist_ok=True)
    return state_directory / f"{session_id}.{suffix}"


def run_command(
    arguments: list[str], working_directory: Path, timeout: int | None = None
):
    return subprocess.run(
        arguments,
        cwd=working_directory,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def main() -> int:
    hook_input = json.load(sys.stdin)
    session_id = hook_input.get("session_id", "unknown")
    edit_marker = state_file(session_id, "python_edited")
    block_counter = state_file(session_id, "stop_blocks")
    if not edit_marker.exists():
        return 0

    project_root = Path(hook_input.get("cwd") or ".")
    if not (project_root / "pyproject.toml").exists():
        return 0

    pytest_available = run_command(
        ["uv", "run", "--no-sync", "--quiet", "pytest", "--version"], project_root
    )
    if pytest_available.returncode != 0:
        return 0

    try:
        test_result = run_command(
            [
                "uv",
                "run",
                "--no-sync",
                "--quiet",
                "pytest",
                "-q",
                "-x",
                "--no-header",
                "-p",
                "no:cacheprovider",
            ],
            project_root,
            timeout=TEST_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        message = f"pytest did not finish within {TEST_TIMEOUT_SECONDS} s (Stop hook skipped)."
        print(json.dumps({"systemMessage": message}))
        return 0

    if test_result.returncode not in PYTEST_EXIT_CODES_THAT_BLOCK:
        # Passed, no tests, or pytest itself misconfigured: nothing for Claude to fix here.
        edit_marker.unlink(missing_ok=True)
        block_counter.unlink(missing_ok=True)
        return 0

    previous_blocks = int(block_counter.read_text()) if block_counter.exists() else 0
    if previous_blocks >= MAX_BLOCKS:
        block_counter.unlink(missing_ok=True)
        warning = (
            f"Tests still fail after {MAX_BLOCKS} attempts; the Stop hook let Claude stop. "
            "Check the failing test before trusting this change."
        )
        print(json.dumps({"systemMessage": warning}))
        return 0

    block_counter.write_text(str(previous_blocks + 1))
    output_tail = "\n".join(
        (test_result.stdout + test_result.stderr)
        .strip()
        .splitlines()[-OUTPUT_TAIL_LINES:]
    )
    reason = (
        "The fast pytest suite fails (Stop hook, `uv run pytest -q -x`). A code change is not "
        "finished until it passes. Fix the cause; do not weaken or delete the test to make it "
        "pass. If the failure is a known bug you are not fixing now, tell the user instead of "
        f"hiding it.\n\n{output_tail}"
    )
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
