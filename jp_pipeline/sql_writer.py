"""Step 4: write one transactional SQL file. Nothing here opens a database."""
import json

from . import config


def quote(value):
    if value is None:
        return "NULL"
    text = str(value).replace("\x00", "").replace("\\", "\\\\").replace("'", "''")
    return f"'{text}'"


def _documents_sql(documents):
    rows = ",\n".join(
        "("
        + ", ".join(
            [
                str(config.SOURCE_FILE_ID),
                quote(f"{config.KEY_PREFIX}:{d['code']}"),
                "'general_test'",
                quote(d["code"]),
                quote(d["title"]),
                str(d["start_page"]),
                str(d["end_page"]),
                config.PARSER_CONFIDENCE,
                "'auto_parsed'",
            ]
        )
        + ")"
        for d in documents
    )
    return f"""INSERT INTO `jp_documents`
(`source_file_id`, `canonical_key`, `document_type`, `document_code`,
 `official_title`, `start_page`, `end_page`, `parser_confidence`, `review_status`)
VALUES
{rows}
ON DUPLICATE KEY UPDATE
  `document_type` = VALUES(`document_type`),
  `document_code` = VALUES(`document_code`),
  `official_title` = VALUES(`official_title`),
  `start_page` = VALUES(`start_page`),
  `end_page` = VALUES(`end_page`),
  `parser_confidence` = VALUES(`parser_confidence`),
  `review_status` = VALUES(`review_status`);"""


def _section_var(code):
    return "@sec_" + code.replace(".", "_")


def _sections_sql(document, page_offset):
    lineage = quote(
        json.dumps(
            {
                "source": "JP18-EN",
                "source_file_id": config.SOURCE_FILE_ID,
                "document_code": document["code"],
                "raw_source": "PyMuPDF",
                "normalized_parser": "jp18_v3_audited",
                "page_basis": "official_printed_jp_page",
                "pdf_printed_page_offset": page_offset,
                "percent_glyph_rule":
                    "audited_z_to_percent_except_m_over_z_and_charge_number_z",
            },
            separators=(",", ":"),
        )
    )
    yield (
        "SET @doc = (SELECT `document_id` FROM `jp_documents` "
        f"WHERE `source_file_id` = {config.SOURCE_FILE_ID} "
        f"AND `canonical_key` = {quote(config.KEY_PREFIX + ':' + document['code'])});"
    )
    for order, s in enumerate(document["sections"], start=1):
        parent = _section_var(s["parent"]) if s["parent"] else "NULL"
        yield (
            "INSERT INTO `jp_document_sections` "
            "(`document_id`,`parent_section_id`,`section_order`,`section_code`,"
            "`section_title`,`section_type`,`start_page`,`end_page`,`raw_text`,"
            "`normalized_text`,`derived_data_json`,`parser_confidence`) VALUES ("
            f"@doc,{parent},{order},{quote(s['code'])},{quote(s['title'])},"
            f"{quote(s['type'])},{s['start_page']},{s['end_page']},"
            f"{quote(s['raw_text'])},{quote(s['text'])},{lineage},"
            f"{config.PARSER_CONFIDENCE});"
        )
        yield f"SET {_section_var(s['code'])} = LAST_INSERT_ID();"


def render(documents, page_offset):
    parts = [
        "-- JP18 General Tests import. Generated file: review before running.",
        "-- Replaces every General Test section of source file "
        f"{config.SOURCE_FILE_ID}; section IDs change on each run.",
        "SET NAMES utf8mb4;",
        "SET @old_sql_mode = @@SESSION.sql_mode;",
        "SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION';",
        "START TRANSACTION;",
        _documents_sql(documents),
        ("DELETE s FROM `jp_document_sections` s "
        "JOIN `jp_documents` d ON d.`document_id` = s.`document_id` "
        f"WHERE d.`source_file_id` = {config.SOURCE_FILE_ID} "
        "AND d.`document_type` = 'general_test';"),
    ]
    for d in documents:
        parts.extend(_sections_sql(d, page_offset))
    parts += ["COMMIT;", "SET SESSION sql_mode = @old_sql_mode;", ""]
    return "\n".join(parts)
