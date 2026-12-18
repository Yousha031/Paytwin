ALTER TABLE paytwin.notification_outbox
 ADD COLUMN lease_id uuid, ADD COLUMN last_error text,
 ADD COLUMN accepted_at timestamptz;
CREATE INDEX queued_mail ON paytwin.notification_outbox(next_attempt_at,id)
 WHERE delivery_status='queued';
CREATE INDEX inbox_order ON paytwin.notifications(recipient_user_id,created_at DESC,id DESC);

-- Resolve only the active, confirmed recipient of this specific claimed event.
CREATE FUNCTION paytwin.delivery_address(job uuid, lease uuid) RETURNS text
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT u.email FROM paytwin.notification_outbox o
 JOIN paytwin.audit_events e ON e.event_id=o.event_id
 JOIN paytwin.relationships r ON r.id=e.relationship_id
 JOIN paytwin.memberships m ON m.user_id=o.recipient
 JOIN auth.users u ON u.id=m.user_id
 WHERE o.id=job AND o.lease_id=lease AND o.delivery_status='queued'
 AND m.active AND m.representative AND m.organization_id IN (r.exporter_org_id,r.buyer_org_id)
 AND u.email_confirmed_at IS NOT NULL AND u.deleted_at IS NULL
$$;
REVOKE ALL ON FUNCTION paytwin.delivery_address(uuid,uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION paytwin.delivery_address(uuid,uuid) TO paytwin_app;
