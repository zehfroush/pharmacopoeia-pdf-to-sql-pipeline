-- JP reference tables only. Contains no records.
SET NAMES utf8mb4;
CREATE TABLE `jp_releases` (
  `release_id` bigint(20) UNSIGNED NOT NULL,
  `edition_number` smallint(5) UNSIGNED NOT NULL,
  `release_code` varchar(80) NOT NULL,
  `release_type` enum('edition','supplement','errata','partial_revision','other') NOT NULL,
  `language_code` varchar(10) NOT NULL DEFAULT 'en',
  `official_title` varchar(500) NOT NULL,
  `notification_no` varchar(150) DEFAULT NULL,
  `official_date` date DEFAULT NULL,
  `effective_date` date DEFAULT NULL,
  `transition_end_date` date DEFAULT NULL,
  `source_authority` varchar(200) NOT NULL DEFAULT 'Ministry of Health, Labour and Welfare (MHLW)',
  `source_page_url` varchar(1000) DEFAULT NULL,
  `is_translation` tinyint(1) NOT NULL DEFAULT 0,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime(3) NOT NULL DEFAULT current_timestamp(3),
  `updated_at` datetime(3) NOT NULL DEFAULT current_timestamp(3) ON UPDATE current_timestamp(3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `jp_source_files` (
  `source_file_id` bigint(20) UNSIGNED NOT NULL,
  `release_id` bigint(20) UNSIGNED NOT NULL,
  `source_role` enum('general_tests','monographs_a_l','monographs_m_z','crude_drugs','general_information','ir_spectra','uv_vis_spectra','supplement','errata','other') NOT NULL,
  `official_title` varchar(500) NOT NULL,
  `source_url` varchar(1000) NOT NULL,
  `local_path` varchar(1000) DEFAULT NULL,
  `mime_type` varchar(100) NOT NULL DEFAULT 'application/pdf',
  `file_size_bytes` bigint(20) UNSIGNED DEFAULT NULL,
  `sha256` char(64) DEFAULT NULL,
  `licence_basis` varchar(100) NOT NULL DEFAULT 'REVIEW_SOURCE_TERMS',
  `attribution_text` varchar(1000) DEFAULT NULL,
  `downloaded_at` datetime(3) DEFAULT NULL,
  `source_checked_at` datetime(3) DEFAULT NULL,
  `parser_status` enum('pending','ready','processing','parsed','failed','needs_review') NOT NULL DEFAULT 'pending',
  `created_at` datetime(3) NOT NULL DEFAULT current_timestamp(3),
  `updated_at` datetime(3) NOT NULL DEFAULT current_timestamp(3) ON UPDATE current_timestamp(3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `jp_import_runs` (
  `import_run_id` bigint(20) UNSIGNED NOT NULL,
  `source_file_id` bigint(20) UNSIGNED NOT NULL,
  `parser_name` varchar(150) NOT NULL,
  `parser_version` varchar(80) NOT NULL,
  `status` enum('started','completed','completed_with_warnings','failed') NOT NULL DEFAULT 'started',
  `documents_found` int(10) UNSIGNED NOT NULL DEFAULT 0,
  `documents_imported` int(10) UNSIGNED NOT NULL DEFAULT 0,
  `sections_imported` int(10) UNSIGNED NOT NULL DEFAULT 0,
  `warning_count` int(10) UNSIGNED NOT NULL DEFAULT 0,
  `error_count` int(10) UNSIGNED NOT NULL DEFAULT 0,
  `log_text` mediumtext DEFAULT NULL,
  `started_at` datetime(3) NOT NULL DEFAULT current_timestamp(3),
  `finished_at` datetime(3) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `jp_documents` (
  `document_id` bigint(20) UNSIGNED NOT NULL,
  `source_file_id` bigint(20) UNSIGNED NOT NULL,
  `canonical_key` varchar(300) NOT NULL,
  `document_type` enum('monograph','general_test','general_notice','general_rule','general_information','reference_spectrum','appendix','other') NOT NULL,
  `document_code` varchar(120) DEFAULT NULL,
  `official_title` varchar(500) NOT NULL,
  `alternative_title` varchar(500) DEFAULT NULL,
  `start_page` int(10) UNSIGNED DEFAULT NULL,
  `end_page` int(10) UNSIGNED DEFAULT NULL,
  `raw_text` mediumtext DEFAULT NULL,
  `raw_text_sha256` char(64) DEFAULT NULL,
  `supersedes_document_id` bigint(20) UNSIGNED DEFAULT NULL,
  `parser_confidence` decimal(5,4) DEFAULT NULL,
  `review_status` enum('unreviewed','auto_parsed','needs_review','verified') NOT NULL DEFAULT 'unreviewed',
  `created_at` datetime(3) NOT NULL DEFAULT current_timestamp(3),
  `updated_at` datetime(3) NOT NULL DEFAULT current_timestamp(3) ON UPDATE current_timestamp(3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `jp_document_sections` (
  `section_id` bigint(20) UNSIGNED NOT NULL,
  `document_id` bigint(20) UNSIGNED NOT NULL,
  `parent_section_id` bigint(20) UNSIGNED DEFAULT NULL,
  `section_order` int(10) UNSIGNED NOT NULL DEFAULT 0,
  `section_code` varchar(120) DEFAULT NULL,
  `section_title` varchar(500) DEFAULT NULL,
  `section_type` enum('definition','description','identification','purity','assay','tests','specific_tests','performance_tests','storage','containers','labeling','reference_standards','reagents','procedure','calculation','acceptance_criteria','other') NOT NULL DEFAULT 'other',
  `start_page` int(10) UNSIGNED DEFAULT NULL,
  `end_page` int(10) UNSIGNED DEFAULT NULL,
  `raw_text` mediumtext DEFAULT NULL,
  `normalized_text` mediumtext DEFAULT NULL,
  `derived_data_json` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (`derived_data_json` is null or json_valid(`derived_data_json`)),
  `parser_confidence` decimal(5,4) DEFAULT NULL,
  `created_at` datetime(3) NOT NULL DEFAULT current_timestamp(3),
  `updated_at` datetime(3) NOT NULL DEFAULT current_timestamp(3) ON UPDATE current_timestamp(3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

ALTER TABLE `jp_releases`
  ADD PRIMARY KEY (`release_id`),
  ADD UNIQUE KEY `uq_jp_release_code` (`release_code`),
  ADD KEY `idx_jp_release_edition` (`edition_number`),
  ADD KEY `idx_jp_release_language` (`language_code`);

ALTER TABLE `jp_releases`
  MODIFY `release_id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

ALTER TABLE `jp_source_files`
  ADD PRIMARY KEY (`source_file_id`),
  ADD KEY `idx_jp_source_release` (`release_id`),
  ADD KEY `idx_jp_source_role` (`source_role`),
  ADD KEY `idx_jp_source_sha256` (`sha256`);

ALTER TABLE `jp_source_files`
  MODIFY `source_file_id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

ALTER TABLE `jp_import_runs`
  ADD PRIMARY KEY (`import_run_id`),
  ADD KEY `idx_jp_import_source` (`source_file_id`),
  ADD KEY `idx_jp_import_status` (`status`);

ALTER TABLE `jp_import_runs`
  MODIFY `import_run_id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

ALTER TABLE `jp_documents`
  ADD PRIMARY KEY (`document_id`),
  ADD UNIQUE KEY `uq_jp_document_source_key` (`source_file_id`,`canonical_key`),
  ADD KEY `idx_jp_document_key` (`canonical_key`),
  ADD KEY `idx_jp_document_type` (`document_type`),
  ADD KEY `idx_jp_document_code` (`document_code`),
  ADD KEY `idx_jp_document_title` (`official_title`),
  ADD KEY `fk_jp_document_supersedes` (`supersedes_document_id`);

ALTER TABLE `jp_documents`
  MODIFY `document_id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

ALTER TABLE `jp_document_sections`
  ADD PRIMARY KEY (`section_id`),
  ADD KEY `idx_jp_section_document` (`document_id`,`section_order`),
  ADD KEY `idx_jp_section_type` (`section_type`),
  ADD KEY `idx_jp_section_parent` (`parent_section_id`);

ALTER TABLE `jp_document_sections`
  MODIFY `section_id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

ALTER TABLE `jp_source_files`
  ADD CONSTRAINT `fk_jp_source_release` FOREIGN KEY (`release_id`) REFERENCES `jp_releases` (`release_id`) ON UPDATE CASCADE;

ALTER TABLE `jp_import_runs`
  ADD CONSTRAINT `fk_jp_import_source` FOREIGN KEY (`source_file_id`) REFERENCES `jp_source_files` (`source_file_id`) ON UPDATE CASCADE;

ALTER TABLE `jp_documents`
  ADD CONSTRAINT `fk_jp_document_source` FOREIGN KEY (`source_file_id`) REFERENCES `jp_source_files` (`source_file_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_jp_document_supersedes` FOREIGN KEY (`supersedes_document_id`) REFERENCES `jp_documents` (`document_id`) ON DELETE SET NULL ON UPDATE CASCADE;

ALTER TABLE `jp_document_sections`
  ADD CONSTRAINT `fk_jp_section_document` FOREIGN KEY (`document_id`) REFERENCES `jp_documents` (`document_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_jp_section_parent` FOREIGN KEY (`parent_section_id`) REFERENCES `jp_document_sections` (`section_id`) ON DELETE SET NULL ON UPDATE CASCADE;
