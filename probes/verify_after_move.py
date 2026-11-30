"""Compare legal generated playouts with the official referee."""

from copy import deepcopy
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_DIR = PROJECT_ROOT / "original"
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(ORIGINAL_DIR))

from Tablut import Tablut  # noqa: E402
from tablut_bot import after_move, legal_moves, outcome, state_key  # noqa: E402


def main() -> None:
    board = deepcopy(Tablut().board)
    is_attacker = True
    seen = set()
    plies = 0

    for ply in range(100):
        result = outcome(board, is_attacker, seen)
        if result is not None:
            break

        seen.add(state_key(board, is_attacker))
        moves = legal_moves(board, is_attacker)
        move = moves[ply % len(moves)]

        official = Tablut()
        official.board = deepcopy(board)
        assert official.make_move(is_attacker, move) is True, move

        board = after_move(board, is_attacker, move)
        assert board == official.board, (
            f"board mismatch after ply {ply}: {move}"
        )

        is_attacker = not is_attacker
        plies += 1

    print(f"verified {plies} generated plies against the official referee")


if __name__ == "__main__":
    main()
