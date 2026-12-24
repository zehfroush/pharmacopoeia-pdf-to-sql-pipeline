-- Every "problems" value must be 0.
SELECT 'documents' AS item, COUNT(*) AS total FROM jp_documents WHERE document_type = 'general_test'
UNION ALL SELECT 'sections', COUNT(*) FROM jp_document_sections;

SELECT 'inverted page ranges' AS check_name, COUNT(*) AS problems
FROM jp_documents WHERE end_page < start_page
UNION ALL
SELECT 'documents without sections', COUNT(*)
FROM jp_documents d LEFT JOIN jp_document_sections s ON s.document_id = d.document_id
WHERE s.section_id IS NULL
UNION ALL
SELECT 'duplicate section codes', COUNT(*) FROM (
  SELECT 1 FROM jp_document_sections GROUP BY document_id, section_code HAVING COUNT(*) > 1) x
UNION ALL
SELECT 'subsections without a parent', COUNT(*)
FROM jp_document_sections WHERE section_code LIKE '%.%' AND parent_section_id IS NULL
UNION ALL
SELECT 'parent in another document', COUNT(*)
FROM jp_document_sections c JOIN jp_document_sections p ON p.section_id = c.parent_section_id
WHERE p.document_id <> c.document_id
UNION ALL
SELECT 'empty leaf sections', COUNT(*)
FROM jp_document_sections s
LEFT JOIN jp_document_sections c ON c.parent_section_id = s.section_id
WHERE c.section_id IS NULL AND TRIM(COALESCE(s.normalized_text, '')) = '';
