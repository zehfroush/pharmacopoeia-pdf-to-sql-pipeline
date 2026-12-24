-- For a new, empty sandbox database only. The generated SQL expects source ID 1.
INSERT INTO jp_releases
  (release_id, edition_number, release_code, release_type, official_title, is_translation)
VALUES
  (1, 18, 'JP18-EN', 'edition', 'Japanese Pharmacopoeia Eighteenth Edition (English)', 1);

INSERT INTO jp_source_files
  (source_file_id, release_id, source_role, official_title, source_url, sha256,
   attribution_text, parser_status)
VALUES
  (1, 1, 'general_tests', 'JP18 English General Tests',
   'https://www.mhlw.go.jp/content/11120000/000945683.pdf',
   '0242677d3e714f19e84adb982528d5382e9f9fe1a0db2fab58c6a844fb269f26',
   'Source: Ministry of Health, Labour and Welfare (Japan). Text extracted and edited by software; not an official version.',
   'ready');
