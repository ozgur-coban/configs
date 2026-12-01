# Roadmap

Living document. Tick items off as they land and note the commit hash next to them.

## 0. Goals and definition of done

The project is finished when every box is ticked with evidence (a commit hash, a test name, or a
command plus its output).

- [ ] {{GOAL}}

## 1. Known issues / audit

Bugs and wrong logic found in existing code, each with `file:line`, why it is wrong, and the
concept involved. Each fix gets a test.

## 2. Phases

Each phase is one or more branches; each bullet is roughly one atomic commit.

0. **Baseline snapshot.** Commit existing files untouched, tag `v0-original`.
1. **Scaffold.** Template files, `uv sync`, pre-commit, CI, smoke test passing.

## 3. Decisions

### Decided

### Open (ask the user; move to "Decided" with the date)
