"""Attacker position comparison and version ablation for member 3.

Two experiments live here:

1. Position suite.  Curated attacker-to-move positions where one idea
   (escape blocking, siege step, castle ring denial) decides the best move.
   Each evaluation variant gets one ply of search with move ordering
   disabled, so the chosen move is driven by the evaluator alone.

2. Self-play ablation.  Every evaluation variant plays the attacker side
   against a fixed baseline defender (plain search without any evaluator)
   from two start positions (official opening and a developed midgame)
   under three time/depth settings.  The baseline
   stays identical across variants, so score differences come from the
   attacker evaluator only.  Two baselines are supported: with the
   defender's move ordering on, its king-edge ordering accidentally turns
   it into a king-march stress bot; with ordering off it is a passive
   opponent that measures how well each evaluator converts a win.  Once
   member 4 delivers ``defense.py`` the same harness should be re-run
   against the real defender.

Run:

    python experiments/attack_ablation.py            # suite + self-play
    python experiments/attack_ablation.py --suite-only
    python experiments/attack_ablation.py --csv experiments/attack_ablation.csv
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys
from time import perf_counter

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from tablut_bot.attack import COMPONENTS, make_evaluator  # noqa: E402
from tablut_bot.rules import (  # noqa: E402
    apply_legal_move,
    legal_moves,
    outcome,
    state_key,
)
from tablut_bot.search import choose_move  # noqa: E402

CASTLE_RING = ((3, 4), (5, 4), (4, 3), (4, 5))

INITIAL_BOARD = [
    [".", ".", ".", "A", "A", "A", ".", ".", "."],
    [".", ".", ".", ".", "A", ".", ".", ".", "."],
    [".", ".", ".", ".", "D", ".", ".", ".", "."],
    ["A", ".", ".", ".", "D", ".", ".", ".", "A"],
    ["A", "A", "D", "D", "K", "D", "D", "A", "A"],
    ["A", ".", ".", ".", "D", ".", ".", ".", "A"],
    [".", ".", ".", ".", "D", ".", ".", ".", "."],
    [".", ".", ".", ".", "A", ".", ".", ".", "."],
    [".", ".", ".", "A", "A", "A", ".", ".", "."],
]


def empty_board():
    return [["." for _ in range(9)] for _ in range(9)]


def _board(pieces):
    board = empty_board()
    for (row, col), piece in pieces.items():
        board[row][col] = piece
    return board


# name, board, predicate describing the key move landing square
POSITION_SUITE = [
    (
        "block the one-step edge run",
        _board({(4, 7): "K", (0, 8): "A", (6, 0): "A", (8, 8): "A"}),
        lambda landing: landing == [4, 8],
    ),
    (
        "step into the siege",
        # Three defenders freeze three rays and the stepper itself blocks
        # the fourth, so the only static gain left is the siege step.
        _board({
            (2, 2): "K",
            (2, 1): "D",
            (1, 2): "D",
            (2, 3): "D",
            (0, 0): "A",
            (8, 2): "A",
            (6, 6): "A",
        }),
        lambda landing: abs(landing[0] - 2) + abs(landing[1] - 2) == 1,
    ),
    (
        "deny the castle ring",
        # The defender cross freezes all four escape rays, so the only
        # static gain left is stepping onto the castle ring.
        _board({
            (2, 6): "K",
            (1, 6): "D",
            (3, 6): "D",
            (2, 5): "D",
            (2, 7): "D",
            (8, 4): "A",
            (0, 0): "A",
            (0, 8): "A",
        }),
        lambda landing: tuple(landing) in CASTLE_RING,
    ),
]

# Budgets carry a wide margin over the measured per-move cost of the capped
# depth (depth 2 about 0.4 s, depth 3 about 8 s with the real evaluator), so
# the capped depth always completes and results are reproducible.  A pilot
# with 0.4 s budgets sat exactly at the depth-2 cost and flipped outcomes
# with machine load; its log is archived as attack_ablation_wallclock_log.txt.
# Depth 3 is only affordable as a drill spot check (--deep-drill).
GAME_SETTINGS = [
    {"move_seconds": 1.0, "max_depth": 2},
]
DEEP_SETTING = {"move_seconds": 12.0, "max_depth": 3}
DEEP_VARIANTS = ("full", "no_material", "no_siege", "none")


def midgame_board():
    """Conversion drill start: king in the castle behind a full defender cross.

    Run with ``defender_king=False``: every castle side needs a capture
    against the king before an attacker can stand on it, so finishing the
    four-side surround lies beyond the shallow search horizon and the
    evaluation gradient decides conversion speed.  Earlier full-rule starts
    failed: a boxed fortress drew at the ply cap (every approach square
    hanging), and a king with a free neighbour let the passive baseline king
    step create two one-move escapes at once.  Piece counts differ from the
    opening but are identical across variants.
    """
    return _board({
        (4, 4): "K",
        (3, 4): "D", (5, 4): "D", (4, 3): "D", (4, 5): "D",
        (0, 4): "A", (2, 2): "A", (2, 6): "A", (6, 2): "A", (6, 6): "A",
        (8, 4): "A", (4, 0): "A", (4, 8): "A", (0, 0): "A", (0, 8): "A",
        (8, 0): "A", (8, 8): "A",
    })


STARTS = [
    ("opening", lambda: [list(row) for row in INITIAL_BOARD]),
    ("midgame", midgame_board),
]

MAX_PLIES = 300


def variants():
    yield "full", make_evaluator()
    for name in COMPONENTS:
        kept = [other for other in COMPONENTS if other != name]
        yield f"no_{name}", make_evaluator(kept)
    yield "none", make_evaluator([])


def run_suite():
    rows = []
    evaluators = list(variants())
    for name, evaluate in evaluators:
        passed = 0
        for label, board, is_key in POSITION_SUITE:
            deadline = perf_counter() + 2.0
            move = choose_move(
                board,
                True,
                deadline,
                evaluate,
                order_moves=False,
                max_depth=1,
            )
            if is_key(move[1]):
                passed += 1
            else:
                print(f"  {name}: missed '{label}' with {move}")
        rows.append((name, passed, len(POSITION_SUITE)))
    return rows


def play_game(attacker_eval, move_seconds, max_depth, defender_order, start_board,
              defender_king=True, attacker_order=True, max_plies=MAX_PLIES):
    """One referee-style game: variant attackers vs baseline defenders.

    With ``defender_king=False`` the baseline may not move its king and
    simply plays its first legal non-king move, and the attacker's move
    ordering is disabled: a conversion drill that isolates siege finishing
    from both the escape race and the ordering heuristic (with ordering on,
    even the zero evaluator converts, because approaching the king is
    exactly what the ordering rewards).  The opening games keep full rules,
    the searched baseline and ordering on both sides.
    """
    board = [list(row) for row in start_board]
    seen = set()
    is_attacker = True
    attacker_seconds = 0.0

    for plies in range(max_plies):
        moves = legal_moves(board, is_attacker)
        result = outcome(board, is_attacker, seen, moves)
        if result is not None:
            return result, plies, attacker_seconds
        seen.add(state_key(board, is_attacker))

        if not is_attacker and not defender_king:
            drill_moves = [
                move for move in moves
                if board[move[0][0]][move[0][1]] != "K"
            ] or moves
            move = drill_moves[0]
        else:
            deadline = perf_counter() + move_seconds
            start = perf_counter()
            move = choose_move(
                board,
                is_attacker,
                deadline,
                attacker_eval if is_attacker else None,
                order_moves=attacker_order if is_attacker else defender_order,
                max_depth=max_depth,
                initial_seen=seen,
            )
            if is_attacker:
                attacker_seconds += perf_counter() - start
        board = apply_legal_move(board, move)
        is_attacker = not is_attacker

    return "draw", max_plies, attacker_seconds


def run_self_play(csv_path, defender_order, deep_drill=False):
    rows = []
    for name, evaluate in variants():
        for start_name, start_factory in STARTS:
            for index, setting in enumerate(GAME_SETTINGS):
                winner, plies, seconds = play_game(
                    evaluate,
                    setting["move_seconds"],
                    setting["max_depth"],
                    defender_order,
                    start_factory(),
                    defender_king=(start_name == "opening"),
                    attacker_order=(start_name == "opening"),
                )
                rows.append({
                    "variant": name,
                    "start": start_name,
                    "defender_order": defender_order,
                    "game": index + 1,
                    "move_seconds": setting["move_seconds"],
                    "max_depth": setting["max_depth"],
                    "winner": winner,
                    "plies": plies,
                    "attacker_seconds": round(seconds, 2),
                })
                print(
                    f"  {name:>12} {start_name} game {index + 1}: "
                    f"winner={winner} plies={plies} "
                    f"attacker_time={seconds:.1f}s"
                )
    if deep_drill:
        for name, evaluate in variants():
            if name not in DEEP_VARIANTS:
                continue
            winner, plies, seconds = play_game(
                evaluate,
                DEEP_SETTING["move_seconds"],
                DEEP_SETTING["max_depth"],
                defender_order,
                midgame_board(),
                defender_king=False,
                attacker_order=False,
                max_plies=80,
            )
            rows.append({
                "variant": name,
                "start": "midgame",
                "defender_order": defender_order,
                "game": 1,
                "move_seconds": DEEP_SETTING["move_seconds"],
                "max_depth": DEEP_SETTING["max_depth"],
                "winner": winner,
                "plies": plies,
                "attacker_seconds": round(seconds, 2),
            })
            print(
                f"  {name:>12} midgame deep: "
                f"winner={winner} plies={plies} "
                f"attacker_time={seconds:.1f}s"
            )
    if csv_path:
        path = Path(csv_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"wrote {path}")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite-only", action="store_true")
    parser.add_argument("--csv", default=None)
    parser.add_argument(
        "--defender-order",
        action="store_true",
        help="keep the baseline defender's move ordering on (king-march bot)",
    )
    parser.add_argument(
        "--deep-drill",
        action="store_true",
        help="add a depth-3 drill spot check for four key variants",
    )
    args = parser.parse_args()

    print("Position suite (depth 1, ordering off, key moves found):")
    for name, passed, total in run_suite():
        print(f"  {name:>12}: {passed}/{total}")

    if args.suite_only:
        return

    print(
        "Self-play ablation versus the no-evaluator defender baseline "
        f"(defender ordering {'on' if args.defender_order else 'off'}):"
    )
    run_self_play(args.csv, args.defender_order, args.deep_drill)


if __name__ == "__main__":
    main()
