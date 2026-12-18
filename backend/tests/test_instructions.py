import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.instructions import CompleteDetails, ReviewedDetails, compare, fingerprint, masked, preview

DETAILS = json.loads((Path(__file__).resolve().parents[2] / "contracts/v1/fixtures/relationship.json").read_text())["agreed_version"]["canonical_details"]


def test_canonical_snapshot_matches_contract_vector():
    fixture = json.loads((Path(__file__).resolve().parents[2] / "contracts/v1/fixtures/relationship.json").read_text())["agreed_version"]
    assert fingerprint(CompleteDetails(**DETAILS)) == fixture["fingerprint"]
    raw = dict(DETAILS, beneficiary_name=" Fictional Exporter ", swift_bic=" demo bd d1 ",
               bank_country=" bd ", currency="usd", account_number=" 0000123456 ")
    reviewed = CompleteDetails(**raw)
    assert reviewed.model_dump() == raw
    assert reviewed.canonical() == DETAILS
    assert fingerprint(reviewed) == fixture["fingerprint"]
    assert compare(reviewed, CompleteDetails(**DETAILS)) == []


def test_account_punctuation_and_one_character_change_are_material():
    base = CompleteDetails(**DETAILS)
    for value in ("0000123457", "0000-123456", "123456"):
        updated = CompleteDetails(**dict(DETAILS, account_number=value))
        assert fingerprint(base) != fingerprint(updated)
        assert compare(base, updated) == [{"field":"account_number","before":"0000123456","after":value}]
    multi = CompleteDetails(**dict(DETAILS, bank_name="Other Bank", currency="EUR"))
    assert [row["field"] for row in compare(base,multi)] == ["bank_name","currency"]


@pytest.mark.parametrize("field,value", [("account_number",123456),("account_number",False),
    ("bank_name"," "),("bank_name","hello\nworld"),("bank_name","\ud800"),
    ("swift_bic","123"),("iban","GB12"),("bank_country","Bangladesh"),("currency","US")])
def test_invalid_formats_and_types(field,value):
    with pytest.raises(ValidationError):
        CompleteDetails(**dict(DETAILS,**{field:value}))


def test_missing_values_are_visible_and_never_get_a_fingerprint():
    draft = ReviewedDetails(bank_name="Sample Bank A")
    result = preview(CompleteDetails(**DETAILS),draft)
    assert not result["complete"]
    assert result["fingerprint"] is None and result["canonical_details"] is None
    assert result["missing_fields"] == ["beneficiary_name","bank_country","currency","account_number_or_iban"]
    with pytest.raises(ValidationError):
        CompleteDetails(**draft.model_dump())
    with pytest.raises(ValidationError):
        CompleteDetails(**dict(DETAILS,fingerprint="client-authoritative"))


def test_iban_normalization_and_masked_lists():
    raw = dict(DETAILS,account_number=None,iban="gb82 west 1234 5698 7654 32")
    details = CompleteDetails(**raw)
    assert details.canonical()["iban"] == "GB82WEST12345698765432"
    result = masked(details.canonical())
    assert result["iban"] == "••••5432"
    assert result["routing_code"] == "••••0123"
    assert masked(dict(DETAILS,account_number="123"))["account_number"] == "••••"
