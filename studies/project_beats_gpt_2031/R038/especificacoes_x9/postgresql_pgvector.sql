-- R038.corpus.v1: implementation candidate, NOT EXECUTED in this round.
-- Run only in an isolated deployment after checking PostgreSQL/pgvector versions.
-- psql -X -v ON_ERROR_STOP=1 -f postgresql_pgvector.sql "$DATABASE_URL"
-- The new namespace must not already exist; never silently overwrite a live RAG.
BEGIN;
CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA gpt2031_r038;
SET LOCAL search_path = gpt2031_r038, public;
CREATE TABLE schema_version(version text PRIMARY KEY, scope text NOT NULL);
INSERT INTO schema_version VALUES('R038.corpus.v1','PostgreSQL retrieval catalog; deployment not yet validated');
CREATE TABLE artifact(
 sha256 text PRIMARY KEY CHECK(sha256 ~ '^[0-9a-f]{64}$'), byte_length bigint NOT NULL CHECK(byte_length>=0),
 media_type text NOT NULL, storage_uri text NOT NULL, registered_at_utc timestamptz NOT NULL
);
CREATE TABLE source(
 source_id text PRIMARY KEY, locator text NOT NULL, declared_author text NOT NULL,
 visibility text NOT NULL CHECK(visibility IN('public','integral_only','unclassified'))
);
CREATE TABLE revision(
 revision_id text PRIMARY KEY, source_id text NOT NULL REFERENCES source(source_id), revision_no bigint NOT NULL CHECK(revision_no>=1),
 raw_sha256 text NOT NULL REFERENCES artifact(sha256), supersedes_revision_id text REFERENCES revision(revision_id),
 observed_at_utc timestamptz NOT NULL, UNIQUE(source_id,revision_no), UNIQUE(source_id,revision_id)
);
CREATE FUNCTION check_revision_parent() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.supersedes_revision_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM revision p WHERE p.revision_id=NEW.supersedes_revision_id AND p.source_id=NEW.source_id AND p.revision_no<NEW.revision_no) THEN
  RAISE EXCEPTION 'revision parent mismatch';
 END IF; RETURN NEW;
END $$;
CREATE TRIGGER revision_parent BEFORE INSERT ON revision FOR EACH ROW EXECUTE FUNCTION check_revision_parent();
CREATE TABLE active_revision(
 source_id text PRIMARY KEY REFERENCES source(source_id), revision_id text NOT NULL,
 FOREIGN KEY(source_id,revision_id) REFERENCES revision(source_id,revision_id)
);
CREATE TABLE extraction(
 extraction_id text PRIMARY KEY, revision_id text NOT NULL REFERENCES revision(revision_id), extracted_sha256 text REFERENCES artifact(sha256),
 extractor_profile_sha256 text NOT NULL, state text NOT NULL CHECK(state IN('complete','partial','failed','opaque')),
 pages_total bigint CHECK(pages_total>=0), pages_processed bigint CHECK(pages_processed>=0),
 CHECK(pages_total IS NULL OR pages_processed IS NULL OR pages_processed<=pages_total),
 CHECK(state NOT IN('complete','partial') OR extracted_sha256 IS NOT NULL)
);
CREATE TABLE chunk(
 chunk_sha256 text PRIMARY KEY CHECK(chunk_sha256 ~ '^[0-9a-f]{64}$'), utf8_text text NOT NULL,
 byte_length bigint NOT NULL CHECK(byte_length=octet_length(utf8_text))
);
CREATE TABLE occurrence(
 occurrence_id text PRIMARY KEY, extraction_id text NOT NULL REFERENCES extraction(extraction_id), chunk_sha256 text NOT NULL REFERENCES chunk(chunk_sha256),
 start_byte bigint NOT NULL CHECK(start_byte>=0), end_byte bigint NOT NULL CHECK(end_byte>start_byte),
 page_index_1 bigint CHECK(page_index_1>=1), locator_json jsonb NOT NULL, UNIQUE(extraction_id,start_byte,end_byte,chunk_sha256)
);
CREATE FUNCTION check_occurrence_span() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.end_byte-NEW.start_byte != (SELECT byte_length FROM chunk WHERE chunk_sha256=NEW.chunk_sha256) THEN
  RAISE EXCEPTION 'occurrence byte span mismatch';
 END IF; RETURN NEW;
END $$;
CREATE TRIGGER occurrence_span BEFORE INSERT ON occurrence FOR EACH ROW EXECUTE FUNCTION check_occurrence_span();
CREATE TABLE embedding_profile(
 profile_id text PRIMARY KEY CHECK(profile_id ~ '^[0-9a-f]{64}$'), model_id text NOT NULL, model_revision text NOT NULL,
 weights_sha256 text NOT NULL, preprocessing_sha256 text NOT NULL, dimensions integer NOT NULL CHECK(dimensions BETWEEN 1 AND 16000),
 dtype text NOT NULL CHECK(dtype='float32-le'), normalization text NOT NULL CHECK(normalization IN('none','l2')),
 distance text NOT NULL CHECK(distance IN('cosine','l2','inner_product')), purpose text NOT NULL CHECK(purpose IN('test_fixture','production')),
 configuration_json jsonb NOT NULL, UNIQUE(profile_id,dimensions)
);
CREATE TABLE embedding(
 profile_id text NOT NULL, chunk_sha256 text NOT NULL REFERENCES chunk(chunk_sha256), dimensions integer NOT NULL,
 embedding vector NOT NULL, canonical_vector_sha256 text NOT NULL REFERENCES artifact(sha256),
 PRIMARY KEY(profile_id,chunk_sha256), FOREIGN KEY(profile_id,dimensions) REFERENCES embedding_profile(profile_id,dimensions),
 CHECK(vector_dims(embedding)=dimensions)
);
CREATE TABLE observation(
 observation_id text PRIMARY KEY, run_id text NOT NULL, epoch_id text NOT NULL, quantity text NOT NULL, unit text NOT NULL,
 value_state text NOT NULL CHECK(value_state IN('present','absent','invalid','stale')), value_real double precision,
 evidence_kind text NOT NULL CHECK(evidence_kind IN('direct','inferred','retrospective','none')),
 raw_sha256 text NOT NULL REFERENCES artifact(sha256),
 CHECK((value_state IN('present','stale') AND value_real IS NOT NULL) OR (value_state IN('absent','invalid') AND value_real IS NULL)),
 CHECK(value_real IS NULL OR value_real BETWEEN '-1.7976931348623157e308'::float8 AND '1.7976931348623157e308'::float8)
);
CREATE TABLE contract_document(
 document_id text PRIMARY KEY, contract_schema text NOT NULL, raw_sha256 text NOT NULL REFERENCES artifact(sha256),
 validation_state text NOT NULL CHECK(validation_state IN('unvalidated','accepted','rejected','partial')),
 validator_sha256 text, result_sha256 text REFERENCES artifact(sha256),
 CHECK(validation_state='unvalidated' OR (validator_sha256 IS NOT NULL AND result_sha256 IS NOT NULL))
);
CREATE TABLE outbox(operation_id text PRIMARY KEY, operation_kind text NOT NULL, payload_sha256 text NOT NULL REFERENCES artifact(sha256), created_at_utc timestamptz NOT NULL);
CREATE TABLE delivery_receipt(operation_id text PRIMARY KEY REFERENCES outbox(operation_id),server_receipt_sha256 text NOT NULL REFERENCES artifact(sha256),acknowledged_at_utc timestamptz NOT NULL);
CREATE INDEX occurrence_chunk ON occurrence(chunk_sha256);
CREATE INDEX revision_source ON revision(source_id,revision_no);
CREATE INDEX observation_run_epoch ON observation(run_id,epoch_id);
CREATE VIEW current_occurrence AS
 SELECT o.*,r.source_id,r.revision_id,s.visibility FROM occurrence o JOIN extraction e USING(extraction_id)
 JOIN revision r USING(revision_id) JOIN active_revision a ON a.source_id=r.source_id AND a.revision_id=r.revision_id JOIN source s ON s.source_id=r.source_id;
CREATE FUNCTION deny_mutation() RETURNS trigger LANGUAGE plpgsql AS $$BEGIN RAISE EXCEPTION 'immutable table %',TG_TABLE_NAME; END$$;
DO $$DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['schema_version','artifact','source','revision','extraction','chunk','occurrence','embedding_profile','embedding','observation','contract_document','outbox','delivery_receipt'] LOOP
  EXECUTE format('CREATE TRIGGER %I BEFORE UPDATE OR DELETE ON %I FOR EACH ROW EXECUTE FUNCTION deny_mutation()',t||'_immutable',t);
 END LOOP;
END$$;
COMMIT;
-- Exact baseline: bind profile_id and a query vector with that same immutable profile.
-- SELECT chunk_sha256, embedding <-> $2::vector AS distance
-- FROM gpt2031_r038.embedding WHERE profile_id=$1 ORDER BY distance,chunk_sha256 LIMIT $3;
-- The operator above is L2; cosine uses <=> and inner product <#> (negative inner product).
-- Choose by profile.distance, never silently switch metrics.
-- ANN is a later deployment decision. A profile-specific expression/partial HNSW
-- index requires a concrete fixed dimension and the matching query expression.
-- No production profile/model/dimension is selected by this DDL.
