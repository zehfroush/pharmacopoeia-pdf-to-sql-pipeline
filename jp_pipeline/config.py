"""Facts about the one source file this pipeline was audited against."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PDF = ROOT / "data" / "000945683.pdf"
DEFAULT_OUT = ROOT / "output"

SOURCE_SHA256 = "0242677d3e714f19e84adb982528d5382e9f9fe1a0db2fab58c6a844fb269f26"
SOURCE_FILE_ID = 1
KEY_PREFIX = "JP18-EN:GENERAL_TEST"
EXPECTED_COUNT = 97

# The table of contents sits on these PDF pages. The first test anchors the
# difference between printed page numbers and PDF page positions.
TOC_PAGES = (4, 5)
ANCHOR_CODE = "1.01"
ANCHOR_TITLE = "Alcohol Number"
ANCHOR_PRINTED_PAGE = 25

# Vertical limits, in points, that cut off running headers and footers.
BODY_TOP = 55
BODY_BOTTOM = 800
TITLE_MIN_SIZE = 13

# Fixed parser score stored with every row. A heuristic, not a probability.
PARSER_CONFIDENCE = "0.9900"
