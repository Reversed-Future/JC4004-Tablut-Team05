"""Tests for the safe Player integration baseline."""

from copy import deepcopy
import unittest

from Team05 import Player
from tablut_bot import is_legal_move

from probe_support import official_board, official_initial_board


class PlayerTests(unittest.TestCase):
    def test_player_can_be_created_without_arguments(self) -> None:
        player = Player()
        self.assertIsNotNone(player)

    def test_attacker_returns_legal_move(self) -> None:
        player = Player()
        board = official_initial_board()
        before = deepcopy(board)

        move = player.play_attacker(board)

        self.assertTrue(is_legal_move(board, True, move))
        self.assertTrue(official_board().make_move(True, move))
        self.assertEqual(board, before)

    def test_defender_returns_legal_move(self) -> None:
        player = Player()
        board = official_initial_board()
        before = deepcopy(board)

        move = player.play_defender(board)

        self.assertTrue(is_legal_move(board, False, move))
        self.assertTrue(official_board().make_move(False, move))
        self.assertEqual(board, before)


if __name__ == "__main__":
    unittest.main()
