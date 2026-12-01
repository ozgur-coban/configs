---
paths:
  - "tests/**"
  - "**/test_*.py"
  - "**/conftest.py"
  - "debug/**"
---

# Standard ML test checklist

Fast CPU tests: tiny configs, float32, fixed seeds, no network. Default `uv run pytest` must take
seconds. Mark downloads/real data/long runs `@pytest.mark.slow` and CUDA-only tests `@pytest.mark.gpu`.
Parametrize every check over all model variants/configs the project has.

1. **Shapes, dtypes, masks, labels**
   - Output shapes and dtypes match the documented contract at every public module boundary.
   - Causality: perturb token `t+1` and assert outputs at positions `≤ t` are unchanged; with the
     input embeddings as a leaf tensor, the gradient of `output[:, t]` w.r.t. positions `> t` is
     **exactly** zero (`torch.equal`, not `allclose`).
   - Padding: randomize the values at padded positions; outputs and loss at real positions are
     unchanged (`allclose`, fp32, tight `atol`).
   - Ignore index: positions labelled `-100` contribute exactly zero to loss and gradients
     (compare the loss to a manual mean over the non-ignored tokens).
   - Label shift happens exactly once (check one example by hand: label[i] == input[i+1]).
2. **Numerics and gradient flow**
   - Outputs and loss pass `torch.isfinite(...).all()`.
   - After one backward pass, every parameter that should train has a finite, non-zero gradient;
     frozen parameters have `grad is None` (or zero). Parameter count matches the baseline unless
     the test states the intended difference.
3. **One-batch overfit**: 20–40 optimizer steps (more for tiny-lr setups) on one tiny batch; assert
   the final loss is below 10% of the initial loss. Catches detached graphs, swapped loss arguments,
   broken LR schedules, frozen layers.
4. **Checkpoint resume equivalence**: train 4 steps, save (model, optimizer, scheduler, scaler,
   step, RNG states), reload in a fresh object, train 4 more; assert weights and per-step losses
   equal an uninterrupted 8-step run.
5. **Gradient accumulation equivalence**: k micro-batches accumulate the same gradients as one batch
   of the combined size (fp32, padded batches of different lengths, loss normalized over all
   non-ignored tokens of the step).
6. **Data**: split determinism (same ids on re-run), zero overlap between splits, tokenizer/stats fit
   on train only, and one **real** batch decoded and checked for padding and label alignment.
7. **End-to-end smoke run** (once a training entry point exists): call the real CLI/config path
   with a tiny config for 2 optimizer steps plus 1 eval on CPU (the idea of Lightning's
   `fast_dev_run`); assert it exits cleanly, the loss is finite, and the run directory contains
   the checkpoint and provenance files. Catches wiring bugs unit tests miss (config keys, CLI
   overrides, data → model → loss → checkpoint plumbing).

Write the assertion message so a failure explains the violated property, e.g.
`"causal leak: grad at position 5 depends on position 6"`.
