"""Step 1: read the table of contents and check every entry against the body."""
import re

from . import config


class PipelineError(RuntimeError):
    """A check failed, so no SQL may be generated."""


def clean_spaces(text):
    return re.sub(r"\s+", " ", text).strip()


def parse_toc(reader):
    toc_text = "\n".join(
        (reader.pages[p - 1].extract_text() or "") for p in config.TOC_PAGES
    )
    entries = []
    current = None
    inside = False

    for raw in toc_text.splitlines():
        line = raw.strip()
        if "General Tests, Processes and Apparatus" in line:
            inside = True
            continue
        if not inside:
            continue
        if line.startswith("Official Monographs"):
            break

        m = re.match(r"^(\d\.\d{2})\s+(.+)$", line)
        if m:
            current = {"code": m.group(1), "raw": m.group(2)}
            entries.append(current)
        elif current and not re.search(r"\d+\s*$", current["raw"]):
            # A long title wraps; its page number is on a later line.
            current["raw"] += " " + line

    cleaned = []
    for item in entries:
        raw = clean_spaces(item["raw"])
        m = re.match(r"^(.*?)(?:\.{2,}|\s+)(\d+)\s*$", raw) or re.match(
            r"^(.*?)(\d+)\s*$", raw
        )
        if not m:
            raise PipelineError(f"{item['code']}: no page number in the contents")
        title = clean_spaces(re.sub(r"\.{2,}\s*$", "", m.group(1)))
        cleaned.append(
            {"code": item["code"], "title": title, "printed_page": int(m.group(2))}
        )
    return cleaned


def find_page_offset(reader):
    """PDF page position minus printed page number."""
    pat = re.compile(
        rf"(?m)^\s*{re.escape(config.ANCHOR_CODE)}\s+{re.escape(config.ANCHOR_TITLE)}"
    )
    for pdf_page in range(max(config.TOC_PAGES) + 1, len(reader.pages) + 1):
        if pat.search(reader.pages[pdf_page - 1].extract_text() or ""):
            return pdf_page - config.ANCHOR_PRINTED_PAGE
    raise PipelineError("Could not locate the anchor heading in the body")


def validate_entry(reader, code, title, pdf_page):
    """Look for the code and title words within one page of where they belong."""
    pages = range(max(1, pdf_page - 1), min(len(reader.pages), pdf_page + 1) + 1)
    checked = [(reader.pages[p - 1].extract_text() or "") for p in pages]
    code_pat = re.compile(rf"(?<!\d){re.escape(code)}(?!\d)")
    words = [w.lower() for w in re.findall(r"[A-Za-z]+", title) if len(w) >= 4][:4]
    needed = min(2, len(words))

    with_code = [t.lower() for t in checked if code_pat.search(t)]
    if any(sum(w in t for w in words) >= needed for t in with_code):
        return "matched"
    return "code_only" if with_code else "not_found"


def build_index(reader):
    """Return (rows, page_offset), or raise if any entry is not confirmed."""
    entries = parse_toc(reader)
    if len(entries) != config.EXPECTED_COUNT:
        raise PipelineError(
            f"Expected {config.EXPECTED_COUNT} contents entries, found {len(entries)}"
        )
    offset = find_page_offset(reader)
    for e in entries:
        e["pdf_page"] = e["printed_page"] + offset
        e["status"] = validate_entry(reader, e["code"], e["title"], e["pdf_page"])
    bad = [f"{e['code']} ({e['status']})" for e in entries if e["status"] != "matched"]
    if bad:
        raise PipelineError("Contents entries not matched: " + ", ".join(bad))
    return entries, offset
