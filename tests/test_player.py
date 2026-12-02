"""Tests for the safe Player integration baseline."""

from copy import deepcopy
import unittest
from unittest.mock import patch

from Team05 import Player
from tablut_bot import is_legal_move
from tablut_bot.attack import evaluate_attack
from tablut_bot.defense import evaluate_defense

from probe_support import official_board, official_initial_board


class PlayerTests(unittest.TestCase):
    def test_public_methods_pass_the_matching_scorer_to_search(self) -> None:
        player = Player()
        board = official_initial_board()
        with patch("tablut_bot.player.choose_move", autospec=True) as search:
            for callback, side, scorer in (
                (player.play_attacker, True, evaluate_attack),
                (player.play_defender, False, evaluate_defense),
            ):
                with self.subTest(attacking=side):
                    search.reset_mock()
                    self.assertIs(callback(board), search.return_value)
                    search.assert_called_once()
                    self.assertIs(search.call_args.args[1], side)
                    self.assertIs(search.call_args.args[3], scorer)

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
