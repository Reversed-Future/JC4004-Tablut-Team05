"""Attacker evaluation tests for member 3."""

from copy import deepcopy
from pathlib import Path
import sys
from time import perf_counter
import unittest

from tablut_bot.attack import (
    COMPONENTS,
    TERMINAL_ATTACKER_WIN,
    TERMINAL_DEFENDER_WIN,
    attack_components,
    evaluate_attack,
    make_evaluator,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))

from probe_support import official_initial_board


def empty_board():
    return [["." for _ in range(9)] for _ in range(9)]


class AttackEvaluationTests(unittest.TestCase):
    def test_opening_components_match_hand_computed_values(self) -> None:
        components = attack_components(official_initial_board())

        # 16 attackers and 8 defenders: exactly the opening counts.
        self.assertEqual(components["material"], 0.0)
        # No attacker is within two squares of the king yet.
        self.assertEqual(components["siege"], 0.0)
        # Edge distance 4 gives 120 and each ray is blocked by a defender
        # on the first square, four times 20.
        self.assertEqual(components["escape"], 200.0)
        # The king sits in the castle, so the ring term is switched off.
        self.assertEqual(components["castle"], 0.0)
        # Four defenders surround the king in the opening cross.
        self.assertEqual(components["shield"], -120.0)

    def test_evaluation_returns_float_and_keeps_board_unchanged(self) -> None:
        board = official_initial_board()
        before = deepcopy(board)

        value = evaluate_attack(board)

        self.assertIsInstance(value, float)
        self.assertEqual(board, before)

    def test_castle_siege_progress_is_monotonic(self) -> None:
        far_squares = [(0, 0), (0, 8), (8, 0)]
        ring_squares = [(3, 4), (5, 4), (4, 3)]
        scores = []

        for placed in range(4):
            board = empty_board()
            board[4][4] = "K"
            for row, col in ring_squares[:placed]:
                board[row][col] = "A"
            for row, col in far_squares[:3 - placed]:
                board[row][col] = "A"
            scores.append(evaluate_attack(board))

        self.assertTrue(
            all(first < second for first, second in zip(scores, scores[1:])),
            msg=f"siege scores not monotonic: {scores}",
        )

    def test_three_side_surround_gets_a_capture_threat_bonus(self) -> None:
        threatened = empty_board()
        threatened[4][4] = "K"
        for row, col in ((3, 4), (5, 4), (4, 3)):
            threatened[row][col] = "A"

        incomplete = empty_board()
        incomplete[4][4] = "K"
        for row, col in ((3, 4), (5, 4), (8, 0)):
            incomplete[row][col] = "A"

        gap = (
            attack_components(threatened)["siege"]
            - attack_components(incomplete)["siege"]
        )
        self.assertGreater(gap, 250.0)
        self.assertGreater(evaluate_attack(threatened), evaluate_attack(incomplete))

    def test_blocking_an_escape_ray_beats_a_passive_attacker(self) -> None:
        blocking = empty_board()
        blocking[4][6] = "K"
        blocking[4][8] = "A"
        blocking[6][0] = "A"

        passive = empty_board()
        passive[4][6] = "K"
        passive[0][0] = "A"
        passive[6][0] = "A"

        self.assertGreater(evaluate_attack(blocking), evaluate_attack(passive))

    def test_hanging_adjacent_attacker_gets_no_siege_bonus(self) -> None:
        hanging = empty_board()
        hanging[4][4] = "K"
        hanging[3][4] = "A"
        hanging[3][3] = "D"
        hanging[4][5] = "D"

        supported = empty_board()
        supported[4][4] = "K"
        supported[3][4] = "A"
        supported[3][3] = "D"
        supported[6][5] = "A"

        # The defender on (4,5) can slide to (3,5) and sandwich the attacker
        # against the defender on (3,3); with column 5 blocked it cannot.
        self.assertEqual(attack_components(hanging)["siege"], 0.0)
        self.assertEqual(attack_components(supported)["siege"], 140.0)

    def test_ordinary_square_siege_respects_opposite_side_geometry(self) -> None:
        # King on an ordinary square needs two opposite attackers.  A
        # perpendicular pair must not out-score a single supported attacker
        # (that plateau drew a 300-ply self-play game), while an opposite
        # pair earns completion credit and drops the one-move-short bonus.
        single = empty_board()
        single[4][6] = "K"
        single[3][6] = "A"
        single[0][0] = "A"
        perpendicular = empty_board()
        perpendicular[4][6] = "K"
        perpendicular[3][6] = "A"
        perpendicular[4][5] = "A"
        perpendicular[0][0] = "A"
        opposite = empty_board()
        opposite[4][6] = "K"
        opposite[3][6] = "A"
        opposite[5][6] = "A"
        opposite[0][0] = "A"

        self.assertEqual(attack_components(single)["siege"], 390.0)
        self.assertEqual(attack_components(perpendicular)["siege"], 390.0)
        self.assertEqual(attack_components(opposite)["siege"], 280.0)

    def test_multi_escape_penalty_near_the_edge(self) -> None:
        covered = empty_board()
        covered[4][2] = "K"
        covered[7][2] = "A"
        covered[0][8] = "A"

        uncovered = empty_board()
        uncovered[4][2] = "K"
        uncovered[7][8] = "A"
        uncovered[0][8] = "A"

        gap = (
            attack_components(covered)["escape"]
            - attack_components(uncovered)["escape"]
        )
        # Two fewer free squares on the south ray (180), the block bonus
        # (60) and one fewer fully open ray near the edge (120).
        self.assertEqual(gap, 360.0)
        self.assertGreater(evaluate_attack(covered), evaluate_attack(uncovered))

    def test_castle_ring_control_beats_an_off_ring_attacker(self) -> None:
        on_ring = empty_board()
        on_ring[1][4] = "K"
        on_ring[3][4] = "A"
        on_ring[6][0] = "A"

        off_ring = empty_board()
        off_ring[1][4] = "K"
        off_ring[3][0] = "A"
        off_ring[6][0] = "A"

        self.assertGreater(evaluate_attack(on_ring), evaluate_attack(off_ring))

    def test_defender_shield_next_to_the_king_lowers_the_score(self) -> None:
        shielded = empty_board()
        shielded[2][2] = "K"
        shielded[1][2] = "D"
        shielded[5][5] = "A"
        shielded[6][0] = "A"

        distant = empty_board()
        distant[2][2] = "K"
        distant[0][2] = "D"
        distant[5][5] = "A"
        distant[6][0] = "A"

        self.assertEqual(attack_components(shielded)["shield"], -30.0)
        self.assertEqual(attack_components(distant)["shield"], 0.0)

        doubled = empty_board()
        doubled[2][2] = "K"
        for row, col in ((1, 2), (2, 3)):
            doubled[row][col] = "D"
        doubled[5][5] = "A"
        doubled[6][0] = "A"
        self.assertEqual(attack_components(doubled)["shield"], -60.0)

    def test_terminal_boards_receive_extreme_scores(self) -> None:
        king_captured = empty_board()
        for row, col in ((0, 0), (1, 1), (2, 2)):
            king_captured[row][col] = "A"

        last_attacker = empty_board()
        last_attacker[2][2] = "K"
        last_attacker[6][6] = "A"

        self.assertEqual(evaluate_attack(king_captured), TERMINAL_ATTACKER_WIN)
        self.assertEqual(evaluate_attack(last_attacker), TERMINAL_DEFENDER_WIN)

    def test_make_evaluator_selects_components(self) -> None:
        board = official_initial_board()

        self.assertEqual(make_evaluator([])(board), 0.0)
        self.assertEqual(make_evaluator()(board), evaluate_attack(board))
        self.assertEqual(
            make_evaluator(["material"])(board),
            attack_components(board)["material"],
        )
        self.assertEqual(
            sum(make_evaluator([name])(board) for name in COMPONENTS),
            evaluate_attack(board),
        )
        with self.assertRaises(ValueError):
            make_evaluator(["nonsense"])

    def test_evaluation_is_fast_enough_for_search_leaves(self) -> None:
        board = official_initial_board()
        start = perf_counter()

        for _ in range(2000):
            evaluate_attack(board)

        elapsed = perf_counter() - start
        self.assertLess(elapsed, 1.0, msg=f"2000 evaluations took {elapsed:.3f}s")


if __name__ == "__main__":
    unittest.main()
