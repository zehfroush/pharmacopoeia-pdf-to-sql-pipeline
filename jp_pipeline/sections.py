"""Step 3: rebuild the numbered section tree inside one General Test."""
import re

CODE_ONLY = re.compile(r"^\s*(\d+(?:\.\d+)*)\.\s*$")
CODE_TITLE = re.compile(r"^\s*(\d+(?:\.\d+)*)\.\s+(.+?)\s*$")


def valid_transition(previous_code, current_code):
    """Accept only the next number in sequence, so list items are not headings."""
    current = tuple(int(x) for x in current_code.split("."))
    if previous_code is None:
        return current == (1,)
    previous = tuple(int(x) for x in previous_code.split("."))
    if len(current) > len(previous):  # 4 -> 4.1
        return current == previous + (1,)
    parent = current[:-1]  # 4.1.2 -> 4.2, 6.3 -> 7
    return (
        previous[: len(parent)] == parent
        and current[-1] == previous[len(parent)] + 1
    )


def _extend_title(lines, index, title):
    """Join a heading that visibly continues on the next one or two lines."""
    j = index
    while j + 1 < len(lines) and j - index < 2:
        unfinished = title.count("(") > title.count(")") or re.search(
            r"\b(for|of|and|or|with|to|in|on)\s*$", title.lower()
        )
        following = lines[j + 1][0].strip()
        if not unfinished or CODE_ONLY.match(following) or CODE_TITLE.match(following):
            break
        title = f"{title} {following}".strip()
        j += 1
    return title, j


def _find_headings(lines):
    headings = []
    previous = None
    i = 0
    while i < len(lines):
        text = lines[i][0].strip()
        with_title = CODE_TITLE.match(text)
        match = with_title or CODE_ONLY.match(text)
        if match and valid_transition(previous, match.group(1)):
            end = i
            title = None
            if with_title:
                title = with_title.group(2)
            else:  # the number and the title are on separate lines
                j = i + 1
                while j < len(lines) and not lines[j][0].strip():
                    j += 1
                if j < len(lines):
                    title, end = _extend_title(lines, j, lines[j][0].strip())
            if title is not None:
                previous = match.group(1)
                headings.append(
                    {"start": i, "end": end, "code": previous, "title": title}
                )
                i = end
        i += 1
    return headings


def parse_sections(fragments, title_lines, page_offset):
    """Return ordered sections with printed page numbers and parent codes."""
    lines = [
        (line, pdf_page - page_offset)
        for pdf_page, text in fragments
        for line in text.replace("\r\n", "\n").replace("\r", "\n").splitlines()
    ]

    # Drop the test's own title, which may wrap over several lines.
    index = removed = 0
    while index < len(lines) and removed < title_lines:
        removed += bool(lines[index][0].strip())
        index += 1
    lines = lines[index:]

    headings = _find_headings(lines)
    sections = []

    def add(code, title, content, heading_page=None):
        content = [x for x in content if x[0].strip()]
        if heading_page is None and not content:
            return
        sections.append(
            {
                "code": code,
                "parent": code.rpartition(".")[0] or None,
                "title": title,
                "start_page": heading_page or content[0][1],
                "end_page": content[-1][1] if content else heading_page,
                "text": "\n".join(x[0] for x in content).strip(),
            }
        )

    first = headings[0]["start"] if headings else len(lines)
    add("INTRO", "Introduction", lines[:first])
    for n, h in enumerate(headings):
        stop = headings[n + 1]["start"] if n + 1 < len(headings) else len(lines)
        add(h["code"], h["title"], lines[h["end"] + 1: stop], lines[h["start"]][1])
    return sections


def empty_leaves(sections):
    """Codes of sections with neither text nor child sections."""
    parents = {s["parent"] for s in sections}
    return [s["code"] for s in sections if not s["text"] and s["code"] not in parents]


def classify(title, parent_type=None):
    """Map a section title to a schema enum value, else inherit the parent's."""
    x = title.lower().strip()
    rules = [
        ("description", x == "introduction"),
        ("definition", "definition" in x),
        ("identification", "identification" in x),
        ("purity", "purity" in x),
        ("assay", x == "assay" or "internal standard" in x or "calibration curve" in x),
        ("calculation", "calculation" in x),
        ("acceptance_criteria",
         any(w in x for w in ("acceptance", "interpretation", "criteria"))),
        ("performance_tests",
         any(w in x for w in ("system suitability", "apparatus suitability",
                              "performance"))),
        ("specific_tests", "specific" in x and "test" in x),
        ("procedure", x == "procedure" or x.startswith("method for")),
        ("reagents", "reagent" in x or "test solution" in x),
        ("reference_standards", "reference standard" in x),
        ("storage", "storage" in x),
        ("containers", "container" in x),
        ("labeling", "label" in x),
        ("tests", "test" in x),
    ]
    for section_type, matched in rules:
        if matched:
            return section_type
    return parent_type or "other"
