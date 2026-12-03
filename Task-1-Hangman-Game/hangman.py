"""Hangman Game — CodeAlpha Python Internship, Task 1.

A classic text-based Hangman game played in the console. The program
picks a word at random from a small built-in list, and the player
guesses one letter at a time. Six incorrect guesses end the game;
guess every letter of the word to win.

Concepts used: ``random``, ``while`` loops, ``if``/``else``, strings
and lists.

Usage:
    python hangman.py          # play interactively
    python hangman.py --demo   # scripted, non-interactive demo game
"""

from __future__ import annotations

import argparse
import random
import sys

# The five predefined words the game chooses from (per the task spec).
WORDS: list[str] = ["python", "hangman", "developer", "keyboard", "galaxy"]

MAX_WRONG_GUESSES = 6

# ASCII gallows, one stage per wrong guess (stage 0 = empty gallows).
GALLOWS: list[str] = [
    """
      +---+
      |   |
          |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
      |   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     /    |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     / \\  |
          |
    =========
    """,
]


class HangmanGame:
    """All Hangman game state and rules, with no console I/O.

    Keeping the logic in a class (separate from ``input``/``print``)
    makes every rule unit-testable: create a game with a fixed word,
    feed it guesses, and assert on the results.
    """

    def __init__(self, word: str | None = None, rng: random.Random | None = None) -> None:
        rng = rng or random.Random()
        self.word: str = (word or rng.choice(WORDS)).lower()
        self.max_wrong: int = MAX_WRONG_GUESSES
        self.guessed: list[str] = []  # every accepted letter, in order
        self.wrong_guesses: int = 0

    # -- state helpers -------------------------------------------------
    @property
    def wrong_letters(self) -> list[str]:
        """Guessed letters that are not in the word."""
        return [letter for letter in self.guessed if letter not in self.word]

    @property
    def remaining(self) -> int:
        """Incorrect guesses still available."""
        return self.max_wrong - self.wrong_guesses

    @property
    def is_won(self) -> bool:
        """True when every letter of the word has been guessed."""
        return all(letter in self.guessed for letter in self.word)

    @property
    def is_lost(self) -> bool:
        """True when the wrong-guess limit has been reached."""
        return self.wrong_guesses >= self.max_wrong

    @property
    def is_over(self) -> bool:
        return self.is_won or self.is_lost

    def display_word(self) -> str:
        """The word with unguessed letters hidden, e.g. ``p _ t _ _ n``."""
        return " ".join(
            letter if letter in self.guessed else "_" for letter in self.word
        )

    def gallows(self) -> str:
        """ASCII art for the current number of wrong guesses."""
        return GALLOWS[min(self.wrong_guesses, self.max_wrong)]

    # -- gameplay ------------------------------------------------------
    def guess(self, raw: str) -> str:
        """Apply one guess and return a short status message.

        Handles every awkward input gracefully: empty input, more than
        one character, non-letters and repeated letters never cost the
        player a turn.
        """
        if self.is_over:
            return "The game is already over."
        letter = raw.strip().lower()
        if len(letter) != 1 or not letter.isalpha():
            return "Please enter a single letter (a-z)."
        if letter in self.guessed:
            return f"You already guessed '{letter}'. Try another letter."
        self.guessed.append(letter)
        if letter in self.word:
            return f"Good guess! '{letter}' is in the word."
        self.wrong_guesses += 1
        return f"Sorry, '{letter}' is not in the word."


def _print_board(game: HangmanGame) -> None:
    print(game.gallows())
    print(f"Word: {game.display_word()}")
    wrong = ", ".join(game.wrong_letters) or "none"
    print(f"Wrong guesses: {wrong}  |  Guesses left: {game.remaining}")


def play_round(game: HangmanGame, input_fn=input) -> bool:
    """Run one interactive round. Returns True if the player won."""
    print("Welcome to Hangman! Guess the word one letter at a time.")
    print(f"You can make {game.max_wrong} incorrect guesses. Good luck!\n")
    while not game.is_over:
        _print_board(game)
        print(game.guess(input_fn("Enter a letter: ")))
        print()
    _print_board(game)
    if game.is_won:
        print(f"You win! The word was '{game.word}'.")
        print(f"Guesses used: {len(game.guessed)} ({game.wrong_guesses} wrong)")
    else:
        print(f"Game over! The word was '{game.word}'.")
    return game.is_won


def interactive() -> None:
    """Play rounds until the player chooses to stop."""
    while True:
        play_round(HangmanGame())
        again = input("\nPlay again? (y/n): ").strip().lower()
        if again not in ("y", "yes"):
            print("Thanks for playing Hangman!")
            break
        print()


def demo() -> None:
    """Scripted demo: a full game with a fixed word, no input needed."""
    print("Hangman demo (scripted guesses, word fixed for the demo)\n")
    game = HangmanGame(word="python")
    scripted_guesses = ["p", "x", "y", "p", "7", "t", "h", "o", "n"]
    print("Welcome to Hangman! Guess the word one letter at a time.")
    print(f"You can make {game.max_wrong} incorrect guesses. Good luck!\n")
    for letter in scripted_guesses:
        if game.is_over:
            break
        _print_board(game)
        print(f"Enter a letter: {letter}")
        print(game.guess(letter))
        print()
    _print_board(game)
    if game.is_won:
        print(f"You win! The word was '{game.word}'.")
        print(f"Guesses used: {len(game.guessed)} ({game.wrong_guesses} wrong)")
    else:
        print(f"Game over! The word was '{game.word}'.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hangman Game")
    parser.add_argument(
        "--demo", action="store_true", help="run a scripted demo game"
    )
    args = parser.parse_args(argv)
    if args.demo:
        demo()
    else:
        interactive()
    return 0


if __name__ == "__main__":
    sys.exit(main())
