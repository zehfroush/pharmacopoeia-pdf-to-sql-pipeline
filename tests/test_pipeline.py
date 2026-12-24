import re
import tempfile
import unittest
from pathlib import Path

from jp_pipeline.build import build
from jp_pipeline.toc import PipelineError
from tests.make_sample_pdf import make


class SamplePdfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = Path(tmp.name)
        cls.pdf = cls.out / "sample.pdf"
        cls.rows = make(cls.pdf)
        cls.report = build(cls.pdf, cls.out, verify_source=False)
        cls.sql = (cls.out / "import.sql").read_text(encoding="utf-8")

    def test_counts(self):
        self.assertEqual(self.report["documents"], 97)
        self.assertEqual(self.report["sections"], 97 * 5)
        self.assertEqual(self.report["page_offset"], 22)

    def test_shared_pages_do_not_invert_the_range(self):
        pages = [r[2] for r in self.rows]
        self.assertLess(len(set(pages)), len(pages), "sample must share pages")
        found = re.findall(r"'general_test', '([\d.]+)', '[^']*', (\d+), (\d+),", self.sql)
        self.assertEqual(
            [(code, int(a), int(b)) for code, a, b in found],
            [(code, page, page) for code, _, page in self.rows],
        )

    def test_wrong_source_file_is_refused(self):
        with self.assertRaisesRegex(PipelineError, "SHA-256"):
            build(self.pdf, self.out / "refused")
        self.assertFalse((self.out / "refused").exists())


if __name__ == "__main__":
    unittest.main()
