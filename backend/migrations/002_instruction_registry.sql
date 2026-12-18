SET LOCAL search_path = paytwin, pg_catalog;
ALTER TABLE instruction_versions ADD COLUMN reviewed_details jsonb;
UPDATE instruction_versions SET reviewed_details=canonical_details;
ALTER TABLE instruction_versions ALTER COLUMN reviewed_details SET NOT NULL;
ALTER TABLE instruction_versions ADD CONSTRAINT reviewed_details_object
 CHECK(jsonb_typeof(reviewed_details)='object');

-- Decisions and effective status live separately from immutable instruction bytes.
CREATE FUNCTION paytwin.reject_instruction_mutation() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 RAISE EXCEPTION 'Instruction snapshots are immutable' USING ERRCODE='55000';
END $$;
REVOKE ALL ON FUNCTION paytwin.reject_instruction_mutation() FROM PUBLIC;
CREATE TRIGGER immutable_instruction
 BEFORE UPDATE OR DELETE ON instruction_versions
 FOR EACH ROW EXECUTE FUNCTION paytwin.reject_instruction_mutation();
CREATE INDEX version_history ON instruction_versions(relationship_id,version_no DESC);
