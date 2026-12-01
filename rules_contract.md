# Tablut Rules Contract

The official referee in `original/Tablut.py` is the executable source of
truth. This file records the interfaces used by the search and evaluation
modules.

## Board

- The board is a 9 by 9 list of lists of strings.
- `A` is an attacker.
- `D` is a defender.
- `K` is the king.
- `X` is the empty castle.
- `.` is an empty square.
- Rows and columns are zero-based.
- Attackers move first.

## Move Format

```python
[[start_row, start_col], [end_row, end_col]]
```

All four coordinates must be integers.

## Public Interface

```python
def legal_moves(board, is_attacker):
    """Return all legal moves for the specified side."""


def is_legal_move(board, is_attacker, move):
    """Return whether move is legal for the specified side."""


def after_move(board, is_attacker, move):
    """Return a new board after movement and all captures."""


def apply_legal_move(board, move):
    """Apply a move already obtained from legal_moves(), without revalidation."""


def outcome(board, is_attacker_next, seen, available_moves=None):
    """Return 'A', 'D', 'draw', or None."""


def state_key(board, is_attacker_next):
    """Return the board-and-turn repetition key."""
```

The safe player entry point is:

```python
from Team05 import Player

player = Player()
```

`Player.play_attacker()` and `Player.play_defender()` use iterative-deepening
alpha-beta search and return a legal fallback if search fails or times out.

## Invariants

1. `after_move()` must not mutate the supplied board.
2. Successor boards must be independent copies.
3. Captures are resolved after movement.
4. The moved piece cannot be captured during its own move.
5. Terminal checks happen after all captures.
6. Repetition includes both board layout and the side to move.
7. Search history is local to one search path.
8. Every generated move must be accepted by the official referee.
9. `apply_legal_move()` must only be called with a move from `legal_moves()`.
10. `available_moves` may be passed to `outcome()` only when it is the complete
    legal move list for `is_attacker_next`.

## Official Baselines

- [x] A normal one-square attacker move is accepted.
- [x] A diagonal move is rejected.
- [x] The initial position has 80 legal attacker moves.
- [x] The initial position has 56 legal defender moves.
- [x] The castle may be traversed but not occupied.
- [x] Ordinary pieces block movement.
- [x] `is_legal_move()` rejects malformed and illegal moves.
- [x] Normal captures and multiple captures match the referee.
- [x] All special king captures match the referee.
- [x] All terminal and repetition rules match the referee.
- [x] The safe Player returns legal moves for both sides.
- [x] A complete Player-versus-Player game runs in the official referee.
