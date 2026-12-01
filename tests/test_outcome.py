"""Tests for terminal and repetition outcomes."""

import unittest

from tablut_bot import outcome, state_key

from probe_support import official_initial_board


def empty_board():
    return [["." for _ in range(9)] for _ in range(9)]


class OutcomeTests(unittest.TestCase):
    def test_attackers_win_when_king_is_gone(self) -> None:
        board = empty_board()
        board[0][0] = "A"
        board[8][8] = "A"

        self.assertEqual(outcome(board, False, set()), "A")

    def test_defenders_win_when_king_reaches_edge(self) -> None:
        board = empty_board()
        board[4][0] = "K"
        board[0][0] = "A"
        board[8][8] = "A"

        self.assertEqual(outcome(board, True, set()), "D")

    def test_defenders_win_with_fewer_than_two_attackers(self) -> None:
        board = empty_board()
        board[4][4] = "K"
        board[0][0] = "A"

        self.assertEqual(outcome(board, True, set()), "D")

    def test_draw_when_side_to_move_has_no_legal_move(self) -> None:
        board = empty_board()
        board[1][1] = "K"
        board[0][1] = "A"
        board[1][0] = "A"
        board[1][2] = "A"
        board[2][1] = "A"

        self.assertEqual(outcome(board, False, set()), "draw")

    def test_precomputed_empty_move_list_is_draw(self) -> None:
        board = empty_board()
        board[1][1] = "K"
        board[0][1] = "A"
        board[1][0] = "A"
        board[1][2] = "A"
        board[2][1] = "A"

        self.assertEqual(outcome(board, False, set(), []), "draw")

    def test_repeated_board_and_turn_is_draw(self) -> None:
        board = official_initial_board()
        seen = {state_key(board, True)}

        self.assertEqual(outcome(board, True, seen), "draw")

    def test_same_board_with_other_turn_is_not_repetition(self) -> None:
        board = official_initial_board()
        seen = {state_key(board, False)}

        self.assertIsNone(outcome(board, True, seen))

    def test_unfinished_opening_returns_none(self) -> None:
        board = official_initial_board()

        self.assertIsNone(outcome(board, True, set()))


if __name__ == "__main__":
    unittest.main()
