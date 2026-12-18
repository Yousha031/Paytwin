ALTER TABLE paytwin.instruction_versions ADD COLUMN revoked boolean NOT NULL DEFAULT false;
CREATE INDEX change_deadlines ON paytwin.change_requests(expires_at)
 WHERE status IN ('AWAITING_EXPORTER_AUTHORIZATION','AWAITING_BUYER_ACCEPTANCE');
ALTER TABLE paytwin.change_requests ADD CONSTRAINT unique_submission
 UNIQUE (relationship_id,id,proposed_version_id);
ALTER TABLE paytwin.decisions ADD CONSTRAINT decision_matches_proposal
 FOREIGN KEY (relationship_id,request_id,instruction_version_id)
 REFERENCES paytwin.change_requests(relationship_id,id,proposed_version_id);
CREATE UNIQUE INDEX one_use_per_extraction ON paytwin.change_requests(extraction_run_id)
 WHERE extraction_run_id IS NOT NULL;
