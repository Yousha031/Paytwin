import pytest
from database import demo_id
from test_auth import signed
from test_registry import registry_db, contract_check
from test_changes import flow, ROOT, propose, decision, recovery, KEEP

TX="/transactions/"+str(demo_id(30))
PAID="/transactions/"+str(demo_id(31))
invoice=dict(invoice_ref="Sample-42",currency="USD",amount="20.50")


def binding(call,path=TX):
    return dict(**recovery(call),expected_transaction_revision=call(path=path)["revision"])


def confirm(call,path):
    cmd=binding(call,path)
    first=call("EXPORTER",path+"/attestations",cmd,key="first")
    assert first["validation"]["status"]=="AWAITING_CONFIRMATIONS"
    assert call("EXPORTER",path+"/attestations",cmd,key="first")==first
    call("EXPORTER",path+"/attestations",cmd,409)
    both=call("BUYER",path+"/attestations",cmd)
    assert both["validation"]["status"]=="BOTH_PARTIES_CONFIRMED"
    assert len(both["attestations"][-1]["transaction_fingerprint"])==64
    return both


def test_invoice_lifecycle(flow):
    call=flow
    draft=dict(**invoice,relationship_id=str(demo_id(1)),expected_relationship_revision=1,
               instruction_version_id=str(demo_id(11)))
    for invalid in (0.01,"0","1.123","1e5","-1"):
        call("BUYER","/transactions",dict(draft,amount=invalid),422)
    t=call("BUYER","/transactions",draft,key="create")
    assert t==call("BUYER","/transactions",draft,key="create")
    contract_check("Transaction",t)
    assert t["validation"]["status"]=="DRAFT"
    path="/transactions/"+t["id"]
    pay=dict(expected_relationship_revision=1,expected_transaction_revision=1,payment_state="INITIATED")
    call("BUYER",path+"/payment-state",pay,409)
    first=confirm(call,path)
    edit=dict(**invoice,expected_transaction_revision=1)
    edit["amount"]="200.99"
    changed=call("EXPORTER",path,edit,key="edit")
    assert changed==call("EXPORTER",path,edit,key="edit")
    assert changed["validation"]["status"]=="REVALIDATION_REQUIRED"
    call("BUYER",path,edit,409)
    cmd=binding(call,path)
    for role in ["BUYER","EXPORTER"]:
        result=call(role,path+"/attestations",cmd)
    assert result["validation"]["status"]=="BOTH_PARTIES_CONFIRMED"
    hashes={a["transaction_revision"]:a["transaction_fingerprint"] for a in result["attestations"]}
    assert hashes[1]==first["attestations"][0]["transaction_fingerprint"] and hashes[1]!=hashes[2]
    pay["expected_transaction_revision"]=2
    call("EXPORTER",path+"/payment-state",pay,403)
    begun=call("BUYER",path+"/payment-state",pay)
    assert "RECONCILIATION_REQUIRED" in begun["validation"]["reasons"]
    call("BUYER",path,dict(edit,expected_transaction_revision=2),409)
    call("BUYER",path+"/attestations",cmd,409)
    paid=call("BUYER",path+"/payment-state",dict(pay,payment_state="PAID_REPORTED"))
    assert paid["payment_state"]=="PAID_REPORTED" and not paid["allowed_actions"]
    call("BUYER",path+"/rebind",cmd,409)
    page=call(path=ROOT+"/transactions?limit=1")
    contract_check("TransactionPage",page)
    assert call(path=ROOT+"/transactions?cursor="+page["next_cursor"])["items"]


@pytest.mark.parametrize("outcome",["accept","reject"])
def test_epoch_revalidation(flow,outcome):
    call=flow
    historic=call(path=PAID)
    old=binding(call)
    c=propose(call)
    path="/changes/"+c["id"]
    assert call(path=TX+"/validation")["status"]=="BOTH_PARTIES_CONFIRMED"
    a=call("EXPORTER",path+"/authorize",decision(call,c))
    assert call(path=TX+"/validation")["status"]=="REVIEW_HOLD"
    call("BUYER",TX+"/attestations",binding(call),409)
    call("BUYER",path+"/"+outcome,decision(call,a))
    if outcome=="reject":
        for role in ["EXPORTER","BUYER"]:
            call(role,KEEP,recovery(call))
        assert "STALE_AGREEMENT_EPOCH" in call(path=TX+"/validation")["reasons"]
    else:
        assert "STALE_INSTRUCTION" in call(path=TX+"/validation")["reasons"]
        call("BUYER",TX+"/attestations",binding(call),409)
        result=call("BUYER",TX+"/rebind",binding(call))
        assert result["revision"]==2 and result["instruction_version"]["version_no"]==2
    call("EXPORTER",TX+"/attestations",old,409)
    validation=call(path=TX+"/validation")
    contract_check("Validation",validation)
    assert validation["status"]=="REVALIDATION_REQUIRED"
    assert len(confirm(call,TX)["attestations"])==4
    assert call(path=PAID)["attestations"]==historic["attestations"]
    call("BUYER",PAID+"/rebind",binding(call,PAID),409)

