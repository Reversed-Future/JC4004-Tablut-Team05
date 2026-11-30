"""Safe Player baseline backed by the pure rules module."""

from tablut_bot.rules import legal_moves


class Player:
    """Return the first legal move when no search strategy is configured."""

    def __init__(self):
        pass

    @staticmethod
    def _fallback_move(board, is_attacker):
        moves = legal_moves(board, is_attacker)
        if not moves:
            raise RuntimeError("No legal move is available")
        return [list(moves[0][0]), list(moves[0][1])]

    def play_attacker(self, board):
        return self._fallback_move(board, True)

    def play_defender(self, board):
        return self._fallback_move(board, False)
