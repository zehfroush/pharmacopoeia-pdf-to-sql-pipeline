import unittest

from jp_pipeline.normalize import normalize
from jp_pipeline.sections import empty_leaves, parse_sections, valid_transition
from jp_pipeline.sql_writer import quote


class NormalizeTests(unittest.TestCase):
    def test_real_z_is_kept_and_percent_is_repaired(self):
        text, stats = normalize("m/z; charge number (z); Content (z); 5z")
        self.assertEqual(text, "m/z; charge number (z); Content (%); 5%")
        self.assertEqual(
            stats, {"z_to_percent": 1, "mz_kept": 1, "charge_z_kept": 1}
        )

    def test_ligatures_and_degrees(self):
        self.assertEqual(normalize("ˆlter ‰ask oŠ 259C")[0], "filter flask off 25°C")

    def test_z_inside_a_word_is_untouched(self):
        self.assertEqual(normalize("benzene zone")[0], "benzene zone")


class SectionTests(unittest.TestCase):
    def test_heading_sequence(self):
        for previous, current, ok in [
            (None, "1", True), (None, "2", False), ("4", "4.1", True),
            ("3.1", "3.1.1", True), ("4.1.2", "4.2", True), ("6.3", "7", True),
            ("4", "6", False), ("4", "5.1", False), ("4.1", "4.1", False),
        ]:
            with self.subTest(previous=previous, current=current):
                self.assertEqual(valid_transition(previous, current), ok)

    def test_pages_and_parents(self):
        found = parse_sections(
            [(30, "2.01 Title\nintro\n1. First\na"), (31, "b\n1.1. Child\nc")], 1, 22
        )
        self.assertEqual(
            [(s["code"], s["parent"], s["start_page"], s["end_page"]) for s in found],
            [("INTRO", None, 8, 8), ("1", None, 8, 9), ("1.1", "1", 9, 9)],
        )

    def test_empty_parent_is_allowed_but_empty_leaf_is_reported(self):
        found = parse_sections([(1, "T\n1. A\n1.1. B\ntext\n2. C")], 1, 0)
        self.assertEqual(empty_leaves(found), ["2"])


class QuoteTests(unittest.TestCase):
    def test_escaping(self):
        self.assertEqual(quote("it's \\ ok"), "'it''s \\\\ ok'")
        self.assertEqual(quote(None), "NULL")


if __name__ == "__main__":
    unittest.main()
