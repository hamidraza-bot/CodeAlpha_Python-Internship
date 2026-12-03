import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation import (
    category_for,
    clean_csv,
    extract_emails,
    extract_emails_from_file,
    extract_title,
    organize,
    organize_images,
    plan_organization,
    undo_organization,
)


class OrganizerTests(unittest.TestCase):
    def test_categories(self) -> None:
        self.assertEqual(category_for(Path("a.JPG")), "Images")
        self.assertEqual(category_for(Path("b.pdf")), "Documents")
        self.assertEqual(category_for(Path("c.py")), "Code")
        self.assertEqual(category_for(Path("d.unknown")), "Other")

    def test_dry_run_moves_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "photo.jpg").write_text("x", encoding="utf-8")
            moves = organize(folder, apply=False)
            self.assertEqual(len(moves), 1)
            self.assertTrue((folder / "photo.jpg").exists())
            self.assertFalse((folder / "Images").exists())

    def test_apply_then_undo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "photo.jpg").write_text("x", encoding="utf-8")
            (folder / "notes.txt").write_text("y", encoding="utf-8")
            organize(folder, apply=True)
            self.assertTrue((folder / "Images" / "photo.jpg").exists())
            self.assertTrue((folder / "Documents" / "notes.txt").exists())
            self.assertEqual(undo_organization(folder), 2)
            self.assertTrue((folder / "photo.jpg").exists())
            self.assertTrue((folder / "notes.txt").exists())

    def test_name_collision_gets_suffix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "Images").mkdir()
            (folder / "Images" / "photo.jpg").write_text("old", encoding="utf-8")
            (folder / "photo.jpg").write_text("new", encoding="utf-8")
            moves = plan_organization(folder)
            self.assertEqual(moves[0][1].name, "photo (1).jpg")


class CsvCleanerTests(unittest.TestCase):
    def test_cleaning_report_and_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "leads.csv"
            source.write_text(
                "name,email,city\n"
                " Ali ,ali@example.com,Lahore\n"
                "Ali,ali@example.com,Lahore\n"
                ",,\n"
                "Sara,,Karachi\n",
                encoding="utf-8",
            )
            report = clean_csv(source)
            self.assertEqual(report["input_rows"], 4)
            self.assertEqual(report["output_rows"], 2)
            self.assertEqual(report["duplicates_removed"], 1)
            self.assertEqual(report["empty_rows_removed"], 1)
            self.assertEqual(report["missing_values"], {"email": 1})

            with Path(str(report["output_file"])).open(
                newline="", encoding="utf-8"
            ) as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(rows[0]["name"], "Ali")  # whitespace trimmed
            # Original file is untouched.
            self.assertIn(" Ali ", source.read_text(encoding="utf-8"))


class OrganizeImagesTests(unittest.TestCase):
    def test_only_images_move(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "beach.jpg").write_text("img", encoding="utf-8")
            (folder / "logo.PNG").write_text("img", encoding="utf-8")
            (folder / "notes.txt").write_text("text", encoding="utf-8")
            moves = organize_images(folder, apply=True)
            self.assertEqual(len(moves), 2)
            self.assertTrue((folder / "Images" / "beach.jpg").exists())
            self.assertTrue((folder / "Images" / "logo.PNG").exists())
            self.assertTrue((folder / "notes.txt").exists())

    def test_dry_run_moves_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "photo.jpg").write_text("img", encoding="utf-8")
            moves = organize_images(folder, apply=False)
            self.assertEqual(len(moves), 1)
            self.assertTrue((folder / "photo.jpg").exists())
            self.assertFalse((folder / "Images").exists())


class ExtractEmailsTests(unittest.TestCase):
    def test_extracts_dedupes_and_sorts(self) -> None:
        text = "Mail ali@example.com, SARA@mail.pk or ali@example.com. Bad: a@b, x@y."
        self.assertEqual(extract_emails(text), ["ali@example.com", "sara@mail.pk"])

    def test_no_emails(self) -> None:
        self.assertEqual(extract_emails("no addresses here"), [])

    def test_writes_output_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "contacts.txt"
            source.write_text("Reach me at hamid@Example.com!", encoding="utf-8")
            found = extract_emails_from_file(source)
            self.assertEqual(found, ["hamid@example.com"])
            out = Path(tmp) / "contacts-emails.txt"
            self.assertEqual(out.read_text(encoding="utf-8"), "hamid@example.com\n")


class ExtractTitleTests(unittest.TestCase):
    def test_extracts_title(self) -> None:
        page = "<html><head><title>  Example   Domain </title></head></html>"
        self.assertEqual(extract_title(page), "Example Domain")

    def test_unescapes_entities(self) -> None:
        self.assertEqual(extract_title("<title>Fish &amp; Chips</title>"), "Fish & Chips")

    def test_missing_title(self) -> None:
        self.assertIsNone(extract_title("<html><body>No title</body></html>"))


if __name__ == "__main__":
    unittest.main()
