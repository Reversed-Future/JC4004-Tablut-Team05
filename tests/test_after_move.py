"""Tests for the movement portion of after_move()."""

from copy import deepcopy
import unittest

from tablut_bot import after_move, apply_legal_move, legal_moves
from tablut_bot.rules import _move_without_captures

from probe_support import official_board, official_initial_board


def empty_board():
    return [["." for _ in range(9)] for _ in range(9)]


class MoveWithoutCapturesTests(unittest.TestCase):
    def test_normal_attacker_move(self) -> None:
        board = official_initial_board()
        expected = deepcopy(board)
        expected[0][3] = "."
        expected[0][2] = "A"

        result = _move_without_captures(board, [[0, 3], [0, 2]])

        self.assertEqual(result, expected)

    def test_input_board_is_not_modified(self) -> None:
        board = official_initial_board()
        before = deepcopy(board)

        _move_without_captures(board, [[0, 3], [0, 2]])

        self.assertEqual(board, before)

    def test_king_leaving_center_leaves_castle(self) -> None:
        board = empty_board()
        board[4][4] = "K"

        result = _move_without_captures(board, [[4, 4], [3, 4]])

        self.assertEqual(result[4][4], "X")
        self.assertEqual(result[3][4], "K")

    def test_returned_board_is_independent(self) -> None:
        board = official_initial_board()
        result = _move_without_captures(board, [[0, 3], [0, 2]])

        result[0][2] = "D"

        self.assertEqual(board[0][2], ".")
        self.assertEqual(board[0][3], "A")


class AfterMoveTests(unittest.TestCase):
    def test_illegal_move_raises_value_error(self) -> None:
        board = official_initial_board()
        with self.assertRaises(ValueError):
            after_move(board, True, [[0, 3], [1, 2]])

    def test_all_initial_attacker_moves_match_referee(self) -> None:
        board = official_initial_board()

        for move in legal_moves(board, True):
            with self.subTest(move=move):
                official = official_board()
                self.assertTrue(official.make_move(True, move), move)
                self.assertEqual(after_move(board, True, move), official.board)

    def test_all_initial_defender_moves_match_referee(self) -> None:
        board = official_initial_board()

        for move in legal_moves(board, False):
            with self.subTest(move=move):
                official = official_board()
                self.assertTrue(official.make_move(False, move), move)
                self.assertEqual(after_move(board, False, move), official.board)

    def test_apply_legal_move_matches_validated_transition(self) -> None:
        board = official_initial_board()

        for is_attacker in (True, False):
            for move in legal_moves(board, is_attacker):
                with self.subTest(is_attacker=is_attacker, move=move):
                    self.assertEqual(
                        apply_legal_move(board, move),
                        after_move(board, is_attacker, move),
                    )


if __name__ == "__main__":
    unittest.main()
