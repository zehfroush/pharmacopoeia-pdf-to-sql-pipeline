# Database notes

| Table | Holds |
|---|---|
| `jp_releases` | edition or supplement |
| `jp_source_files` | URL, hash, attribution and parser status of a source file |
| `jp_import_runs` | import history; the pipeline does not fill this table |
| `jp_documents` | one General Test: code, title, printed page range, review status |
| `jp_document_sections` | ordered section tree: raw text, repaired text, pages, lineage JSON |

`sql/example_link_table.sql` shows one way to connect these documents to an application's own records.

## Importing

- Use a new, empty database first. Apply `schema.sql`, `seed.sql`, then `output/import.sql`.
- `seed.sql` reserves source file ID 1, which the generated SQL expects.
- The import is a single transaction. Stop on the first error.
- Running it again replaces all General Test sections of that source. Document IDs stay the same and **section IDs change**, so do not store section IDs elsewhere without a plan.
- `sql/verify.sql` counts the rows and lists structural problems. Each one should be 0.

Page numbers are the printed ones. The lineage JSON stores the difference from PDF page positions.
