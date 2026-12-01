"""Smoke test: the installed package and its dependencies import on a clean machine.

This is the minimum CI needs to prove that `uv sync` from uv.lock produces a working
environment (no missing dependency, no import that only works from the repo root).
Add each new package module to PACKAGE_MODULES.
"""

import importlib

import pytest
import torch

PACKAGE_MODULES = [
    "{{PACKAGE_NAME}}",
]


@pytest.mark.parametrize("module_name", PACKAGE_MODULES)
def test_module_imports(module_name: str):
    module = importlib.import_module(module_name)
    assert module is not None, f"{module_name} did not import"


def test_torch_runs_on_cpu():
    # (2, 3) @ (3, 2) -> (2, 2)
    left = torch.ones(2, 3)
    right = torch.ones(3, 2)
    product = left @ right
    expected = torch.full((2, 2), 3.0)
    assert torch.equal(product, expected), "basic torch matmul on CPU is wrong"
