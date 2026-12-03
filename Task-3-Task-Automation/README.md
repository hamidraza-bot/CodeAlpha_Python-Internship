# 🤖 Task 3 — Task Automation with Python Scripts

> Five small automations that kill repetitive work: organize images, extract
> emails, scrape a page title — plus a full folder organizer and a CSV
> cleaner as bonuses. Safe by default: dry-run first, undo always available.

[← Back to all tasks](../README.md) · [Task 1](../Task-1-Hangman-Game/) · [Task 2](../Task-2-Stock-Portfolio-Tracker/) · [Task 4](../Task-4-Basic-Chatbot/)

## 🎯 Objective

Automate a repetitive task with a Python script — for example moving `.jpg`
files to a folder, extracting email addresses from a text file, or scraping
the title of a web page. This project implements **all three**, plus two
bonus automations built on the same ideas.

## 🧠 Concepts used

| Concept | Where it appears |
|---------|------------------|
| `os` / `pathlib` / `shutil` | Scanning folders and moving files safely |
| `re` (regex) | Email extraction and `<title>` parsing |
| `requests` / `urllib` | Fetching web pages (stdlib fallback, no hard dependency) |
| File handling | Reading text/CSV, writing cleaned copies, undo logs |
| `argparse` subcommands | One CLI, five focused tools |

## ⚙️ How it works

```mermaid
flowchart TD
    A[python automation.py] --> B{Subcommand}
    B --> C[organize-images]
    B --> D[extract-emails]
    B --> E[scrape-title]
    B --> F[organize — bonus]
    B --> G[clean — bonus]
    C --> C1[Find image files<br/>plan moves to Images/]
    C1 --> C2{--apply?}
    C2 -- No --> C3[Dry-run: print plan]
    C2 -- Yes --> C4[Move files<br/>collisions get (1) suffix]
    D --> D1[Regex scan of the text file]
    D1 --> D2[Dedupe + sort<br/>write emails file]
    E --> E1[Fetch page: requests<br/>or urllib fallback]
    E1 --> E2[Extract and print title]
    F --> F1[Sort by type with undo log]
    G --> G1[Trim, dedupe, report<br/>missing values]
```

Safety is the design rule: nothing moves without `--apply`, name collisions
never overwrite, the CSV cleaner never touches the original file, and the
full organizer writes an undo log so any run can be reversed.

## 🖥️ Demo

Real output of `python automation.py --demo` (runs everything on sample data
in a temporary folder):

```text
1) organize-images (dry-run, nothing moves yet):
   beach.jpg -> Images/
   logo.png -> Images/
   After --apply, Images/ contains: ['beach.jpg', 'logo.png']

2) extract-emails from contacts.txt:
   ali@example.com
   sara.khan@mail.pk
   support@company.io

3) scrape-title:
   https://example.com -> 'Example Domain'

Bonus) organize (full folder sort, dry-run):
   backup.zip -> Archives/
   clip.mp4 -> Video/
   contacts-emails.txt -> Documents/
   contacts.txt -> Documents/
   notes.txt -> Documents/
   report.pdf -> Documents/
   script.py -> Code/
   song.mp3 -> Audio/

Bonus) CSV clean report: {'input_rows': 4, 'output_rows': 2, 'duplicates_removed': 1, 'empty_rows_removed': 1, 'missing_values': {'email': 1}, 'output_file': '/tmp/tmp6mxorhqj/leads_cleaned.csv'}
```

## ▶️ How to run

```bash
python automation.py --demo                              # everything, safely
python automation.py organize-images ~/Downloads         # dry-run plan
python automation.py organize-images ~/Downloads --apply # actually move
python automation.py extract-emails contacts.txt
python automation.py scrape-title https://example.com
python automation.py organize ~/Downloads --apply        # bonus: full sort
python automation.py organize ~/Downloads --undo         # reverse it
python automation.py clean leads.csv                     # bonus: CSV cleaner
```

Standard library only. If `requests` happens to be installed the scraper
uses it; otherwise it falls back to `urllib` automatically.

## 🧪 How to test

```bash
python -m unittest discover -s tests -v
```

13 tests cover file categorization, dry-run vs. applied organization, undo,
name collisions, image-only moves, email extraction/deduping/file output,
title extraction (including HTML entities), and CSV cleaning reports.

## 🚀 Possible extensions

- Watch a folder and auto-organize new files as they arrive
- Extract phone numbers and URLs alongside emails
- Scrape multiple page elements (headings, links, meta description)
- Schedule the automations with cron / Task Scheduler

---

[← Back to all tasks](../README.md)
