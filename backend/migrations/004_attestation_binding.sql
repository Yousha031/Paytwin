CREATE FUNCTION paytwin.binding(t paytwin.transactions, fp text, epoch bigint)
RETURNS text LANGUAGE sql STABLE STRICT SET search_path=pg_catalog AS $$
 SELECT encode(sha256(convert_to(jsonb_build_array('v1',t.id,t.revision,t.invoice_ref,
   t.amount::text,t.currency,t.instruction_version_id,fp,epoch)::text,'UTF8')),'hex')
$$;

ALTER TABLE paytwin.attestations ADD COLUMN transaction_fingerprint text;
UPDATE paytwin.attestations a SET transaction_fingerprint=
 paytwin.binding(t,a.instruction_fingerprint,a.agreement_epoch)
 FROM paytwin.transactions t WHERE t.id=a.transaction_id
 AND t.revision=a.transaction_revision AND t.instruction_version_id=a.instruction_version_id;

CREATE FUNCTION paytwin.bind_attestation() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 SELECT paytwin.binding(t,NEW.instruction_fingerprint,NEW.agreement_epoch)
 INTO STRICT NEW.transaction_fingerprint FROM paytwin.transactions t
 WHERE t.id=NEW.transaction_id AND t.revision=NEW.transaction_revision
 AND t.instruction_version_id=NEW.instruction_version_id;
 RETURN NEW;
END $$;
CREATE TRIGGER bind_attestation BEFORE INSERT ON paytwin.attestations
 FOR EACH ROW EXECUTE FUNCTION paytwin.bind_attestation();
REVOKE ALL ON FUNCTION paytwin.binding(paytwin.transactions,text,bigint) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION paytwin.binding(paytwin.transactions,text,bigint) TO paytwin_app;
CREATE INDEX transaction_listing ON paytwin.transactions(relationship_id,id);
