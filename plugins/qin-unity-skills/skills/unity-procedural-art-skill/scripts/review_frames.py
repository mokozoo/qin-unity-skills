"""Compatibility entry for the independent Qin Optimization checkout."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "unity-code-skill/scripts"))
from optimization_link import dispatch

dispatch(globals())
