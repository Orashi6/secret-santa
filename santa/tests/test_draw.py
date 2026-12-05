from __future__ import annotations

import random
import unittest

from bot.draw import CODE_ALPHABET, generate_assignments, generate_game_code


class TestDrawAlgorithm(unittest.TestCase):
    def test_requires_at_least_two_participants(self) -> None:
        with self.assertRaises(ValueError):
            generate_assignments([])
        with self.assertRaises(ValueError):
            generate_assignments([101])

    def test_rejects_duplicate_participants(self) -> None:
        with self.assertRaises(ValueError):
            generate_assignments([1, 2, 1])

    def test_two_participants_swap(self) -> None:
        result = generate_assignments([10, 20], rng=random.Random(42))
        self.assertEqual(result, {10: 20, 20: 10})

    def test_derangement_and_single_cycle_properties(self) -> None:
        rng = random.Random(12345)
        for size in (3, 4, 5, 10, 25):
            user_ids = list(range(1000, 1000 + size))
            for _ in range(30):
                assignments = generate_assignments(user_ids, rng=rng)
                self.assertEqual(set(assignments.keys()), set(user_ids))
                self.assertEqual(set(assignments.values()), set(user_ids))

                # Nobody gets themselves and no 2-cycles for size >= 3
                for santa, recipient in assignments.items():
                    self.assertNotEqual(santa, recipient)
                    self.assertNotEqual(assignments[recipient], santa)

                # Single cycle traverses all participants
                visited = set()
                curr = user_ids[0]
                for _ in range(size):
                    self.assertNotIn(curr, visited)
                    visited.add(curr)
                    curr = assignments[curr]
                self.assertEqual(curr, user_ids[0])
                self.assertEqual(len(visited), size)

    def test_game_code_format(self) -> None:
        code = generate_game_code()
        self.assertEqual(len(code), 6)
        self.assertTrue(all(ch in CODE_ALPHABET for ch in code))


if __name__ == "__main__":
    unittest.main()
