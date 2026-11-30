"""Capture tests checked against the official Tablut referee."""

from copy import deepcopy
import unittest

from tablut_bot import after_move

from probe_support import official_board


def empty_board():
    return [["." for _ in range(9)] for _ in range(9)]


def official_after(board, is_attacker, move):
    game = official_board()
    game.board = deepcopy(board)
    if not game.make_move(is_attacker, move):
        raise AssertionError(f"official referee rejected {move}")
    return game.board


class CaptureTests(unittest.TestCase):
    def assert_matches_referee(self, board, is_attacker, move) -> list:
        result = after_move(board, is_attacker, move)
        self.assertEqual(result, official_after(board, is_attacker, move))
        return result

    def test_attacker_captures_defender(self) -> None:
        board = empty_board()
        board[4][0] = "A"
        board[4][2] = "D"
        board[4][3] = "A"

        result = self.assert_matches_referee(
            board,
            True,
            [[4, 0], [4, 1]],
        )

        self.assertEqual(result[4][1], "A")
        self.assertEqual(result[4][2], ".")

    def test_defender_captures_attacker(self) -> None:
        board = empty_board()
        board[4][0] = "D"
        board[4][2] = "A"
        board[4][3] = "D"

        result = self.assert_matches_referee(
            board,
            False,
            [[4, 0], [4, 1]],
        )

        self.assertEqual(result[4][1], "D")
        self.assertEqual(result[4][2], ".")

    def test_king_captures_attacker(self) -> None:
        board = empty_board()
        board[4][0] = "K"
        board[4][2] = "A"
        board[4][3] = "D"

        result = self.assert_matches_referee(
            board,
            False,
            [[4, 0], [4, 1]],
        )

        self.assertEqual(result[4][1], "K")
        self.assertEqual(result[4][2], ".")

    def test_empty_castle_can_capture_with_attacker(self) -> None:
        board = empty_board()
        board[4][1] = "A"
        board[4][3] = "D"
        board[4][4] = "X"

        result = self.assert_matches_referee(
            board,
            True,
            [[4, 1], [4, 2]],
        )

        self.assertEqual(result[4][2], "A")
        self.assertEqual(result[4][3], ".")

    def test_empty_castle_can_capture_with_defender(self) -> None:
        board = empty_board()
        board[4][1] = "D"
        board[4][3] = "A"
        board[4][4] = "X"

        result = self.assert_matches_referee(
            board,
            False,
            [[4, 1], [4, 2]],
        )

        self.assertEqual(result[4][2], "D")
        self.assertEqual(result[4][3], ".")

    def test_one_move_can_capture_multiple_pieces(self) -> None:
        board = empty_board()
        board[4][0] = "A"
        board[3][1] = "D"
        board[2][1] = "A"
        board[5][1] = "D"
        board[6][1] = "A"
        board[4][2] = "D"
        board[4][3] = "A"

        result = self.assert_matches_referee(
            board,
            True,
            [[4, 0], [4, 1]],
        )

        self.assertEqual(result[3][1], ".")
        self.assertEqual(result[5][1], ".")
        self.assertEqual(result[4][2], ".")

    def test_moved_piece_cannot_be_captured_during_its_move(self) -> None:
        board = empty_board()
        board[4][0] = "A"
        board[3][1] = "D"
        board[5][1] = "D"

        result = self.assert_matches_referee(
            board,
            True,
            [[4, 0], [4, 1]],
        )

        self.assertEqual(result[4][1], "A")

    def test_king_in_castle_needs_four_attackers(self) -> None:
        board = empty_board()
        board[4][4] = "K"
        board[3][4] = "A"
        board[5][4] = "A"
        board[4][5] = "A"
        board[4][1] = "A"

        result = self.assert_matches_referee(
            board,
            True,
            [[4, 1], [4, 3]],
        )

        self.assertEqual(result[4][4], ".")

    def test_king_adjacent_to_castle_needs_three_attackers(self) -> None:
        board = empty_board()
        board[4][3] = "K"
        board[4][4] = "X"
        board[3][3] = "A"
        board[5][3] = "A"
        board[4][1] = "A"

        result = self.assert_matches_referee(
            board,
            True,
            [[4, 1], [4, 2]],
        )

        self.assertEqual(result[4][3], ".")

    def test_king_away_from_castle_is_captured_by_two_attackers(self) -> None:
        board = empty_board()
        board[2][2] = "K"
        board[2][0] = "A"
        board[2][3] = "A"

        result = self.assert_matches_referee(
            board,
            True,
            [[2, 0], [2, 1]],
        )

        self.assertEqual(result[2][2], ".")

    def test_special_defender_next_to_surrounded_king_is_captured(self) -> None:
        board = empty_board()
        board[4][4] = "K"
        board[3][4] = "D"
        board[5][4] = "A"
        board[4][3] = "A"
        board[4][5] = "A"
        board[2][3] = "A"

        result = self.assert_matches_referee(
            board,
            True,
            [[2, 3], [2, 4]],
        )

        self.assertEqual(result[3][4], ".")
        self.assertEqual(result[4][4], "K")


if __name__ == "__main__":
    unittest.main()
