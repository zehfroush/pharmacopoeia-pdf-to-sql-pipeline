# Pharmacopoeia PDF-to-SQL Pipeline

Turns the General Tests chapter of the Japanese Pharmacopoeia (JP18, English), a 420-page PDF, into a clean, traceable set of MariaDB tables.

**97 General Tests · 944 numbered sections · every row keeps its raw text, its repaired text and its printed page numbers**

[![tests](https://github.com/zehfroush/pharmacopoeia-pdf-to-sql-pipeline/actions/workflows/tests.yml/badge.svg)](https://github.com/zehfroush/pharmacopoeia-pdf-to-sql-pipeline/actions/workflows/tests.yml)

```mermaid
flowchart LR
  A[Official PDF] --> B[Read contents table<br/>and align page numbers]
  B --> C[Cut the body<br/>into 97 tests]
  C --> D[Repair broken glyphs]
  D --> E[Rebuild the<br/>section tree]
  E --> F[import.sql<br/>for human review]
  F --> G[(MariaDB)]
```

## The problem

A pharmacopoeia is the official rulebook for testing medicines. A laboratory application needs to look up one numbered section of it, not search a 420-page PDF. Copying the text out does not work, because the PDF's fonts map some symbols to the wrong characters:

| Printed in the PDF | What extraction returns | Repair |
|---|---|---|
| 5% | `5z` | `z` becomes `%` |
| m/z (a real letter z) | `m/z` | kept |
| 25°C | `259C` | `9C` after a digit becomes `°C` |
| filter, flask, off | `ˆlter`, `‰ask`, `oŠ` | ligatures restored |

A percent sign that silently becomes a letter is a serious error in a laboratory reference. All 163 isolated `z` characters in the source were reviewed: 112 are percent signs, 50 belong to *m/z*, and one is a charge number. The rules encode exactly that result.

## See the result

[sample/](sample/README.md) shows three finished tests, with raw and repaired text side by side. No installation needed.

## How it stays trustworthy

- **It stops instead of guessing.** A missing heading, an unexplained `z`, an empty section or a page range that runs backwards ends the run, and no SQL is written.
- **It accepts one exact file.** The rules were audited against one PDF, so its SHA-256 is checked first.
- **It never touches a database.** The output is one transactional SQL file that a person reviews and imports.
- **Every section can be traced.** Raw text is stored next to repaired text, with printed page numbers.
- **It runs on ordinary shared hosting.** Two Python libraries, no root access, no paid API.

## Run it

```sh
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Download the PDF named in [data/SOURCE.md](data/SOURCE.md) to `data/000945683.pdf`, then:

```sh
python -m jp_pipeline
```

This writes `output/import.sql` and `output/report.json`. To load the result into a **new, empty** database:

```sh
cat sql/schema.sql sql/seed.sql output/import.sql | mariadb --default-character-set=utf8mb4 YOUR_DATABASE
mariadb -t YOUR_DATABASE < sql/verify.sql
```

### Try it without the official PDF

The repository includes a generator for an invented PDF with the same layout traps:

```sh
python tests/make_sample_pdf.py sample.pdf
python -m jp_pipeline --pdf sample.pdf --skip-hash-check
python -m unittest discover -t . -s tests
```

Every push runs the tests and imports this sample into an empty MariaDB twice, to check that a repeat import gives the same clean result.

## Where things are

| Path | Contents |
|---|---|
| `jp_pipeline/toc.py` | contents table, page alignment |
| `jp_pipeline/extract.py` | boundaries of each test, printed titles |
| `jp_pipeline/normalize.py` | glyph repair |
| `jp_pipeline/sections.py` | section tree and section types |
| `jp_pipeline/sql_writer.py` | SQL output |
| `sample/` | finished output for three tests |
| `sql/` | schema, sandbox seed, verification queries, example link table |
| [docs/case-study.md](docs/case-study.md) | the engineering story and its limits |
| [docs/database.md](docs/database.md) | tables and import notes |

## Limits

- Checks are structural. They do not prove that the text is scientifically correct or that tables and formulas are complete.
- Only the JP18 General Tests are covered, not monographs or supplements.
- This is not an official version of the pharmacopoeia and must not be used as a laboratory procedure.

## Licence

The code is released under the [MIT licence](LICENSE). It depends on [PyMuPDF](https://github.com/pymupdf/PyMuPDF), which is licensed separately under AGPL-3.0 or a commercial licence. If you distribute a product or run a service that includes PyMuPDF, check its terms.

The PDF and the full extracted text are not included. The three sample tests come from the Japanese Ministry of Health, Labour and Welfare and keep [their own terms](sample/README.md#source-and-terms); the MIT licence does not cover them.

Built by [Pouya Zehfroush](https://github.com/zehfroush), with AI assistance for coding and review.
