"""Compare every team-generated opening move with the official referee."""

from copy import deepcopy
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_DIR = PROJECT_ROOT / "original"
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(ORIGINAL_DIR))

from Tablut import Tablut  # noqa: E402
from tablut_bot.rules import legal_moves  # noqa: E402


def verify_side(is_attacker: bool, expected_count: int) -> None:
    board = deepcopy(Tablut().board)
    original_board = deepcopy(board)
    moves = legal_moves(board, is_attacker)

    assert len(moves) == expected_count, (
        f"expected {expected_count} moves, found {len(moves)}"
    )
    assert board == original_board, "legal_moves modified the input board"

    for move in moves:
        game = Tablut()
        assert game.make_move(is_attacker, move) is True, (
            f"official referee rejected {move}"
        )

    side = "attacker" if is_attacker else "defender"
    print(f"{side}: {len(moves)} moves, all accepted by the official referee")


def main() -> None:
    verify_side(is_attacker=True, expected_count=80)
    verify_side(is_attacker=False, expected_count=56)


if __name__ == "__main__":
    main()
