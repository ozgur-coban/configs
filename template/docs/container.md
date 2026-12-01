# Container (Apptainer) rules

Read this before writing or changing anything in `container/`, or before running on the cluster.

- `container/<project>.def`: pinned CUDA/PyTorch base image (by digest), `%post` installs from
  `uv.lock` (`uv sync --frozen --no-dev`), `%environment` sets cache dirs (`HF_HOME`, etc.) and
  `PYTHONUNBUFFERED=1`, `%runscript` runs the training entry point with `"$@"`.
- Build the immutable `.sif` straight from the `.def` (`apptainer build --fakeroot ...`, no root),
  and run it as the normal user. Never edit a writable sandbox by hand.
- Data, caches and outputs are bind-mounted (`--bind`), never baked into the image.
- Done = one command, `apptainer exec --nv <image>.sif <train command> ...` followed by
  evaluation, runs on a GPU node.
- The CUDA torch wheels in `uv.lock` need a recent NVIDIA driver. Check the cluster's
  `nvidia-smi` before choosing the base image and torch index.
- Apptainer does not run natively on Windows. Build and test in WSL2 or on the cluster.
- `*.sif` files are git-ignored. The `.def` and `uv.lock` are what make the build reproducible.
