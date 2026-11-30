# Tablut Rules Workspace

This workspace separates the teacher's official files from the team's rules
implementation.

## File ownership

- `original/`: reference files copied from the teacher; do not edit.
- `tablut_bot/rules.py`: write the rules implementation here.
- `tests/test_rules.py`: write rules tests here.
- `probes/`: exploratory scripts that call the official referee.
- `rules_contract.md`: shared interface agreement with the other modules.
- `report/rules-notes.md`: personal notes and report evidence.

## Commands

Run the official-referee probe:

```bash
python3 probes/probe_rules.py
```

Run the rules tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

After implementing `legal_moves`, compare every opening move with the official
referee:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 probes/verify_legal_moves.py
```

Compare a complete generated playout with the official referee:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 probes/verify_after_move.py
```

Run a complete referee-controlled game using the safe Team 05 entry point:

```bash
PYTHONPATH=original:. PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
from Tablut import Tablut
from Team05 import Player

game = Tablut()
game.play(Player(), Player())
print("winner:", game.winner)
PY
```
