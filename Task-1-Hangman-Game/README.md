# 🎮 Task 1 — Hangman Game

> The classic word-guessing game in your terminal: guess the hidden word one
> letter at a time — six wrong guesses and the gallows wins.

[← Back to all tasks](../README.md) · [Task 2](../Task-2-Stock-Portfolio-Tracker/) · [Task 3](../Task-3-Task-Automation/) · [Task 4](../Task-4-Basic-Chatbot/)

## 🎯 Objective

Build a text-based Hangman game: the program selects a word at random from a
small predefined list, the player guesses letters through console input, and
the game ends with a win (word completed) or a loss (6 incorrect guesses).

## 🧠 Concepts used

| Concept | Where it appears |
|---------|------------------|
| `random` | Picking the secret word from the 5-word list |
| `while` loops | The main game loop and the play-again loop |
| `if / else` | Correct vs. wrong guesses, win/lose checks |
| Strings | Building the masked word display (`p _ t _ _ n`) |
| Lists | The word list, guessed letters, ASCII gallows stages |

## ⚙️ How it works

```mermaid
flowchart TD
    A[Start] --> B[Pick a random word<br/>from the 5-word list]
    B --> C[Show gallows + masked word<br/>+ guesses left]
    C --> D[Player enters a letter]
    D --> E{Valid single letter<br/>not guessed before?}
    E -- No --> F[Show a helpful message<br/>no turn lost]
    F --> C
    E -- Yes --> G{Letter in the word?}
    G -- Yes --> H[Reveal the letter]
    G -- No --> I[Wrong guesses + 1<br/>gallows advances]
    H --> J{Word complete?}
    I --> K{6 wrong guesses?}
    J -- Yes --> L[🎉 You win]
    K -- Yes --> M[💀 Game over]
    J -- No --> C
    K -- No --> C
    L --> N[Play again?]
    M --> N
```

The game logic lives in a `HangmanGame` class with **zero console I/O**, so
every rule (validation, repeats, win/lose) is unit-tested directly. The CLI
is a thin layer on top. Friendly touches: repeated letters and invalid input
never cost a turn, and the board always shows wrong letters and guesses left.

## 🖥️ Demo

Real output of `python hangman.py --demo` (middle rounds trimmed):

```text
Hangman demo (scripted guesses, word fixed for the demo)

Welcome to Hangman! Guess the word one letter at a time.
You can make 6 incorrect guesses. Good luck!


      +---+
      |   |
          |
          |
          |
          |
    =========

Word: _ _ _ _ _ _
Wrong guesses: none  |  Guesses left: 6
Enter a letter: p
Good guess! 'p' is in the word.


      +---+
      |   |
          |
          |
          |
          |
    =========

Word: p _ _ _ _ _
Wrong guesses: none  |  Guesses left: 6
Enter a letter: x
Sorry, 'x' is not in the word.


      +---+
      |   |
      O   |
          |
          |
          |
    =========

Word: p _ _ _ _ _
Wrong guesses: x  |  Guesses left: 5
Enter a letter: y
Good guess! 'y' is in the word.

... (rounds continue: a repeated 'p' and an invalid '7' are handled
     without losing a turn, then t, h, o are revealed) ...

Word: p y t h o _
Wrong guesses: x  |  Guesses left: 5
Enter a letter: n
Good guess! 'n' is in the word.


      +---+
      |   |
      O   |
          |
          |
          |
    =========

Word: p y t h o n
Wrong guesses: x  |  Guesses left: 5
You win! The word was 'python'.
Guesses used: 7 (1 wrong)
```

## ▶️ How to run

```bash
python hangman.py          # play interactively
python hangman.py --demo   # watch a scripted game (no input needed)
```

## 🧪 How to test

```bash
python -m unittest test_hangman -v
```

11 tests cover the word list, correct/wrong/repeated/invalid guesses,
case-insensitivity, win and lose conditions, and the gallows stages.

## 🚀 Possible extensions

- Difficulty levels (easy/medium/hard word lists)
- A larger word bank loaded from a text file, with category hints
- Score tracking across rounds and a persistent leaderboard
- A graphical version with `tkinter`

---

[← Back to all tasks](../README.md)
