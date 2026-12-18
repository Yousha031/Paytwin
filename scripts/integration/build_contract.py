"""Rebuild the canonical pre-implementation contract and fictional UI fixtures."""
from pathlib import Path
import copy
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "contracts/v1"
S = {}
def ref(name): return {"$ref": f"#/components/schemas/{name}"}
def string(**kw): return {"type": "string", **kw}
def enum(*values): return string(enum=list(values))
def arr(item): return {"type": "array", "items": item}
def obj(name, fields, optional=()):
    S[name] = {"type": "object", "additionalProperties": False, "properties": fields,
               "required": [k for k in fields if k not in optional]}
    return ref(name)
def nullable(schema): return {"anyOf": [schema, {"type": "null"}]}
uid = string(format="uuid")
stamp = string(format="date-time")
rev = {"type": "integer", "minimum": 1}
text = string(minLength=1, maxLength=500)
fingerprint = string(pattern="^[a-f0-9]{64}$")
actions = arr(string())
obj("Error", {"error": obj("ErrorDetail", {"code": text, "message": text,
    "field_errors": {"type": "object", "additionalProperties": arr(string())}})})
obj("Health", {"status": enum("ok"), "service": enum("paytwin-backend"), "phase": enum("m07")})
obj("Details", {"schema_version": enum("1"), "beneficiary_name": text, "bank_name": text,
    "bank_country": string(pattern="^[A-Z]{2}$"), "account_number": nullable(text),
    "iban": nullable(string(pattern="^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$")),
    "swift_bic": nullable(string(pattern="^[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?$")),
    "branch": nullable(text), "routing_code": nullable(text), "currency": string(pattern="^[A-Z]{3}$")})
S["Details"]["description"] = "Require account_number or iban. Trim outer whitespace; uppercase/remove spaces only for IBAN and SWIFT. Preserve account/routing characters and leading zeros. Additional country rules require a contract revision."
S["Details"]["anyOf"] = [{"properties": {"account_number": text}}, {"properties": {"iban": string(pattern="^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$")}}]
obj("Version", {"id": uid, "relationship_id": uid, "version_no": rev, "canonical_details": ref("Details"),
    "fingerprint": fingerprint, "created_by": uid, "created_at": stamp, "revoked": {"type": "boolean"}})
obj("Me", {"id": uid, "organization_id": uid, "organization_type": enum("EXPORTER", "BUYER"), "display_name": text})
obj("Relationship", {"id": uid, "exporter_org_id": uid, "buyer_org_id": uid,
    "agreed_version": ref("Version"), "pending_change": nullable(uid), "review_hold": {"type": "boolean"},
    "hold_reason": nullable(string()), "agreement_epoch": rev, "revision": rev, "allowed_actions": actions})
obj("Decision", {"actor_id": uid, "organization_id": uid, "decision": text, "version_id": uid,
    "fingerprint": fingerprint, "agreement_epoch": rev, "created_at": stamp})
obj("Diff", {"field": text, "before": nullable(string()), "after": nullable(string())})
obj("ReviewedInput", {"schema_version":enum("1"), **{k:nullable(text) for k in ["beneficiary_name","bank_name","bank_country","account_number","iban","swift_bic","branch","routing_code","currency"]}},
    optional=["schema_version","beneficiary_name","bank_name","bank_country","account_number","iban","swift_bic","branch","routing_code","currency"])
obj("ReviewedSnapshot", S["ReviewedInput"]["properties"])
obj("MaskedDetails", {k:nullable(text) if k in ("account_number","iban","routing_code") else v for k,v in S["Details"]["properties"].items()})
obj("VersionEvent", {"actor_id":nullable(uid),"organization_id":nullable(uid),"decision":text,"created_at":stamp})
summary_fields = {"id":uid,"relationship_id":uid,"version_no":rev,"fingerprint":fingerprint,
    "created_by":uid,"created_at":stamp,"masked_details":ref("MaskedDetails"),
    "status":enum("CURRENT_AGREED","PREVIOUSLY_AGREED","PROPOSED"),
    "authorizations":arr(ref("VersionEvent")),"agreements":arr(ref("VersionEvent"))}
obj("VersionSummary", summary_fields)
obj("VersionHistoryPage", {"items":arr(ref("VersionSummary")),"next_cursor":nullable(string())})
obj("VersionDetail", {**summary_fields,"canonical_details":ref("Details"),"reviewed_details":ref("ReviewedSnapshot"),"revoked":{"type":"boolean"}})
obj("InstructionPreviewCommand", {"expected_relationship_revision":rev,"base_version_id":uid,"reviewed_fields":ref("ReviewedInput")})
obj("InstructionPreview", {"base_version_id":uid,"relationship_revision":rev,"canonical_details":nullable(ref("Details")),
    "reviewed_details":ref("ReviewedSnapshot"),"fingerprint":nullable(fingerprint),"diff":arr(ref("Diff")),
    "changed_field_count":{"type":"integer","minimum":0},"missing_fields":arr(string()),"complete":{"type":"boolean"}})
obj("InstructionDiff", {"before_version_id":uid,"after_version_id":uid,"diff":arr(ref("Diff")),
    "changed_field_count":{"type":"integer","minimum":0},"missing_fields":arr(string())})
obj("NotificationSummary", {k: {"type": "integer", "minimum": 0} for k in ["queued", "provider_accepted", "failed"]})
statuses = ["AWAITING_EXPORTER_AUTHORIZATION", "AWAITING_BUYER_ACCEPTANCE", "AGREED", "DENIED", "REJECTED", "EXPIRED", "CANCELLED"]
obj("Change", {"id": uid, "relationship_id": uid, "base_version_id": uid, "proposed_version": ref("Version"),
    "source": enum("BUYER_REPORT", "EXPORTER_PROPOSAL"), "status": enum(*statuses), "expires_at": stamp,
    "revision": rev, "diff": arr(ref("Diff")), "decisions": arr(ref("Decision")), "allowed_actions": actions,
    "notification_summary": ref("NotificationSummary")})
obj("Evidence", {"field": text, "quote": string(), "start": {"type": "integer", "minimum": 0}, "end": {"type": "integer", "minimum": 0}})
obj("ExtractionFields", {k: nullable(v) for k, v in S["Details"]["properties"].items()})
obj("Extraction", {"id": uid, "status": enum("SUCCEEDED", "PARTIAL", "UNAVAILABLE", "INVALID"),
    "fields": nullable(ref("ExtractionFields")), "evidence": arr(ref("Evidence")), "missing_fields": arr(string()),
    "ambiguities": arr(string()), "model": nullable(string()), "prompt_version": text,
    "relationship_id":uid,"latency_ms":{"type":"integer","minimum":0}},optional=["relationship_id","latency_ms"])
obj("ReviewInput",{"reviewed_fields":ref("ReviewedInput")})
obj("ExtractionReview",{"reviewed_fields":ref("ReviewedSnapshot"),"canonical_details":ref("Details"),"fingerprint":fingerprint,
    "corrected_fields":arr(string()),"reviewed_at":stamp,"reviewed_by":uid})
obj("ExtractionDetail",{**S["Extraction"]["properties"],"email_text":string(),"review":nullable(ref("ExtractionReview"))})
obj("Validation", {"status": enum("DRAFT", "AWAITING_CONFIRMATIONS", "BOTH_PARTIES_CONFIRMED", "REVALIDATION_REQUIRED", "REVIEW_HOLD"),
    "reasons": arr(string()), "checked_at": stamp})
obj("Attestation", {"transaction_revision": rev, "instruction_fingerprint": fingerprint, "agreement_epoch": rev,
    "actor_id": uid, "organization_id": uid, "created_at": stamp})
S["Attestation"]["properties"].update(transaction_fingerprint=nullable(fingerprint),instruction_version_id=uid)
S["Validation"]["properties"].update(agreed_version_id=uid,review_hold={"type":"boolean"},
    relationship_revision=rev,transaction_revision=rev,agreement_epoch=rev,
    attestations=arr(ref("Attestation")),payment_state=enum("UNPAID","INITIATED","PAID_REPORTED"))
transaction_fields = {"id": uid, "relationship_id": uid, "invoice_ref": text,
    "amount": string(pattern="^([1-9][0-9]{0,14}(\\.[0-9]{1,2})?|0\\.(0[1-9]|[1-9][0-9]?))$"), "currency": string(pattern="^[A-Z]{3}$"),
    "revision": rev, "payment_state": enum("UNPAID", "INITIATED", "PAID_REPORTED"), "instruction_version": ref("Version"),
    "attestations": arr(ref("Attestation")), "agreement_epoch": rev, "validation": ref("Validation"), "allowed_actions": actions}
obj("Transaction", transaction_fields)
obj("Notification", {"id": uid, "event_id": uid, "type": text, "entity_ref": uid, "created_at": stamp, "read_at": nullable(stamp), "relationship_id":uid,"delivery_status":enum("queued","provider_accepted","failed")})
obj("AuditEvent", {"id": uid, "actor_id": nullable(uid), "organization_id": nullable(uid), "action": text, "entity_ref": uid, "created_at": stamp})
for name in ["Relationship", "Transaction", "Notification", "AuditEvent"]:
    fields = {"items": arr(ref(name)), "next_cursor": nullable(string())}
    if name == "Notification": fields["unread_count"] = {"type": "integer", "minimum": 0}
    obj(name + "Page", fields)
obj("CreateExtraction", {"email_text": string(minLength=1, maxLength=20000),"relationship_id":nullable(uid)},optional=["relationship_id"])
obj("CreateChange", {"expected_relationship_revision": rev, "base_version_id": uid,
    "reviewed_fields": ref("Details"), "extraction_run_id": nullable(uid)})
command = {"expected_request_revision": rev, "expected_relationship_revision": rev,
           "proposed_version_id": uid, "proposed_fingerprint": fingerprint}
obj("ChangeCommand", command)
obj("KeepCurrentCommand", {"instruction_version_id": uid, "instruction_fingerprint": fingerprint,
    "expected_agreement_epoch": rev, "expected_relationship_revision": rev})
obj("CreateTransaction", {"relationship_id": uid, "expected_relationship_revision": rev,
    "instruction_version_id": uid, **{k: transaction_fields[k] for k in ["invoice_ref", "amount", "currency"]}})
obj("EditTransaction", {"expected_transaction_revision": rev,
    **{k: transaction_fields[k] for k in ["invoice_ref", "amount", "currency"]}})
obj("TransactionCommand", {"expected_transaction_revision": rev, "expected_relationship_revision": rev,
    "instruction_version_id": uid, "instruction_fingerprint": fingerprint, "expected_agreement_epoch": rev})
obj("PaymentCommand", {"expected_transaction_revision": rev, "expected_relationship_revision": rev,
    "payment_state": enum("INITIATED", "PAID_REPORTED")})
obj("ReadNotification", {"read": enum("READ")})
paths = {}
def endpoint(path, method, response, request=None, public=False, listing=False):
    params = [{"name": part[1:-1], "in": "path", "required": True, "schema": uid}
              for part in path.split("/") if part.startswith("{")]
    if listing:
        params += [{"name": "cursor", "in": "query", "schema": string()},
                   {"name": "limit", "in": "query", "schema": {"type": "integer", "minimum": 1, "maximum": 100, "default": 25}}]
    if request:
        params.append({"name": "Idempotency-Key", "in": "header", "required": True,
                       "schema": string(minLength=1, maxLength=128)})
    responses = {"200": {"description": "Success", "content": {"application/json": {"schema": ref(response)}}}}
    for code in ["401", "403", "404", "409", "422", "429", "503"]:
        responses[code] = {"description": "Error envelope; 409 requires fresh review; 503 permits manual extraction fallback.",
            "content": {"application/json": {"schema": ref("Error")}}}
    op = {"operationId": method + "_" + path.replace("/", "_").replace("{", "").replace("}", "").strip("_"),
          "parameters": params, "responses": responses, "security": [] if public else [{"bearerAuth": []}]}
    if request: op["requestBody"] = {"required": True, "content": {"application/json": {"schema": ref(request)}}}
    paths.setdefault(path, {})[method] = op
endpoint("/health", "get", "Health", public=True)
endpoint("/ready", "get", "Health", public=True)
endpoint("/me", "get", "Me")
endpoint("/relationships", "get", "RelationshipPage", listing=True)
endpoint("/relationships/{id}", "get", "Relationship")
endpoint("/relationships/{id}/versions", "get", "VersionHistoryPage", listing=True)
endpoint("/relationships/{id}/versions/{version_id}", "get", "VersionDetail")
endpoint("/relationships/{id}/instruction-diff", "get", "InstructionDiff")
paths["/relationships/{id}/instruction-diff"]["get"]["parameters"] += [
    {"name":name,"in":"query","required":True,"schema":uid} for name in ["before_version_id","after_version_id"]]
endpoint("/relationships/{id}/instruction-preview", "post", "InstructionPreview", "InstructionPreviewCommand")
preview_op = paths["/relationships/{id}/instruction-preview"]["post"]
preview_op["parameters"] = [p for p in preview_op["parameters"] if p["in"] != "header"]
preview_op["description"] = "Read-only deterministic preview. No persisted version or business mutation. Incomplete fields return null canonical_details/fingerprint. No Idempotency-Key needed."
endpoint("/relationships/{id}/transactions", "get", "TransactionPage", listing=True)
endpoint("/relationships/{id}/audit", "get", "AuditEventPage", listing=True)
endpoint("/extractions", "post", "Extraction", "CreateExtraction")
endpoint("/extractions/{id}", "get", "ExtractionDetail")
endpoint("/extractions/{id}/review", "post", "ExtractionReview", "ReviewInput")
endpoint("/relationships/{id}/changes", "post", "Change", "CreateChange")
endpoint("/changes/{id}", "get", "Change")
for action in ["authorize", "deny", "accept", "reject", "cancel"]:
    endpoint(f"/changes/{{id}}/{action}", "post", "Change", "ChangeCommand")
endpoint("/relationships/{id}/keep-current-confirmations", "post", "Relationship", "KeepCurrentCommand")
endpoint("/transactions", "post", "Transaction", "CreateTransaction")
endpoint("/transactions/{id}", "get", "Transaction")
endpoint("/transactions/{id}", "patch", "Transaction", "EditTransaction")
for action in ["rebind", "attestations"]:
    endpoint(f"/transactions/{{id}}/{action}", "post", "Transaction", "TransactionCommand")
endpoint("/transactions/{id}/payment-state", "post", "Transaction", "PaymentCommand")
endpoint("/transactions/{id}/validation", "get", "Validation")
endpoint("/notifications", "get", "NotificationPage", listing=True)
endpoint("/notifications/{id}", "patch", "Notification", "ReadNotification")
spec = {"openapi": "3.1.0", "info": {"title": "PAYTWIN Workspace Contract", "version": "1.5.0",
    "description": "Identity, registry, extraction and M05 change/recovery endpoints implemented. M06 transaction commands are implemented. M07 notification endpoints implemented."},
    "servers": [{"url": "http://localhost:8000"}], "paths": paths,
    "components": {"securitySchemes": {"bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}}, "schemas": S}}
OUT.mkdir(parents=True, exist_ok=True)
def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
write(OUT / "openapi.json", spec)
def ID(n): return f"00000000-0000-4000-8000-{n:012d}"
ts = "2026-12-17T06:00:00Z"
details = {"schema_version": "1", "beneficiary_name": "Fictional Exporter", "bank_name": "Sample Bank A",
    "bank_country": "BD", "account_number": "0000123456", "iban": None, "swift_bic": "DEMOBDD1",
    "branch": "Sample Branch", "routing_code": "000123", "currency": "USD"}
def version(n):
    d = dict(details, bank_name=f"Sample Bank {'A' if n == 1 else 'B'}")
    digest = hashlib.sha256(json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    return {"id": ID(10+n), "relationship_id": ID(1), "version_no": n, "canonical_details": d,
            "fingerprint": digest, "created_by": ID(2), "created_at": ts, "revoked": False}
v1, v2 = version(1), version(2)
rel = {"id": ID(1), "exporter_org_id": ID(4), "buyer_org_id": ID(5), "agreed_version": v1,
       "pending_change": None, "review_hold": False, "hold_reason": None, "agreement_epoch": 1,
       "revision": 1, "allowed_actions": ["create_change", "create_transaction"]}
change = {"id": ID(20), "relationship_id": ID(1), "base_version_id": v1["id"], "proposed_version": v2,
    "source": "BUYER_REPORT", "status": statuses[0], "expires_at": "2026-12-20T06:00:00Z", "revision": 1,
    "diff": [{"field": "bank_name", "before": "Sample Bank A", "after": "Sample Bank B"}],
    "decisions": [], "allowed_actions": ["authorize", "deny"], "notification_summary": {"queued": 1, "provider_accepted": 0, "failed": 0}}
fixtures = []
def fixture(name, schema, data):
    write(OUT / "fixtures" / f"{name}.json", data)
    fixtures.append({"file": f"{name}.json", "schema": schema})
fixture("me-exporter", "Me", {"id": ID(2), "organization_id": ID(4), "organization_type": "EXPORTER", "display_name": "Sample Exporter"})
fixture("me-buyer", "Me", {"id": ID(3), "organization_id": ID(5), "organization_type": "BUYER", "display_name": "Sample Buyer"})
fixture("relationship", "Relationship", rel)
fixture("relationships", "RelationshipPage", {"items": [rel], "next_cursor": None})
for name, status in [("pending-report", statuses[0]), ("authorized-change", statuses[1]), ("agreed-v2", "AGREED"), ("expired", "EXPIRED"), ("denied", "DENIED"), ("rejected", "REJECTED"), ("cancelled", "CANCELLED")]:
    c = copy.deepcopy(change); c["status"] = status
    c["allowed_actions"] = ["accept", "reject"] if status == statuses[1] else (["authorize", "deny"] if status == statuses[0] else [])
    if status != statuses[0]: c["revision"] = 2
    if status in [statuses[1], "AGREED", "REJECTED", "EXPIRED"]:
        c["decisions"] = [{"actor_id": ID(2), "organization_id": ID(4), "decision": "AUTHORIZE", "version_id": v2["id"], "fingerprint": v2["fingerprint"], "agreement_epoch": 2, "created_at": ts}]
    if status == "AGREED": c["decisions"].append({"actor_id": ID(3), "organization_id": ID(5), "decision": "ACCEPT", "version_id": v2["id"], "fingerprint": v2["fingerprint"], "agreement_epoch": 2, "created_at": ts})
    if status == "EXPIRED": c["expires_at"] = "2026-12-16T06:00:00Z"
    fixture(name, "Change", c)
hold = dict(rel, review_hold=True, hold_reason="AUTHORIZED_CHANGE", agreement_epoch=2, revision=2, pending_change=ID(20), allowed_actions=[])
fixture("hold", "Relationship", hold)
fixture("relationship-agreed-v2", "Relationship", dict(rel, agreed_version=v2, agreement_epoch=2, revision=3))
def registry_summary(v, current):
    initial = v["version_no"] == 1
    event = {"actor_id":ID(2),"organization_id":ID(4),"decision":"INITIAL_AUTHORIZATION","created_at":ts}
    acceptance = {"actor_id":ID(3),"organization_id":ID(5),"decision":"INITIAL_ACCEPTANCE","created_at":ts}
    masked_details = dict(v["canonical_details"])
    for name in ["account_number","iban","routing_code"]:
        if masked_details[name] is not None:
            value = masked_details[name]
            masked_details[name] = "••••" + value[-4:] if len(value)>4 else "••••"
    return {k:v[k] for k in ["id","relationship_id","version_no","fingerprint","created_by","created_at"]} | {
        "masked_details":masked_details,"status":"CURRENT_AGREED" if current else "PROPOSED",
        "authorizations":[event] if initial else [],"agreements":[acceptance] if initial else []}
fixture("version-history", "VersionHistoryPage", {"items":[registry_summary(v2,False),registry_summary(v1,True)],"next_cursor":None})
fixture("version-detail", "VersionDetail", {**registry_summary(v2,False),"canonical_details":v2["canonical_details"],
    "reviewed_details":v2["canonical_details"],"revoked":False})
fixture("instruction-preview", "InstructionPreview", {"base_version_id":v1["id"],"relationship_revision":1,
    "canonical_details":v2["canonical_details"],"reviewed_details":v2["canonical_details"],"fingerprint":v2["fingerprint"],
    "diff":change["diff"],"changed_field_count":1,"missing_fields":[],"complete":True})
incomplete = {k:None for k in details} | {"schema_version":"1","bank_name":"Sample Bank A"}
fixture("instruction-preview-missing", "InstructionPreview", {"base_version_id":v1["id"],"relationship_revision":1,
    "canonical_details":None,"reviewed_details":incomplete,"fingerprint":None,
    "diff":[{"field":k,"before":details[k],"after":incomplete[k]} for k in details if details[k]!=incomplete[k]],
    "changed_field_count":len([k for k in details if details[k]!=incomplete[k]]),
    "missing_fields":["beneficiary_name","bank_country","currency","account_number_or_iban"],"complete":False})
fixture("instruction-diff", "InstructionDiff", {"before_version_id":v1["id"],"after_version_id":v2["id"],
    "diff":change["diff"],"changed_field_count":1,"missing_fields":[]})
tx = {"id": ID(30), "relationship_id": ID(1), "invoice_ref": "SAMPLE-INV-001", "amount": "1250.00", "currency": "USD",
    "revision": 1, "payment_state": "UNPAID", "instruction_version": v1, "agreement_epoch": 1, "allowed_actions": ["edit", "attest"],
    "attestations": [{"transaction_revision": 1, "instruction_fingerprint": v1["fingerprint"], "agreement_epoch": 1,
        "actor_id": ID(actor), "organization_id": ID(org), "created_at": ts} for actor, org in [(2,4),(3,5)]],
    "validation": {"status": "BOTH_PARTIES_CONFIRMED", "reasons": [], "checked_at": ts}}
tx["allowed_actions"]=["edit","report_initiated"]
fixture("transaction-confirmed", "Transaction", tx)
stale = copy.deepcopy(tx); stale["agreement_epoch"] = 2; stale["validation"] = {"status": "REVALIDATION_REQUIRED", "reasons": ["STALE_AGREEMENT_EPOCH"], "checked_at": ts}
stale["allowed_actions"]=["edit","attest"]
fixture("transaction-draft","Transaction",dict(tx,attestations=[],allowed_actions=["edit","attest"],validation=dict(status="DRAFT",reasons=[],checked_at=ts)))
fixture("transaction-initiated","Transaction",dict(tx,payment_state="INITIATED",allowed_actions=["report_paid"],validation=dict(status="REVALIDATION_REQUIRED",reasons=["PAYMENT_ALREADY_INITIATED","RECONCILIATION_REQUIRED"],checked_at=ts)))
fixture("transaction-stale", "Transaction", stale)
fixture("transactions", "TransactionPage", {"items": [tx], "next_cursor": None})
fixture("ai-unavailable", "Extraction", {"id": ID(40), "status": "UNAVAILABLE", "fields": None, "evidence": [], "missing_fields": [], "ambiguities": ["Enter details manually."], "model": None, "prompt_version": "1"})
email = "Bank name: Sample Bank A"
fixture("ai-partial", "Extraction", {"id": ID(41), "status": "PARTIAL", "fields": {k: "Sample Bank A" if k == "bank_name" else None for k in details}, "evidence": [{"field": "bank_name", "quote": "Sample Bank A", "start": 11, "end": 24}], "missing_fields": [k for k in details if k != "bank_name"], "ambiguities": [], "model": "fixture-only", "prompt_version": "1"})
full_email = "\n".join(f"{k}: {v}" for k, v in details.items() if v is not None)
fixture("ai-success", "Extraction", {"id": ID(42), "status": "SUCCEEDED", "fields": details,
    "evidence": [{"field": k, "quote": v, "start": full_email.index(v), "end": full_email.index(v) + len(v)} for k, v in details.items() if v is not None],
    "missing_fields": [], "ambiguities": [], "model": "fixture-only", "prompt_version": "1"})
write(OUT / "fixtures/extraction-inputs.json", {ID(41): email, ID(42): full_email})
for label, summary in [("mail-queued", {"queued": 1, "provider_accepted": 0, "failed": 0}), ("mail-failed", {"queued": 0, "provider_accepted": 0, "failed": 1})]:
    fixture(label, "Change", dict(change, notification_summary=summary))
notification = {"id": ID(50), "event_id": ID(60), "type": "BUYER_REPORT", "entity_ref": ID(20), "created_at": ts, "read_at": None,"relationship_id":ID(1),"delivery_status":"queued"}
fixture("notifications", "NotificationPage", {"items": [notification], "next_cursor": None, "unread_count": 1})
fixture("audit", "AuditEventPage", {"items": [{"id": ID(60), "actor_id": ID(3), "organization_id": ID(5), "action": "BUYER_REPORT", "entity_ref": ID(20), "created_at": ts}], "next_cursor": None})
for code in ["UNAUTHENTICATED", "FORBIDDEN", "STALE_REVISION", "DEPENDENCY_UNAVAILABLE"]:
    fixture(code.lower(), "Error", {"error": {"code": code, "message": code.replace("_", " ").lower(), "field_errors": {}}})
fixture("ai-review","ExtractionReview",{"reviewed_fields":details,"canonical_details":details,"fingerprint":v1["fingerprint"],"corrected_fields":["account_number"],"reviewed_by":ID(2),"reviewed_at":ts})
fixture("recovery-required","Relationship",dict(hold,pending_change=None,revision=4,allowed_actions=["create_change","keep_current"]))
fixture("recovered-v1","Relationship",dict(rel,revision=6,agreement_epoch=2,allowed_actions=["create_change"]))
write(OUT / "fixtures/index.json", {"contract_version": "1.5.0", "fictional": True, "clock": ts,
    "note": "Alternative snapshots, not a sequential database seed; actor-specific allowed_actions are UI hints only.", "fixtures": fixtures})
print(f"Generated {len(paths)} paths and {len(fixtures)} fixtures.")
