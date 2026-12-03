"""Unit tests for the Hangman game logic (Task 1)."""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hangman import GALLOWS, MAX_WRONG_GUESSES, WORDS, HangmanGame


class HangmanGameTests(unittest.TestCase):
    def setUp(self) -> None:
        self.game = HangmanGame(word="python")

    def test_word_list_has_five_words(self) -> None:
        self.assertEqual(len(WORDS), 5)
        self.assertTrue(all(word.isalpha() and word.islower() for word in WORDS))

    def test_random_word_comes_from_list(self) -> None:
        game = HangmanGame(rng=random.Random(42))
        self.assertIn(game.word, WORDS)

    def test_correct_guess_reveals_letters(self) -> None:
        message = self.game.guess("p")
        self.assertIn("Good guess", message)
        self.assertEqual(self.game.display_word(), "p _ _ _ _ _")
        self.assertEqual(self.game.wrong_guesses, 0)

    def test_wrong_guess_costs_a_turn(self) -> None:
        message = self.game.guess("x")
        self.assertIn("not in the word", message)
        self.assertEqual(self.game.wrong_guesses, 1)
        self.assertEqual(self.game.remaining, MAX_WRONG_GUESSES - 1)
        self.assertEqual(self.game.wrong_letters, ["x"])

    def test_repeated_guess_is_free(self) -> None:
        self.game.guess("x")
        message = self.game.guess("x")
        self.assertIn("already guessed", message)
        self.assertEqual(self.game.wrong_guesses, 1)

    def test_invalid_input_is_free(self) -> None:
        for bad in ("", "ab", "7", "!", "  "):
            message = self.game.guess(bad)
            self.assertIn("single letter", message)
        self.assertEqual(self.game.wrong_guesses, 0)
        self.assertEqual(self.game.guessed, [])

    def test_guess_is_case_insensitive(self) -> None:
        self.game.guess("P")
        self.assertEqual(self.game.display_word(), "p _ _ _ _ _")

    def test_win_when_all_letters_guessed(self) -> None:
        for letter in "python":
            self.game.guess(letter)
        self.assertTrue(self.game.is_won)
        self.assertTrue(self.game.is_over)
        self.assertFalse(self.game.is_lost)

    def test_lose_after_six_wrong_guesses(self) -> None:
        for letter in "abcdfg":  # none of these are in "python"
            self.game.guess(letter)
        self.assertTrue(self.game.is_lost)
        self.assertTrue(self.game.is_over)
        self.assertEqual(self.game.remaining, 0)

    def test_no_guesses_after_game_over(self) -> None:
        for letter in "python":
            self.game.guess(letter)
        message = self.game.guess("z")
        self.assertIn("already over", message)
        self.assertEqual(self.game.wrong_guesses, 0)

    def test_gallows_has_a_stage_per_wrong_guess(self) -> None:
        self.assertEqual(len(GALLOWS), MAX_WRONG_GUESSES + 1)
        self.assertEqual(self.game.gallows(), GALLOWS[0])
        self.game.guess("x")
        self.assertEqual(self.game.gallows(), GALLOWS[1])


if __name__ == "__main__":
    unittest.main()
