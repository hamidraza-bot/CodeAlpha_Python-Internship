<div align="center">

# 🐍 CodeAlpha Python Programming Internship

**Four complete, tested Python projects — from a console game to real-world automation.**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-45%20passing-2EA44F?style=for-the-badge&logo=pytest&logoColor=white)](#-run-everything)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![Internship](https://img.shields.io/badge/CodeAlpha-Python%20Internship-7C3AED?style=for-the-badge)](https://www.codealpha.tech/)

</div>

## About this internship

This repository contains my work for the **CodeAlpha Python Programming
Internship** (20 November – 20 December 2026), completed as a Python
Programming Intern. CodeAlpha asked interns to complete any 2–3 of the four
assigned tasks — I completed **all four**, and pushed each one beyond the
minimum spec: clean, testable code, unit tests, and a non-interactive
`--demo` mode in every project so anyone can see it work in seconds.

Everything here runs on the **Python standard library only** — no installs
needed. Clone, run, done.

## 📂 The tasks

| Task | Project | Core concepts | Try it |
|------|---------|---------------|--------|
| **1** | [🎮 Hangman Game](Task-1-Hangman-Game/) | `random`, `while` loops, `if/else`, strings, lists | `python hangman.py --demo` |
| **2** | [📈 Stock Portfolio Tracker](Task-2-Stock-Portfolio-Tracker/) | dictionaries, arithmetic, file handling (CSV/TXT/JSON) | `python stock_tracker.py --demo` |
| **3** | [🤖 Task Automation](Task-3-Task-Automation/) | `os`/`shutil`, `re`, web scraping, file handling | `python automation.py --demo` |
| **4** | [💬 Basic Chatbot "Nova"](Task-4-Basic-Chatbot/) | `if-elif` logic, functions, loops, input/output | `python chatbot.py --demo` |

## 🗺️ How this repo is organized

```mermaid
flowchart TD
    A[CodeAlpha Python Internship] --> B[Task 1: Hangman Game]
    A --> C[Task 2: Stock Portfolio Tracker]
    A --> D[Task 3: Task Automation]
    A --> E[Task 4: Basic Chatbot]
    B --> B1[hangman.py<br/>11 tests]
    C --> C1[portfolio.py + stock_tracker.py<br/>8 tests]
    D --> D1[automation.py<br/>13 tests]
    E --> E1[chatbot.py<br/>13 tests]
    B1 --> F[Every project: --demo mode<br/>+ unittest suite]
    C1 --> F
    D1 --> F
    E1 --> F
```

Every project follows the same engineering pattern: **logic separated from
I/O** (so it can be unit-tested without typing), type hints and docstrings,
friendly input validation, and a `--demo` flag that runs a scripted showcase
and exits cleanly.

## ▶️ Run everything

```bash
git clone https://github.com/hamidraza-bot/CodeAlpha_Python-Internship.git
cd CodeAlpha_Python-Internship

# Task 1 — Hangman
cd Task-1-Hangman-Game
python hangman.py --demo        # scripted game
python hangman.py               # play it yourself
python -m unittest test_hangman -v
cd ..

# Task 2 — Stock Portfolio Tracker
cd Task-2-Stock-Portfolio-Tracker
python stock_tracker.py --demo  # sample portfolio + reports
python stock_tracker.py         # interactive tracker
python -m unittest discover -s tests -v
cd ..

# Task 3 — Task Automation
cd Task-3-Task-Automation
python automation.py --demo     # all automations on sample data
python automation.py organize-images ~/Downloads --apply
python automation.py extract-emails contacts.txt
python automation.py scrape-title https://example.com
python -m unittest discover -s tests -v
cd ..

# Task 4 — Basic Chatbot
cd Task-4-Basic-Chatbot
python chatbot.py --demo        # scripted conversation
python chatbot.py               # chat with Nova
python -m unittest discover -s tests -v
```

**45 unit tests, all passing** (11 + 8 + 13 + 13), Python 3.12, standard
library only.

## 🎓 What I learned

- **Structure beats cleverness** — separating game/business logic from
  `input()`/`print()` made every project testable and easier to extend.
- **Validation is a feature** — repeated guesses, bad tickers and messy CSVs
  all taught me to handle real-world input gracefully instead of crashing.
- **The standard library is deep** — `random`, `re`, `csv`, `json`,
  `urllib`, `shutil` and `argparse` covered a game, a finance tool, a
  scraper and a chatbot with zero third-party packages.
- **Tests give confidence** — writing tests first for edge cases (name
  collisions, duplicate emails, six wrong guesses) caught bugs before users
  would.
- **Automation must be safe** — dry-run by default, undo logs, and never
  modifying the original file are habits worth keeping in every script.

## 👤 Author

**Hamid Raza** — Python Programming Intern @ CodeAlpha · AI Automation Engineer

- GitHub: [github.com/hamidraza-bot](https://github.com/hamidraza-bot)
- LinkedIn: [linkedin.com/in/hamid-raza-b4338938a](https://www.linkedin.com/in/hamid-raza-b4338938a)
- Fiverr: [fiverr.com/hamidraza462](https://www.fiverr.com/hamidraza462)

> I build AI automation systems — n8n workflows, AI agents and chatbots that
> capture leads and book calls for businesses. This internship sharpened the
> Python foundations underneath all of it.

## 📄 License

Released under the [MIT License](LICENSE) — free to use, learn from and build on.
