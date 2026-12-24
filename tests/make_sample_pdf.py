"""Build an invented PDF with the same layout traps as the real source.

No pharmacopoeia text is used. The traps: misplaced glyphs, a contents table
with wrapped titles, tests that share a page, and headings split over lines.
"""
import sys
from pathlib import Path

import fitz  # PyMuPDF

OFFSET = 22
FIRST_PAGE = 25
FONT = fitz.Font("helv")


def plan():
    """(code, title, printed page). Every third test starts on a shared page."""
    rows = []
    page = FIRST_PAGE
    for n in range(97):
        code = f"{n // 25 + 1}.{n % 25 + 1:02d}"
        title = "Alcohol Number" if n == 0 else f"Sample Method {n} Determination"
        rows.append((code, title, page))
        page += 0 if n % 3 == 1 else 2
    return rows


def body(n):
    return [
        "This invented text is only a test ˆxture.",
        f"Heat at 259C; the content is {n + 1}z and ‰ows oŠ.",
        "1.", "Apparatus",
        "Record m/z 100; the charge number (z) is one.",
        "2.", "Procedure for", "the sample",
        "2.1.", "System suitability",
        "RSD (z) is not more than 2.0z. It's a back\\slash.",
        "3. Calculation",
        "Content (z) = A / B",
    ]


def write(page, x, y, text, size=10):
    writer = fitz.TextWriter(page.rect)
    writer.append((x, y), text, font=FONT, fontsize=size)
    writer.write_text(page)


def make(path):
    rows = plan()
    doc = fitz.open()
    for _ in range(rows[-1][2] + OFFSET + 1):
        page = doc.new_page(width=595, height=842)
        write(page, 60, 30, "SYNTHETIC SAMPLE, NOT A PHARMACOPOEIA")

    write(doc[3], 60, 70, "General Tests, Processes and Apparatus")
    for n, (code, title, printed) in enumerate(rows):
        page = doc[3 + n // 50]
        y = 85 + (n % 50) * 14
        write(page, 60, y, f"{code} {title} ..... {printed}")
    write(doc[4], 60, 790, "Official Monographs")

    used = {}
    for n, (code, title, printed) in enumerate(rows):
        page = doc[printed + OFFSET - 1]
        y = used.get(printed, 80)
        write(page, 60, y, f"{code} {title}", size=14)
        y += 30
        for line in body(n):
            write(page, 60, y, line)
            y += 14
        used[printed] = y + 40
    doc.save(str(path))
    return rows


if __name__ == "__main__":
    make(Path(sys.argv[1]))
