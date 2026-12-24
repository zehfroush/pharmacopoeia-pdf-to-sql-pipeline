-- Optional example: link JP documents to records of your own application.
-- entity_type and entity_id are generic on purpose. Replace them with a foreign
-- key to your own table. A draft link has not been checked by an expert.
CREATE TABLE jp_entity_links (
  link_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  jp_document_id BIGINT UNSIGNED NOT NULL,
  entity_type VARCHAR(50) NOT NULL,
  entity_id BIGINT UNSIGNED NOT NULL,
  mapping_status ENUM('draft','reviewed','verified','rejected') NOT NULL DEFAULT 'draft',
  mapping_origin ENUM('manual','rule_based','ai_assisted') NOT NULL DEFAULT 'manual',
  mapping_note VARCHAR(1000) DEFAULT NULL,
  UNIQUE KEY uq_jp_entity_link (jp_document_id, entity_type, entity_id),
  CONSTRAINT fk_jp_entity_link_document FOREIGN KEY (jp_document_id)
    REFERENCES jp_documents (document_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
