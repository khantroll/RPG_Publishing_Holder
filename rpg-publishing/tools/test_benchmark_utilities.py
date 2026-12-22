import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf as pdf
from PIL import Image, ImageDraw

from handout_review import comparison_sheet, review_player_map
from pdf_review import (add_source_attachment, attachment_matches,
                        sanitize_metadata, structure, validate_searchability)
from procedural_illustration import seeded_points, svg_stipple
from rebuild_check import assert_clean_rebuild
from source_fidelity import character_comparison, sentence_comparison
from run_metadata import RunMetadata


class PdfReviewTests(unittest.TestCase):
    def test_sanitizer_removes_workflow_xmp_but_keeps_title(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            source, clean = folder / "source.pdf", folder / "clean.pdf"
            document = pdf.open()
            document.new_page().insert_text((72, 72), "Text")
            document.set_metadata({"title": "Published title", "creator": "Workflow", "producer": "Workflow"})
            document.set_xml_metadata(
                '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description xmlns:xmp="http://ns.adobe.com/xap/1.0/" xmp:CreatorTool="SecretWorkflow"/></rdf:RDF></x:xmpmeta>'
            )
            document.save(source)
            sanitize_metadata(source, clean)
            result = pdf.open(clean)
            self.assertEqual(result.metadata["title"], "Published title")
            self.assertNotIn("SecretWorkflow", result.get_xml_metadata() or "")
            result.close()

    def test_blank_pdf_is_not_searchable(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "blank.pdf"
            document = pdf.open()
            document.new_page()
            document.save(path)
            with self.assertRaises(ValueError):
                validate_searchability(path)

    def test_sanitizer_preserves_navigation_and_attachment(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            source, clean = folder / "source.pdf", folder / "clean.pdf"
            document = pdf.open()
            first = document.new_page()
            first.insert_text((72, 72), "Searchable ligature-free text")
            second = document.new_page()
            document[0].insert_link({"kind": pdf.LINK_GOTO, "from": pdf.Rect(50, 50, 180, 80), "page": 1})
            document.set_toc([[1, "Contents", 1], [1, "Second", 2]])
            add_source_attachment(document, "source.txt", b"original")
            document.save(source)
            before = structure(source)
            sanitize_metadata(source, clean)
            after = structure(clean)
            self.assertEqual(before["bookmarks"], after["bookmarks"])
            self.assertEqual(before["links"], after["links"])
            self.assertEqual(before["attachments"], after["attachments"])
            self.assertEqual(after["metadata"]["title"], before["metadata"]["title"])
            self.assertEqual(after["metadata"]["creator"], "")
            self.assertTrue(attachment_matches(clean, "source.txt", b"original"))
            validate_searchability(clean, ["Searchable"])


class FidelityTests(unittest.TestCase):
    def test_character_position_detects_truncation_and_reordering(self):
        self.assertTrue(character_comparison("abc", "abc")["passed"])
        self.assertFalse(character_comparison("abc", "ab")["passed"])
        self.assertFalse(character_comparison("abc", "acb")["passed"])

    def test_sentence_comparison_reports_explanations_needed(self):
        report = sentence_comparison("First sentence. Second sentence.", "First sentence. Added.")
        self.assertEqual(report["matched_sentences"], 1)
        self.assertEqual(report["missing_sentences"], ["Second sentence."])
        self.assertEqual(report["extra_sentences"], ["Added."])


class RebuildTests(unittest.TestCase):
    def test_noop_rebuild_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "noop.py"
            script.write_text("import sys\n")
            with self.assertRaises(ValueError):
                assert_clean_rebuild([sys.executable, str(script), "{output}"], folder)

    def test_two_fresh_builds_have_identical_trees(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "write.py"
            script.write_text(
                "from pathlib import Path\n"
                "import sys\n"
                "p=Path(sys.argv[1]); (p/'nested').mkdir(); "
                "(p/'nested'/'result.txt').write_text('stable')\n"
            )
            report = assert_clean_rebuild(
                [sys.executable, str(script), "{output}"], folder)
            self.assertTrue(report["passed"])
            self.assertEqual(report["files"], 1)


class HandoutTests(unittest.TestCase):
    CAVE, HOUSE = (100, 100, 130, 130), (220, 40, 240, 60)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def map(self, name, cave="woods", house="tan"):
        """Cream map with woods hiding a cave and one secret house among others."""
        image = Image.new("RGB", (300, 220), (244, 236, 220))
        draw = ImageDraw.Draw(image)
        draw.rectangle((60, 20, 170, 200), fill=(120, 140, 80))
        if cave != "woods":
            draw.rectangle((95, 95, 135, 135), fill=(244, 236, 220))
        if cave == "symbol":
            draw.ellipse(self.CAVE, fill=(20, 20, 20))
        for top in (40, 80, 120, 160):
            draw.rectangle((220, top, 239, top + 19), fill=(200, 178, 130))
        draw.rectangle((220, 40, 239, 59), fill={"tan": (200, 178, 130), "gray": (150, 140, 130)}[house])
        path = self.folder / name
        image.save(path)
        return path

    def review(self, player, **fields):
        referee = self.map("referee.png", cave="symbol", house="gray")
        locations = [{"name": "cave", "box": self.CAVE, **fields},
                     {"name": "house", "box": self.HOUSE, **fields}]
        report = review_player_map(player, referee, locations)
        return report, {item["name"]: item["flags"] for item in report["locations"]}

    def test_safe_map_ignores_shared_terrain(self):
        report, flags = self.review(self.map("player.png"), verdict="pass")
        self.assertEqual(flags, {"cave": [], "house": []})
        self.assertTrue(report["passed"])

    def test_clearing_and_odd_house_are_flagged(self):
        report, flags = self.review(self.map("player.png", "clearing", "gray"), verdict="pass")
        self.assertIn("gap", flags["cave"])
        self.assertIn("unusual color", flags["house"])
        self.assertFalse(report["passed"])

    def test_copied_symbol_is_flagged(self):
        _, flags = self.review(self.map("player.png", "symbol"))
        self.assertIn("copied artwork", flags["cave"])

    def test_every_location_needs_a_verdict(self):
        report, _ = self.review(self.map("player.png"))
        self.assertFalse(report["passed"])

    def test_flagged_location_can_pass_with_a_reason(self):
        report, _ = self.review(self.map("player.png", "clearing", "gray"),
                                verdict="pass", reason="Villagers know this place.")
        self.assertTrue(report["passed"])

    def test_bad_input_is_rejected(self):
        player, referee = self.map("player.png"), self.map("referee.png")
        with self.assertRaises(ValueError):
            review_player_map(player, referee, [])
        with self.assertRaises(ValueError):
            review_player_map(player, referee, [{"name": "x", "box": (0, 0, 999, 10)}])
        Image.new("RGB", (10, 10)).save(self.folder / "small.png")
        with self.assertRaises(ValueError):
            review_player_map(self.folder / "small.png", referee, [{"name": "x", "box": (0, 0, 5, 5)}])

    def test_comparison_sheet_has_a_row_per_location(self):
        player, referee = self.map("player.png"), self.map("referee.png", "symbol")
        locations = [{"name": "cave", "box": self.CAVE}, {"name": "house", "box": self.HOUSE}]
        comparison_sheet(player, referee, locations, self.folder / "sheet.png", tile=100)
        with Image.open(self.folder / "sheet.png") as sheet:
            self.assertEqual(sheet.size, (210, 220))


class IllustrationTests(unittest.TestCase):
    def test_seeded_art_is_stable(self):
        self.assertEqual(seeded_points(100, 80, 4, 7), seeded_points(100, 80, 4, 7))
        self.assertNotEqual(svg_stipple(100, 80, 4, 7), svg_stipple(100, 80, 4, 8))


class MetadataTests(unittest.TestCase):
    def test_start_is_written_before_events_and_model_changes_are_recorded(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "run.json"
            run = RunMetadata(path, model="model-a", reasoning="medium")
            run.record_model_change("model-b", "high")
            run.record_revision("proof-1")
            result = run.finish()
            self.assertLess(result["started_at"], result["finished_at"])
            self.assertEqual(result["model_changes"][0]["model"], "model-b")
            self.assertEqual(result["revision_cycles"], 1)
