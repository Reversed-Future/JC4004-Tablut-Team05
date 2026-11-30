"""Tests for the team's pure Tablut rules implementation."""

from copy import deepcopy
import unittest

from tablut_bot import is_legal_move, legal_moves

from probe_support import official_board, official_initial_board


def empty_board():
    return [["." for _ in range(9)] for _ in range(9)]


class LegalMoveTests(unittest.TestCase):
    def test_initial_attacker_move_count(self) -> None:
        board = official_initial_board()
        self.assertEqual(len(legal_moves(board, True)), 80)

    def test_initial_defender_move_count(self) -> None:
        board = official_initial_board()
        self.assertEqual(len(legal_moves(board, False)), 56)

    def test_every_generated_attacker_move_is_accepted(self) -> None:
        board = official_initial_board()
        for move in legal_moves(board, True):
            self.assertTrue(official_board().make_move(True, move), move)

    def test_every_generated_defender_move_is_accepted(self) -> None:
        board = official_initial_board()
        for move in legal_moves(board, False):
            self.assertTrue(official_board().make_move(False, move), move)

    def test_diagonal_move_is_not_generated(self) -> None:
        board = official_initial_board()
        self.assertNotIn([[0, 3], [1, 2]], legal_moves(board, True))

    def test_legal_move_generation_does_not_mutate_board(self) -> None:
        board = official_initial_board()
        before = deepcopy(board)
        legal_moves(board, True)
        self.assertEqual(board, before)

    def test_generated_moves_are_unique(self) -> None:
        board = official_initial_board()
        for is_attacker in (True, False):
            moves = legal_moves(board, is_attacker)
            unique_moves = {
                (tuple(move[0]), tuple(move[1]))
                for move in moves
            }
            self.assertEqual(len(moves), len(unique_moves))

    def test_castle_can_be_crossed_but_not_occupied(self) -> None:
        board = empty_board()
        board[4][0] = "A"
        board[4][4] = "X"

        moves = legal_moves(board, True)

        self.assertIn([[4, 0], [4, 3]], moves)
        self.assertIn([[4, 0], [4, 5]], moves)
        self.assertNotIn([[4, 0], [4, 4]], moves)

    def test_ordinary_piece_blocks_movement(self) -> None:
        board = empty_board()
        board[4][0] = "A"
        board[4][3] = "D"

        moves = legal_moves(board, True)

        self.assertIn([[4, 0], [4, 1]], moves)
        self.assertIn([[4, 0], [4, 2]], moves)
        self.assertNotIn([[4, 0], [4, 3]], moves)
        self.assertNotIn([[4, 0], [4, 4]], moves)


class LegalMoveValidationTests(unittest.TestCase):
    def test_legal_move_is_accepted(self) -> None:
        board = official_initial_board()
        self.assertTrue(is_legal_move(board, True, [[0, 3], [0, 2]]))

    def test_tuple_move_is_supported(self) -> None:
        board = official_initial_board()
        self.assertTrue(is_legal_move(board, True, ((0, 3), (0, 2))))

    def test_diagonal_move_is_rejected(self) -> None:
        board = official_initial_board()
        self.assertFalse(is_legal_move(board, True, [[0, 3], [1, 2]]))

    def test_wrong_side_piece_is_rejected(self) -> None:
        board = empty_board()
        board[0][0] = "A"
        self.assertFalse(is_legal_move(board, False, [[0, 0], [0, 1]]))

    def test_malformed_move_is_rejected(self) -> None:
        board = official_initial_board()
        malformed_moves = (
            None,
            [[0, 3]],
            [[0, 3], [0]],
            "not-a-move",
        )
        for move in malformed_moves:
            with self.subTest(move=move):
                self.assertFalse(is_legal_move(board, True, move))

    def test_out_of_bounds_move_is_rejected(self) -> None:
        board = official_initial_board()
        self.assertFalse(is_legal_move(board, True, [[0, 3], [-1, 3]]))


if __name__ == "__main__":
    unittest.main()
