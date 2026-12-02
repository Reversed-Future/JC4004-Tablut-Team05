"""Diagnose the midgame ablation start: print moves and component deltas.

Run:  python probes/probe_midgame.py [plies]
"""

from pathlib import Path
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from attack_ablation import midgame_board  # noqa: E402
from tablut_bot.attack import attack_components, evaluate_attack  # noqa: E402
from tablut_bot.rules import (  # noqa: E402
    apply_legal_move,
    legal_moves,
    outcome,
    state_key,
)
from tablut_bot.search import choose_move  # noqa: E402


def main():
    plies = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    board = midgame_board()
    seen = set()
    is_attacker = True
    for index in range(plies):
        moves = legal_moves(board, is_attacker)
        result = outcome(board, is_attacker, seen, moves)
        if result is not None:
            print(f"ply {index}: game over {result}")
            return
        seen.add(state_key(board, is_attacker))
        if not is_attacker:
            # Conversion drill: baseline plays its first legal non-king move.
            drill = [
                m for m in moves if board[m[0][0]][m[0][1]] != "K"
            ] or moves
            move = drill[0]
        else:
            move = choose_move(
                board,
                is_attacker,
                perf_counter() + 0.4,
                evaluate_attack,
                order_moves=False,
                max_depth=5,
                initial_seen=seen,
            )
        board = apply_legal_move(board, move)
        side = "A" if is_attacker else "D"
        if is_attacker:
            parts = {k: round(v) for k, v in attack_components(board).items()}
            print(f"ply {index} {side} {move} total={evaluate_attack(board):.0f} {parts}")
        else:
            print(f"ply {index} {side} {move}")
        is_attacker = not is_attacker


if __name__ == "__main__":
    main()