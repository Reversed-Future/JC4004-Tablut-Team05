"""Helpers for comparing the team implementation with the official referee."""

from copy import deepcopy
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "original"))

from Tablut import Tablut  # noqa: E402


def official_board() -> Tablut:
    return Tablut()


def official_initial_board():
    return deepcopy(official_board().board)
