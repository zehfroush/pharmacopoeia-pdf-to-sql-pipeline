# Case study

## Task

Add official reference text to an existing application's database without changing the application's own tables. The host was ordinary shared hosting with MariaDB and user-level Python: no root access and few system tools. That ruled out system PDF utilities, so extraction uses Python libraries only: pypdf for the contents table and PyMuPDF for the body.

## What made it hard

**Page numbers.** The contents table uses printed page numbers, which differ from positions in the file. The pipeline finds one known heading in the body, derives the difference, then confirms every entry against the page it points to.

**Boundaries.** Two tests can share a page. Each test is cut at the exact character where the next heading starts, not at a page break. Headings are found by code, because titles in the contents table contain extraction noise such as `Determinat ion`.

**False headings.** Body text contains numbered lists that look like headings. A number is accepted only if it is the next one in sequence: after 4 comes 4.1 or 5, never 6.

**Percent signs.** The percent glyph extracts as `z`, which is also a real symbol in mass spectrometry. Every isolated `z` was reviewed in context before any rule was written. The rules are specific to this file and should not be reused on another PDF.

## A bug worth mentioning

The first version set the last page of a test to "first page of the next test, minus one". When two tests share a page, that gives a last page before the first page. In the real output this affected 15 of the 97 tests. The end page now comes from the last page that holds text of that test, a regression test covers shared pages, and an inverted range stops the build.

## Results

| Check | Result |
|---|---:|
| General Tests | 97 of 97 |
| Sections | 944 |
| Percent signs repaired | 112 |
| Real *m/z* kept | 50 |
| Charge number *z* kept | 1 |
| Import into an empty MariaDB 10.11, run twice | 97 tests, 944 sections |
| Structural problems found by `sql/verify.sql` | 0 |

Measured on the official PDF in December 2026. The section content is identical to the output of the original scripts, before the code was reorganised for this repository.

## What was not proven

No chemist verified the text line by line. Tables and formulas come out as plain text and may lose their layout. In test 2.45, for example, a fraction is flattened onto two lines. Accented letters are not repaired: *Abbé* comes out as `Abbáe`, and eight such cases were found in tests 2.45, 9.41 and 9.43. The stored parser confidence is a fixed heuristic, not a measured probability.

A few tests also carry a stray line at the end, because the PDF places a chapter heading or a figure caption before the next test's own heading. Known cases are 1.15, 6.14, 9.01 and 9.44. Their last page can be one too high for the same reason.
