"""Lightweight, stdlib-only construction primitives for SCA 2.0.

This package is deliberately independent of ``sca2_datagen`` (and its heavy
dependencies), the root ``sca2`` package, paper code, and scientific constants.
"""

from .readout import probabilities
from .sign_rule import pole
from .workflow import run_cpu_workflow

__all__ = ["pole", "probabilities", "run_cpu_workflow"]
