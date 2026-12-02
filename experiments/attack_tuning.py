"""Siege-weight sensitivity check for member 3 (passive baseline).

Scales the three siege weights by a factor and measures (a) the position
suite and (b) conversion speed against the passive no-evaluator defender
at 0.6 s / depth 6 from both start positions.  The default scale is 1.0;
candidates 1.4 and 0.7 test whether the siege idea is under- or over-paid.
Weights are only adopted if a candidate clearly beats the default on both
starts without losing suite positions.

Run after any other time-controlled experiment has finished (wall-clock
deadlines make concurrent runs incomparable):

    python experiments/attack_tuning.py
"""

from __future__ import annotations

import csv
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "experiments"))

import tablut_bot.attack as attack  # noqa: E402
from attack_ablation import STARTS, play_game, run_suite  # noqa: E402

SIEGE_WEIGHTS = (
    "WEIGHT_SIEGE_ADJACENT",
    "WEIGHT_SIEGE_THREAT",
    "WEIGHT_SIEGE_NEAR",
)
SCALES = (1.0, 1.4, 0.7)
# Depth 2 with a wide margin: deterministic, matches the main grid.
SETTING = {"move_seconds": 1.0, "max_depth": 2}


def main():
    defaults = {name: getattr(attack, name) for name in SIEGE_WEIGHTS}
    rows = []
    for scale in SCALES:
        for name, value in defaults.items():
            setattr(attack, name, value * scale)
        suite = dict((name, passed) for name, passed, _ in run_suite())
        full_suite = suite["full"]
        for start_name, start_factory in STARTS:
            winner, plies, seconds = play_game(
                attack.evaluate_attack,
                SETTING["move_seconds"],
                SETTING["max_depth"],
                False,
                start_factory(),
                defender_king=(start_name == "opening"),
                attacker_order=(start_name == "opening"),
            )
            rows.append({
                "scale": scale,
                "start": start_name,
                "suite_full": f"{full_suite}/3",
                "winner": winner,
                "plies": plies,
                "attacker_seconds": round(seconds, 2),
            })
            print(
                f"scale={scale:.1f} {start_name}: suite full {full_suite}/3, "
                f"winner={winner} plies={plies} ({seconds:.1f}s)"
            )
    for name, value in defaults.items():
        setattr(attack, name, value)

    out = PROJECT_ROOT / "experiments" / "attack_tuning.csv"
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()