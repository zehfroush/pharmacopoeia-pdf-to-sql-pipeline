"""Run every step and stop at the first failed check."""
import hashlib
import json
from collections import Counter

import fitz  # PyMuPDF
from pypdf import PdfReader

from . import config, extract, sql_writer
from .normalize import ISOLATED_Z, LEFTOVER_GLYPHS, normalize
from .sections import classify, empty_leaves, parse_sections
from .toc import PipelineError, build_index


def check_source(pdf_path):
    if not pdf_path.exists():
        raise PipelineError(f"PDF not found: {pdf_path} (see data/SOURCE.md)")
    digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    if digest != config.SOURCE_SHA256:
        raise PipelineError(
            f"SHA-256 is {digest}. The parsing rules were audited for one exact file."
        )


def build_document(doc, row, fragments, page_offset, counts):
    code = row["code"]
    title, title_lines = extract.visual_title(doc, row)

    clean = []
    for pdf_page, text in fragments:
        fixed, stats = normalize(text)
        counts.update(stats)
        clean.append((pdf_page, fixed))

    joined = "\n".join(text for _, text in clean)
    if "\ufffd" in joined or "\x00" in joined or LEFTOVER_GLYPHS.search(joined):
        raise PipelineError(f"{code}: unreadable or unmapped characters remain")
    kept = len(ISOLATED_Z.findall(joined))
    if kept != sum(normalize(t)[1][k] for _, t in fragments
                   for k in ("mz_kept", "charge_z_kept")):
        raise PipelineError(f"{code}: an unexplained isolated z remains")

    raw = parse_sections(fragments, title_lines, page_offset)
    sections = parse_sections(clean, title_lines, page_offset)
    if not sections or [s["code"] for s in raw] != [s["code"] for s in sections]:
        raise PipelineError(f"{code}: raw and normalized sections differ")
    if empty_leaves(sections):
        raise PipelineError(f"{code}: empty sections {empty_leaves(sections)}")

    types = {}
    for raw_section, s in zip(raw, sections):
        s["type"] = types[s["code"]] = classify(s["title"], types.get(s["parent"]))
        s["raw_text"] = raw_section["text"]

    return {
        "code": code,
        "title": title,
        "start_page": row["printed_page"],
        # The last page holding text of this test. "Next start minus one" is
        # wrong whenever two tests share a page.
        "end_page": sections[-1]["end_page"],
        "sections": sections,
    }


def build(pdf_path, out_dir, verify_source=True):
    """Write import.sql and report.json to out_dir. Return the report."""
    if verify_source:
        check_source(pdf_path)

    rows, offset = build_index(PdfReader(str(pdf_path)))
    counts = Counter()
    with fitz.open(str(pdf_path)) as doc:
        starts = extract.find_starts(doc, rows)
        documents = [
            build_document(doc, row, extract.method_fragments(doc, starts, i),
                           offset, counts)
            for i, row in enumerate(rows)
        ]

    inverted = [d["code"] for d in documents if d["end_page"] < d["start_page"]]
    if inverted:
        raise PipelineError(f"Inverted page ranges: {inverted}")

    report = {
        "documents": len(documents),
        "sections": sum(len(d["sections"]) for d in documents),
        "page_offset": offset,
        **counts,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "import.sql").write_text(
        sql_writer.render(documents, offset), encoding="utf-8"
    )
    (out_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
