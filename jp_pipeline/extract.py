"""Step 2: cut the PDF body into one run of page fragments per General Test."""
import re

import fitz  # PyMuPDF

from . import config
from .toc import PipelineError


def _body_clip(page):
    return fitz.Rect(0, config.BODY_TOP, page.rect.width, config.BODY_BOTTOM)


def page_text(doc, pdf_page):
    page = doc[pdf_page - 1]
    return page.get_text("text", clip=_body_clip(page))


def find_starts(doc, rows):
    """Locate each test by code alone; contents titles carry extraction noise."""
    starts = []
    for row in rows:
        pat = re.compile(rf"(?m)^[ \t]*{re.escape(row['code'])}[ \t]+[^\n]+")
        found = list(pat.finditer(page_text(doc, row["pdf_page"])))
        if len(found) != 1:
            raise PipelineError(
                f"{row['code']}: {len(found)} headings on PDF page {row['pdf_page']}"
            )
        starts.append((row["pdf_page"], found[0].start()))
    return starts


def method_fragments(doc, starts, i):
    """Return [(pdf_page, text)] for test i. Two tests may share a page."""
    start_page, start_pos = starts[i]
    end_page, end_pos = starts[i + 1] if i + 1 < len(starts) else (len(doc), None)

    if start_page == end_page:
        return [(start_page, page_text(doc, start_page)[start_pos:end_pos])]
    return [
        (start_page, page_text(doc, start_page)[start_pos:]),
        *((p, page_text(doc, p)) for p in range(start_page + 1, end_page)),
        (end_page, page_text(doc, end_page)[:end_pos]),
    ]


def visual_title(doc, row):
    """Read the printed title by font size. Return (title, number of lines)."""
    page = doc[row["pdf_page"] - 1]
    large = []
    for block in page.get_text("dict", clip=_body_clip(page))["blocks"]:
        for line in block.get("lines", []):
            text = "".join(s["text"] for s in line["spans"]).strip()
            if text and max(s["size"] for s in line["spans"]) >= config.TITLE_MIN_SIZE:
                x0, y0, x1, y1 = line["bbox"]
                large.append({"text": text, "x": (x0 + x1) / 2, "y0": y0, "y1": y1,
                              "x0": x0})
    large.sort(key=lambda line: (line["y0"], line["x0"]))

    heads = [n for n, l in enumerate(large) if l["text"].startswith(row["code"] + " ")]
    if len(heads) != 1:
        raise PipelineError(f"{row['code']}: found {len(heads)} printed titles")

    head = large[heads[0]]
    selected = [head]
    for line in large[heads[0] + 1:]:
        if line["y0"] - selected[-1]["y1"] > 8 or abs(line["x"] - head["x"]) > 120:
            break
        selected.append(line)

    title = ""
    for line in selected:
        joiner = "" if not title or title.endswith("-") else " "
        title += joiner + line["text"]
    return title[len(row["code"]):].strip(), len(selected)
