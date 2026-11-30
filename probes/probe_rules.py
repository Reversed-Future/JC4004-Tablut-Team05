"""Observe the teacher's official referee without modifying it."""

from copy import deepcopy
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "original"))

from Tablut import Tablut  # noqa: E402


def main() -> None:
    legal_game = Tablut()
    legal_before = deepcopy(legal_game.board)
    legal_move = [[0, 3], [0, 2]]
    legal_accepted = legal_game.make_move(True, legal_move)

    illegal_game = Tablut()
    illegal_before = deepcopy(illegal_game.board)
    illegal_move = [[0, 3], [1, 2]]
    illegal_accepted = illegal_game.make_move(True, illegal_move)

    print(f"legal opening accepted: {legal_accepted}")
    print(f"illegal diagonal rejected: {not illegal_accepted}")
    print(f"legal board changed: {legal_game.board != legal_before}")
    print(f"illegal board unchanged: {illegal_game.board == illegal_before}")


if __name__ == "__main__":
    main()
