CREATE TABLE paytwin.invitation_receipts (
 user_id uuid PRIMARY KEY REFERENCES paytwin.memberships(user_id) ON DELETE CASCADE,
 sent boolean NOT NULL, accepted_at timestamptz NOT NULL DEFAULT now(),
 archived boolean NOT NULL DEFAULT false
);
REVOKE ALL ON paytwin.invitation_receipts FROM PUBLIC, anon, authenticated;
GRANT SELECT,UPDATE(archived) ON paytwin.invitation_receipts TO paytwin_app;

CREATE TABLE paytwin.profiles (
 user_id uuid PRIMARY KEY REFERENCES paytwin.memberships(user_id) ON DELETE CASCADE,
 full_name text NOT NULL, phone text NOT NULL, company text NOT NULL,
 address text NOT NULL, photo text NOT NULL
);
REVOKE ALL ON paytwin.profiles FROM PUBLIC, anon, authenticated;
GRANT SELECT,INSERT,UPDATE ON paytwin.profiles TO paytwin_app;
