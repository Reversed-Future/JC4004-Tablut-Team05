"""Search and time-management tests for member 2."""

from copy import deepcopy
from pathlib import Path
import sys
from time import perf_counter
import unittest

from Team05 import Player
from tablut_bot import after_move, is_legal_move, outcome, state_key
from tablut_bot.search import choose_move

sys.path.insert(0, str(Path(__file__).resolve().parent))

from probe_support import official_initial_board


def empty_board():
    return [["." for _ in range(9)] for _ in range(9)]


class SearchTests(unittest.TestCase):
    def test_attacker_takes_an_immediate_king_capture(self) -> None:
        board = empty_board()
        board[2][2] = "K"
        board[2][1] = "A"
        board[2][8] = "A"
        deadline = perf_counter() + 0.5

        move = choose_move(board, True, deadline)

        child = after_move(board, True, move)
        self.assertNotIn("K", [piece for line in child for piece in line])

    def test_defender_takes_an_immediate_edge_win(self) -> None:
        board = empty_board()
        board[2][2] = "K"
        board[6][6] = "A"
        board[7][7] = "A"
        deadline = perf_counter() + 0.5

        move = choose_move(board, False, deadline)

        child = after_move(board, False, move)
        self.assertTrue(
            any(
                row in (0, 8) or col in (0, 8)
                for row, line in enumerate(child)
                for col, piece in enumerate(line)
                if piece == "K"
            )
        )

    def test_attacker_blocks_an_immediate_king_escape(self) -> None:
        board = empty_board()
        board[2][2] = "K"
        for row, col in ((2, 1), (2, 3), (3, 2)):
            board[row][col] = "D"
        board[1][6] = "A"
        board[7][7] = "A"
        deadline = perf_counter() + 1.0

        move = choose_move(board, True, deadline)

        self.assertEqual(move, [[1, 6], [1, 2]])

    def test_defender_avoids_an_immediate_capture(self) -> None:
        board = empty_board()
        board[3][3] = "K"
        board[3][1] = "A"
        board[6][3] = "A"
        deadline = perf_counter() + 1.0

        move = choose_move(board, False, deadline)

        child = after_move(board, False, move)
        reply = after_move(child, True, [[6, 3], [3, 3]])
        self.assertIn("K", [piece for line in reply for piece in line])

    def test_expired_deadline_returns_a_legal_move_quickly(self) -> None:
        board = official_initial_board()
        start = perf_counter()

        move = choose_move(board, True, start - 1.0)

        self.assertLess(perf_counter() - start, 1.0)
        self.assertTrue(is_legal_move(board, True, move))

    def test_search_does_not_mutate_the_input_board(self) -> None:
        board = official_initial_board()
        before = deepcopy(board)
        deadline = perf_counter() + 0.5

        choose_move(board, True, deadline)

        self.assertEqual(board, before)

    def test_both_sides_return_valid_move_shapes(self) -> None:
        board = official_initial_board()
        deadline = perf_counter() + 0.5

        for is_attacker in (True, False):
            with self.subTest(is_attacker=is_attacker):
                move = choose_move(board, is_attacker, deadline)
                self.assertEqual(len(move), 2)
                self.assertEqual(len(move[0]), 2)
                self.assertEqual(len(move[1]), 2)
                self.assertTrue(is_legal_move(board, is_attacker, move))

    def test_search_does_not_mix_up_repetition_histories(self) -> None:
        board = empty_board()
        board[4][4] = "K"
        board[3][4] = "A"
        board[5][4] = "A"
        board[0][0] = "A"
        board[8][8] = "A"
        deadline = perf_counter() + 1.0

        move = choose_move(board, True, deadline)
        child = after_move(board, True, move)

        self.assertIsNone(outcome(child, False, set()))

    def test_public_player_uses_search_for_immediate_attacker_win(self) -> None:
        board = empty_board()
        board[2][2] = "K"
        board[2][1] = "A"
        board[2][8] = "A"

        child = after_move(board, True, Player().play_attacker(deepcopy(board)))

        self.assertNotIn("K", [piece for line in child for piece in line])

    def test_public_player_uses_search_for_immediate_defender_win(self) -> None:
        board = empty_board()
        board[2][2] = "K"
        board[6][6] = "A"
        board[7][7] = "A"

        child = after_move(board, False, Player().play_defender(deepcopy(board)))

        self.assertTrue(
            any(
                row in (0, 8) or col in (0, 8)
                for row, line in enumerate(child)
                for col, piece in enumerate(line)
                if piece == "K"
            )
        )

    def test_player_deducts_time_and_falls_back_when_exhausted(self) -> None:
        board = official_initial_board()
        player = Player()
        before = player.remaining_seconds

        move = player.play_attacker(deepcopy(board))

        self.assertLess(player.remaining_seconds, before)
        self.assertTrue(is_legal_move(board, True, move))

        player.remaining_seconds = 0.0
        exhausted_move = player.play_attacker(deepcopy(board))
        self.assertTrue(is_legal_move(board, True, exhausted_move))

    def test_player_remembers_positions_across_turns(self) -> None:
        board = official_initial_board()
        player = Player()

        player.play_attacker(deepcopy(board))

        self.assertIn(state_key(board, True), player.seen_positions)


if __name__ == "__main__":
    unittest.main()
