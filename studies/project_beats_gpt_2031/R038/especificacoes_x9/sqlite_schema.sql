-- GPT2031 corpus contract R038.corpus.v1. SQLite 3.37+; JSON1 required.
-- Every connection must enable foreign_keys before starting a transaction.
PRAGMA foreign_keys = ON;
CREATE TABLE schema_version(version TEXT PRIMARY KEY, scope TEXT NOT NULL) STRICT;
INSERT INTO schema_version VALUES('R038.corpus.v1','portable metadata ledger; no semantic vector search implemented');
CREATE TABLE artifact(
 sha256 TEXT PRIMARY KEY CHECK(length(sha256)=64 AND sha256 NOT GLOB '*[^0-9a-f]*'),
 byte_length INTEGER NOT NULL CHECK(byte_length>=0), media_type TEXT NOT NULL,
 storage_uri TEXT NOT NULL, registered_at_utc TEXT NOT NULL
) STRICT;
CREATE TABLE source(
 source_id TEXT PRIMARY KEY, locator TEXT NOT NULL, declared_author TEXT NOT NULL,
 visibility TEXT NOT NULL CHECK(visibility IN('public','integral_only','unclassified'))
) STRICT;
CREATE TABLE revision(
 revision_id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES source(source_id),
 revision_no INTEGER NOT NULL CHECK(revision_no>=1), raw_sha256 TEXT NOT NULL REFERENCES artifact(sha256),
 supersedes_revision_id TEXT REFERENCES revision(revision_id), observed_at_utc TEXT NOT NULL,
 UNIQUE(source_id,revision_no), UNIQUE(source_id,revision_id)
) STRICT;
CREATE TRIGGER revision_parent BEFORE INSERT ON revision WHEN NEW.supersedes_revision_id IS NOT NULL BEGIN
 SELECT CASE WHEN NOT EXISTS(SELECT 1 FROM revision p WHERE p.revision_id=NEW.supersedes_revision_id AND p.source_id=NEW.source_id AND p.revision_no<NEW.revision_no) THEN RAISE(ABORT,'revision parent mismatch') END;
END;
CREATE TABLE active_revision(
 source_id TEXT PRIMARY KEY REFERENCES source(source_id), revision_id TEXT NOT NULL,
 FOREIGN KEY(source_id,revision_id) REFERENCES revision(source_id,revision_id)
) STRICT;
CREATE TABLE extraction(
 extraction_id TEXT PRIMARY KEY, revision_id TEXT NOT NULL REFERENCES revision(revision_id),
 extracted_sha256 TEXT REFERENCES artifact(sha256), extractor_profile_sha256 TEXT NOT NULL,
 state TEXT NOT NULL CHECK(state IN('complete','partial','failed','opaque')),
 pages_total INTEGER CHECK(pages_total>=0), pages_processed INTEGER CHECK(pages_processed>=0),
 CHECK(pages_total IS NULL OR pages_processed IS NULL OR pages_processed<=pages_total),
 CHECK(state NOT IN('complete','partial') OR extracted_sha256 IS NOT NULL)
) STRICT;
CREATE TABLE chunk(
 chunk_sha256 TEXT PRIMARY KEY CHECK(length(chunk_sha256)=64 AND chunk_sha256 NOT GLOB '*[^0-9a-f]*'),
 utf8_text TEXT NOT NULL, byte_length INTEGER NOT NULL CHECK(byte_length=length(CAST(utf8_text AS BLOB)))
) STRICT;
CREATE TABLE occurrence(
 occurrence_id TEXT PRIMARY KEY, extraction_id TEXT NOT NULL REFERENCES extraction(extraction_id),
 chunk_sha256 TEXT NOT NULL REFERENCES chunk(chunk_sha256), start_byte INTEGER NOT NULL CHECK(start_byte>=0),
 end_byte INTEGER NOT NULL CHECK(end_byte>start_byte), page_index_1 INTEGER CHECK(page_index_1>=1),
 locator_json TEXT NOT NULL CHECK(json_valid(locator_json)), UNIQUE(extraction_id,start_byte,end_byte,chunk_sha256)
) STRICT;
CREATE TRIGGER occurrence_length BEFORE INSERT ON occurrence BEGIN
 SELECT CASE WHEN (NEW.end_byte-NEW.start_byte) != (SELECT byte_length FROM chunk WHERE chunk_sha256=NEW.chunk_sha256) THEN RAISE(ABORT,'occurrence byte span mismatch') END;
END;
CREATE TABLE embedding_profile(
 profile_id TEXT PRIMARY KEY CHECK(length(profile_id)=64 AND profile_id NOT GLOB '*[^0-9a-f]*'),
 model_id TEXT NOT NULL, model_revision TEXT NOT NULL, weights_sha256 TEXT NOT NULL,
 preprocessing_sha256 TEXT NOT NULL, dimensions INTEGER NOT NULL CHECK(dimensions BETWEEN 1 AND 16000),
 dtype TEXT NOT NULL CHECK(dtype='float32-le'), normalization TEXT NOT NULL CHECK(normalization IN('none','l2')),
 distance TEXT NOT NULL CHECK(distance IN('cosine','l2','inner_product')),
 purpose TEXT NOT NULL CHECK(purpose IN('test_fixture','production')),
 configuration_json TEXT NOT NULL CHECK(json_valid(configuration_json)), UNIQUE(profile_id,dimensions)
) STRICT;
CREATE TABLE embedding(
 profile_id TEXT NOT NULL, chunk_sha256 TEXT NOT NULL REFERENCES chunk(chunk_sha256), dimensions INTEGER NOT NULL,
 vector_f32_le BLOB NOT NULL, vector_sha256 TEXT NOT NULL,
 PRIMARY KEY(profile_id,chunk_sha256), FOREIGN KEY(profile_id,dimensions) REFERENCES embedding_profile(profile_id,dimensions),
 CHECK(length(vector_f32_le)=4*dimensions), CHECK(length(vector_sha256)=64)
) STRICT;
CREATE TABLE observation(
 observation_id TEXT PRIMARY KEY, run_id TEXT NOT NULL, epoch_id TEXT NOT NULL,
 quantity TEXT NOT NULL, unit TEXT NOT NULL,
 value_state TEXT NOT NULL CHECK(value_state IN('present','absent','invalid','stale')),
 value_real REAL, evidence_kind TEXT NOT NULL CHECK(evidence_kind IN('direct','inferred','retrospective','none')),
 raw_sha256 TEXT NOT NULL REFERENCES artifact(sha256),
 CHECK((value_state IN('present','stale') AND value_real IS NOT NULL) OR (value_state IN('absent','invalid') AND value_real IS NULL)),
 CHECK(value_real IS NULL OR value_real BETWEEN -1.7976931348623157e308 AND 1.7976931348623157e308)
) STRICT;
CREATE TABLE contract_document(
 document_id TEXT PRIMARY KEY, contract_schema TEXT NOT NULL, raw_sha256 TEXT NOT NULL REFERENCES artifact(sha256),
 validation_state TEXT NOT NULL CHECK(validation_state IN('unvalidated','accepted','rejected','partial')),
 validator_sha256 TEXT, result_sha256 TEXT REFERENCES artifact(sha256),
 CHECK(validation_state='unvalidated' OR (validator_sha256 IS NOT NULL AND result_sha256 IS NOT NULL))
) STRICT;
CREATE TABLE outbox(
 operation_id TEXT PRIMARY KEY, operation_kind TEXT NOT NULL, payload_sha256 TEXT NOT NULL REFERENCES artifact(sha256),
 created_at_utc TEXT NOT NULL
) STRICT;
CREATE TABLE delivery_receipt(
 operation_id TEXT PRIMARY KEY REFERENCES outbox(operation_id), server_receipt_sha256 TEXT NOT NULL REFERENCES artifact(sha256),
 acknowledged_at_utc TEXT NOT NULL
) STRICT;
CREATE INDEX occurrence_chunk ON occurrence(chunk_sha256);
CREATE INDEX revision_source ON revision(source_id,revision_no);
CREATE INDEX observation_run_epoch ON observation(run_id,epoch_id);
CREATE VIEW current_occurrence AS
 SELECT o.*,r.source_id,r.revision_id,s.visibility
 FROM occurrence o JOIN extraction e USING(extraction_id) JOIN revision r USING(revision_id)
 JOIN active_revision a ON a.source_id=r.source_id AND a.revision_id=r.revision_id
 JOIN source s ON s.source_id=r.source_id;
-- Immutable facts. active_revision is the sole mutable pointer in this DDL.
CREATE TRIGGER artifact_no_update BEFORE UPDATE ON artifact BEGIN SELECT RAISE(ABORT,'immutable artifact'); END;
CREATE TRIGGER artifact_no_delete BEFORE DELETE ON artifact BEGIN SELECT RAISE(ABORT,'immutable artifact'); END;
CREATE TRIGGER source_no_update BEFORE UPDATE ON source BEGIN SELECT RAISE(ABORT,'immutable source'); END;
CREATE TRIGGER source_no_delete BEFORE DELETE ON source BEGIN SELECT RAISE(ABORT,'immutable source'); END;
CREATE TRIGGER revision_no_update BEFORE UPDATE ON revision BEGIN SELECT RAISE(ABORT,'immutable revision'); END;
CREATE TRIGGER revision_no_delete BEFORE DELETE ON revision BEGIN SELECT RAISE(ABORT,'immutable revision'); END;
CREATE TRIGGER extraction_no_update BEFORE UPDATE ON extraction BEGIN SELECT RAISE(ABORT,'immutable extraction'); END;
CREATE TRIGGER extraction_no_delete BEFORE DELETE ON extraction BEGIN SELECT RAISE(ABORT,'immutable extraction'); END;
CREATE TRIGGER chunk_no_update BEFORE UPDATE ON chunk BEGIN SELECT RAISE(ABORT,'immutable chunk'); END;
CREATE TRIGGER chunk_no_delete BEFORE DELETE ON chunk BEGIN SELECT RAISE(ABORT,'immutable chunk'); END;
CREATE TRIGGER occurrence_no_update BEFORE UPDATE ON occurrence BEGIN SELECT RAISE(ABORT,'immutable occurrence'); END;
CREATE TRIGGER occurrence_no_delete BEFORE DELETE ON occurrence BEGIN SELECT RAISE(ABORT,'immutable occurrence'); END;
CREATE TRIGGER embedding_profile_no_update BEFORE UPDATE ON embedding_profile BEGIN SELECT RAISE(ABORT,'immutable embedding_profile'); END;
CREATE TRIGGER embedding_profile_no_delete BEFORE DELETE ON embedding_profile BEGIN SELECT RAISE(ABORT,'immutable embedding_profile'); END;
CREATE TRIGGER embedding_no_update BEFORE UPDATE ON embedding BEGIN SELECT RAISE(ABORT,'immutable embedding'); END;
CREATE TRIGGER embedding_no_delete BEFORE DELETE ON embedding BEGIN SELECT RAISE(ABORT,'immutable embedding'); END;
CREATE TRIGGER observation_no_update BEFORE UPDATE ON observation BEGIN SELECT RAISE(ABORT,'immutable observation'); END;
CREATE TRIGGER observation_no_delete BEFORE DELETE ON observation BEGIN SELECT RAISE(ABORT,'immutable observation'); END;
CREATE TRIGGER contract_document_no_update BEFORE UPDATE ON contract_document BEGIN SELECT RAISE(ABORT,'immutable contract_document'); END;
CREATE TRIGGER contract_document_no_delete BEFORE DELETE ON contract_document BEGIN SELECT RAISE(ABORT,'immutable contract_document'); END;
CREATE TRIGGER outbox_no_update BEFORE UPDATE ON outbox BEGIN SELECT RAISE(ABORT,'immutable outbox'); END;
CREATE TRIGGER outbox_no_delete BEFORE DELETE ON outbox BEGIN SELECT RAISE(ABORT,'immutable outbox'); END;
CREATE TRIGGER delivery_receipt_no_update BEFORE UPDATE ON delivery_receipt BEGIN SELECT RAISE(ABORT,'immutable delivery_receipt'); END;
CREATE TRIGGER delivery_receipt_no_delete BEFORE DELETE ON delivery_receipt BEGIN SELECT RAISE(ABORT,'immutable delivery_receipt'); END;
