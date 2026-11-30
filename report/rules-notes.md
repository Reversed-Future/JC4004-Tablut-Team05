# Rules Development Notes

## Scope

This file records evidence for the rules and simulation contribution. It is a
working note and can later supply material for the course report.

## Completed Checks

- A normal one-square attacker move was accepted by the official referee.
- A diagonal attacker move was rejected by the official referee.
- An illegal move left the official board unchanged.
- The official referee increments `rounds_played` before validating a move.

## Legal Move Generation

Implemented `legal_moves(board, is_attacker)` without changing any other
module.

Verified results:

- Initial attacker position: 80 legal moves.
- Initial defender position: 56 legal moves.
- Every generated attacker and defender move was accepted by
  `Tablut.make_move()`.
- Generated moves contained no duplicates.
- The input board was not modified.
- The castle could be crossed but not occupied.
- An ordinary piece stopped further movement along that direction.

## Move Validation

Implemented `is_legal_move()` by normalizing list or tuple coordinates and
comparing them with `legal_moves()`.

Verified rejected inputs:

- Diagonal moves.
- Moves using a piece controlled by the other side.
- Malformed move structures.
- Out-of-bounds coordinates.

## Test Commands

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 probes/verify_legal_moves.py
```
