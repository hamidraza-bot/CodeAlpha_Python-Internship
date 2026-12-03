"""Task Automation with Python Scripts — CodeAlpha Task 3.

Small automations for repetitive work, all safe by default:

1. ``organize-images`` — move every image file (.jpg, .png, ...) in a
   folder into an ``Images/`` subfolder.
2. ``extract-emails`` — pull every email address out of a text file
   with a regular expression and save them, de-duplicated and sorted.
3. ``scrape-title`` — fetch a web page and print its ``<title>``.
   Uses ``requests`` when installed, otherwise falls back to the
   standard library's ``urllib`` — no hard dependency.
4. ``organize`` (bonus) — sort a whole folder by file type. Runs in
   dry-run mode by default; every applied move is written to an undo
   log so it can be reversed.
5. ``clean`` (bonus) — clean a CSV: trim whitespace, drop duplicate
   and empty rows, report missing values. The original is untouched.

Usage:
    python automation.py organize-images <folder> [--apply]
    python automation.py extract-emails <file.txt> [--out emails.txt]
    python automation.py scrape-title <url>
    python automation.py organize <folder> [--apply | --undo]
    python automation.py clean <file.csv> [--out cleaned.csv]
    python automation.py --demo
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import shutil
import sys
import tempfile
import urllib.request
from collections import Counter
from pathlib import Path

CATEGORIES: dict[str, set[str]] = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".ppt", ".pptx", ".xls", ".xlsx", ".csv"},
    "Audio": {".mp3", ".wav", ".ogg", ".m4a", ".flac"},
    "Video": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".java", ".cpp", ".c"},
}

UNDO_LOG = "organize-undo-log.json"


def category_for(path: Path) -> str:
    suffix = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if suffix in extensions:
            return category
    return "Other"


def plan_organization(folder: Path) -> list[tuple[Path, Path]]:
    """Return (source, destination) moves without touching anything."""
    moves: list[tuple[Path, Path]] = []
    for item in sorted(folder.iterdir()):
        if not item.is_file() or item.name == UNDO_LOG:
            continue
        dest_dir = folder / category_for(item)
        dest = dest_dir / item.name
        counter = 1
        while dest.exists() or dest in [d for _, d in moves]:
            dest = dest_dir / f"{item.stem} ({counter}){item.suffix}"
            counter += 1
        moves.append((item, dest))
    return moves


def organize(folder: Path, apply: bool = False) -> list[tuple[Path, Path]]:
    """Organize ``folder``. Dry-run unless ``apply`` is True."""
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")
    moves = plan_organization(folder)
    if apply:
        log = []
        for source, dest in moves:
            dest.parent.mkdir(exist_ok=True)
            shutil.move(str(source), str(dest))
            log.append({"from": str(source), "to": str(dest)})
        (folder / UNDO_LOG).write_text(json.dumps(log, indent=2), encoding="utf-8")
    return moves


def undo_organization(folder: Path) -> int:
    """Reverse the last applied organization using the undo log."""
    log_path = folder / UNDO_LOG
    if not log_path.exists():
        raise FileNotFoundError("No undo log found — nothing to undo.")
    log = json.loads(log_path.read_text(encoding="utf-8"))
    restored = 0
    for entry in reversed(log):
        dest, source = Path(entry["to"]), Path(entry["from"])
        if dest.exists():
            source.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dest), str(source))
            restored += 1
    log_path.unlink()
    return restored


def clean_csv(source: Path, out: Path | None = None) -> dict[str, object]:
    """Clean a CSV: trim cells, drop empty/duplicate rows, report gaps."""
    if not source.is_file():
        raise FileNotFoundError(f"{source} not found")
    with source.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        fieldnames = [name.strip() for name in (reader.fieldnames or [])]
        raw_rows = list(reader)

    seen: set[tuple[str, ...]] = set()
    cleaned: list[dict[str, str]] = []
    duplicates = empty = 0
    missing: Counter[str] = Counter()
    for raw in raw_rows:
        row = {
            (key or "").strip(): (value or "").strip()
            for key, value in raw.items()
            if key is not None
        }
        if not any(row.values()):
            empty += 1
            continue
        key = tuple(row.get(name, "") for name in fieldnames)
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        for name in fieldnames:
            if row.get(name, "") == "":
                missing[name] += 1
        cleaned.append({name: row.get(name, "") for name in fieldnames})

    target = out or source.with_name(source.stem + "_cleaned.csv")
    with target.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned)

    return {
        "input_rows": len(raw_rows),
        "output_rows": len(cleaned),
        "duplicates_removed": duplicates,
        "empty_rows_removed": empty,
        "missing_values": dict(missing),
        "output_file": str(target),
    }


EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def organize_images(folder: Path, apply: bool = False) -> list[tuple[Path, Path]]:
    """Plan (and optionally apply) moving image files into ``Images/``.

    Only files whose extension is a known image type are moved; name
    collisions get a ``(1)`` suffix instead of overwriting. Returns the
    list of ``(source, destination)`` moves.
    """
    images_dir = folder / "Images"
    moves: list[tuple[Path, Path]] = []
    for path in sorted(folder.iterdir()):
        if not path.is_file() or category_for(path) != "Images":
            continue
        dest = images_dir / path.name
        counter = 1
        while dest.exists() or dest in [d for _, d in moves]:
            dest = images_dir / f"{path.stem} ({counter}){path.suffix}"
            counter += 1
        moves.append((path, dest))
    if apply and moves:
        images_dir.mkdir(exist_ok=True)
        for source, dest in moves:
            shutil.move(str(source), str(dest))
    return moves


def extract_emails(text: str) -> list[str]:
    """Return the sorted, de-duplicated email addresses found in text."""
    return sorted({match.lower() for match in EMAIL_PATTERN.findall(text)})


def extract_emails_from_file(source: Path, out: Path | None = None) -> list[str]:
    """Extract emails from a text file and write them one per line."""
    emails = extract_emails(source.read_text(encoding="utf-8", errors="replace"))
    target = out or source.with_name(f"{source.stem}-emails.txt")
    target.write_text("\n".join(emails) + ("\n" if emails else ""), encoding="utf-8")
    return emails


def _fetch_html(url: str, timeout: int = 10) -> str:
    """Fetch a page's HTML with requests if available, else urllib."""
    try:
        import requests  # optional dependency, used when installed

        response = requests.get(
            url, timeout=timeout, headers={"User-Agent": "CodeAlpha-Task3/1.0"}
        )
        response.raise_for_status()
        return response.text
    except ImportError:
        request = urllib.request.Request(
            url, headers={"User-Agent": "CodeAlpha-Task3/1.0"}
        )
        with urllib.request.urlopen(request, timeout=timeout) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            return response.read().decode(charset, errors="replace")


def extract_title(page_html: str) -> str | None:
    """Return the text of the first ``<title>`` tag, or None."""
    match = re.search(r"<title[^>]*>(.*?)</title>", page_html, re.I | re.S)
    if not match:
        return None
    title = html.unescape(re.sub(r"\s+", " ", match.group(1))).strip()
    return title or None


def scrape_title(url: str) -> str | None:
    """Fetch ``url`` and return its page title (None if it has none)."""
    return extract_title(_fetch_html(url))


def demo() -> None:
    """Run every automation on sample data in a temp folder."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ["beach.jpg", "logo.png", "report.pdf", "song.mp3",
                     "clip.mp4", "backup.zip", "script.py", "notes.txt"]:
            (folder / name).write_text("demo", encoding="utf-8")

        print("1) organize-images (dry-run, nothing moves yet):")
        for source, dest in organize_images(folder, apply=False):
            print(f"   {source.name} -> {dest.parent.name}/")
        organize_images(folder, apply=True)
        print("   After --apply, Images/ contains:",
              sorted(p.name for p in (folder / "Images").iterdir()))

        contacts = folder / "contacts.txt"
        contacts.write_text(
            "Team contacts\n"
            "Ali — ali@example.com, Sara — sara.khan@mail.pk\n"
            "Backup: ali@example.com (duplicate), support@company.io.\n"
            "Not emails: hello@, @missing.com, plain-text\n",
            encoding="utf-8",
        )
        print("\n2) extract-emails from contacts.txt:")
        for email in extract_emails_from_file(contacts):
            print(f"   {email}")

        print("\n3) scrape-title:")
        try:
            title = scrape_title("https://example.com")
            print(f"   https://example.com -> {title!r}")
        except Exception as error:  # offline is fine in a demo
            print(f"   Skipped (network unavailable: {error})")

        print("\nBonus) organize (full folder sort, dry-run):")
        for source, dest in organize(folder, apply=False):
            print(f"   {source.name} -> {dest.parent.name}/")

        messy = folder / "leads.csv"
        messy.write_text(
            "name,email,city\n"
            " Ali ,ali@example.com,Lahore\n"
            "Ali,ali@example.com,Lahore\n"
            ",,\n"
            "Sara,,Karachi\n",
            encoding="utf-8",
        )
        print("\nBonus) CSV clean report:", clean_csv(messy))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Task Automation scripts")
    parser.add_argument("--demo", action="store_true", help="run a safe demo in a temp folder")
    sub = parser.add_subparsers(dest="command")

    images = sub.add_parser("organize-images", help="move image files into an Images/ folder")
    images.add_argument("folder")
    images.add_argument("--apply", action="store_true", help="actually move files (default: dry-run)")

    emails = sub.add_parser("extract-emails", help="extract email addresses from a text file")
    emails.add_argument("file")
    emails.add_argument("--out", default=None, help="output file (default: <name>-emails.txt)")

    scrape = sub.add_parser("scrape-title", help="print the <title> of a web page")
    scrape.add_argument("url")

    org = sub.add_parser("organize", help="sort a folder by file type")
    org.add_argument("folder")
    org.add_argument("--apply", action="store_true", help="actually move files (default: dry-run)")
    org.add_argument("--undo", action="store_true", help="undo the last applied organization")

    clean = sub.add_parser("clean", help="clean a CSV file")
    clean.add_argument("file")
    clean.add_argument("--out", default=None, help="output CSV path")

    args = parser.parse_args(argv)
    if args.demo:
        demo()
        return 0
    if args.command == "organize-images":
        moves = organize_images(Path(args.folder), apply=args.apply)
        mode = "Moved" if args.apply else "Would move (dry-run; add --apply to move)"
        for source, dest in moves:
            print(f"{mode}: {source.name} -> {dest.parent.name}/")
        print(f"{len(moves)} image files.")
        return 0
    if args.command == "extract-emails":
        found = extract_emails_from_file(
            Path(args.file), Path(args.out) if args.out else None
        )
        for email in found:
            print(email)
        print(f"{len(found)} email addresses found.")
        return 0
    if args.command == "scrape-title":
        try:
            title = scrape_title(args.url)
        except Exception as error:
            print(f"Could not fetch {args.url}: {error}")
            return 1
        print(title if title else "(no <title> found)")
        return 0
    if args.command == "organize":
        folder = Path(args.folder)
        if args.undo:
            print(f"Restored {undo_organization(folder)} files.")
            return 0
        moves = organize(folder, apply=args.apply)
        mode = "Moved" if args.apply else "Would move (dry-run; add --apply to move)"
        for source, dest in moves:
            print(f"{mode}: {source.name} -> {dest.parent.name}/")
        print(f"{len(moves)} files.")
        return 0
    if args.command == "clean":
        report = clean_csv(Path(args.file), Path(args.out) if args.out else None)
        for key, value in report.items():
            print(f"{key}: {value}")
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
