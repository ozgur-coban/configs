---
paths:
  - "**/train*.py"
  - "**/training/**"
  - "**/trainer*.py"
  - "**/cli/**"
  - "**/configs/**"
  - "**/eval*.py"
---

# Training, configs and run provenance

## Configs
- One YAML config tree (Hydra or OmegaConf; typed dataclasses as the schema where possible).
  Changing an experiment never requires editing code; an ablation is a CLI override of the
  project's own config keys (see the project CLAUDE.md for its entry point and key names).
  Configs ship inside the package so installed entry points find them.
- Entry points are functions listed under `[project.scripts]` in `pyproject.toml`.

## Provenance, recorded automatically at startup
Write `runs/<run_id>/` (git-ignored) containing:
- `config.yaml` (the fully resolved config) and `command.txt` (exact argv),
- `git.json`: commit hash, branch, `dirty: true/false`; if dirty, also `git.diff` (`git diff HEAD`),
- seeds (Python, NumPy, torch, CUDA, DataLoader generator),
- hardware/env: GPU name and memory, CUDA and driver version, torch/transformers versions,
  Python version, hostname, and a hash of `uv.lock`.
Also append one JSON line per run to the append-only `runs.jsonl` (run_id, commit, dirty, command,
config hash, final metrics, output dir), and log the same to W&B/MLflow when enabled. Never
rewrite past lines of `runs.jsonl`.

## Trainer features
- Mixed precision via `trainer.precision=fp32|fp16|bf16`: autocast; `GradScaler` for fp16 only.
  Check `torch.cuda.is_bf16_supported()` instead of assuming bf16.
- Gradient accumulation with loss normalized over all non-ignored tokens of the optimizer step.
- Gradient clipping (unscale first under fp16), LR warmup + schedule, eval every N steps.
- Checkpoints hold model, optimizer, scheduler, scaler, step/epoch, RNG states, resolved config and
  commit. Write to a temp file, then rename (an interrupted save never corrupts `last.pt`).
  `resume_from=<path>` continues bit-for-bit on CPU.
- Save dev-set predictions (id, input, target, prediction, per-example loss, metadata) at each eval.

## After a run: error analysis
Before proposing the next change, look at *where* the model fails. Write re-runnable scripts in
`analysis/<run_id>/` that read the saved dev predictions and print numbers:
- recompute the metric from the predictions and check it matches the logged value;
- the highest-loss examples, printed in full;
- loss/metric binned by input length, padding amount and formatting artifacts;
- when comparing runs A and B: examples A got right and B got wrong, side by side.
Report measured facts separately from hypotheses.
