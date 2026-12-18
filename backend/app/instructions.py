"""Canonical instruction snapshots and field comparisons. No AI or approvals."""
import hashlib
import json
import re
import unicodedata
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator, model_validator


FIELDS = ("beneficiary_name", "bank_name", "bank_country", "account_number", "iban",
          "swift_bic", "branch", "routing_code", "currency")
REQUIRED = ("beneficiary_name", "bank_name", "bank_country", "currency")
FORMATS = {"bank_country": r"[A-Z]{2}", "currency": r"[A-Z]{3}",
           "iban": r"[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}",
           "swift_bic": r"[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?"}


class ReviewedDetails(BaseModel):
    """Preserve what the human reviewed, including formatting and leading zeros."""
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    schema_version: Literal["1"] = "1"
    beneficiary_name: str | None = None
    bank_name: str | None = None
    bank_country: str | None = None
    account_number: str | None = None
    iban: str | None = None
    swift_bic: str | None = None
    branch: str | None = None
    routing_code: str | None = None
    currency: str | None = None

    @field_validator(*FIELDS)
    @classmethod
    def valid_value(cls, value, info):
        if value is None:
            return value
        if not 1 <= len(value) <= 500 or not value.strip():
            raise ValueError("Use a nonblank string of at most 500 characters, or null.")
        if any(unicodedata.category(char) in ("Cc", "Cs") for char in value):
            raise ValueError("Control characters and invalid Unicode are not allowed.")
        cleaned = normalize_field(info.field_name, value)
        if info.field_name in FORMATS and not re.fullmatch(FORMATS[info.field_name], cleaned):
            raise ValueError("Invalid field format.")
        return value

    def canonical(self):
        return {key: normalize_field(key, value) for key, value in self.model_dump().items()}

    def missing_fields(self):
        missing = [key for key in REQUIRED if getattr(self, key) is None]
        if self.account_number is None and self.iban is None:
            missing.append("account_number_or_iban")
        return missing


class CompleteDetails(ReviewedDetails):
    @model_validator(mode="after")
    def complete(self):
        if self.missing_fields():
            raise ValueError("Missing required fields: " + ", ".join(self.missing_fields()))
        return self


def normalize_field(field, value):
    if value is None:
        return None
    value = value.strip()
    if field in ("iban", "swift_bic"):
        return value.replace(" ", "").upper()
    if field in ("bank_country", "currency"):
        return value.upper()
    return value


def fingerprint(details: CompleteDetails):
    payload = json.dumps(details.canonical(), sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def compare(before, after):
    """Stable field order. Formatting normalized by schema before comparing."""
    left, right = before.canonical(), after.canonical()
    return [{"field": field, "before": left[field], "after": right[field]}
            for field in FIELDS if left[field] != right[field]]


def preview(base, reviewed):
    missing = reviewed.missing_fields()
    return {"canonical_details": None if missing else reviewed.canonical(),
            "fingerprint": None if missing else fingerprint(CompleteDetails(**reviewed.model_dump())),
            "reviewed_details": reviewed.model_dump(), "diff": compare(base, reviewed),
            "changed_field_count": len(compare(base, reviewed)), "missing_fields": missing,
            "complete": not missing}


def masked(details):
    # The whole account and routing values stay on authenticated detail reads only.
    values = dict(details)
    for name in ("account_number", "iban", "routing_code"):
        if values.get(name) is not None:
            values[name] = "••••" + values[name][-4:] if len(values[name]) > 4 else "••••"
    return values
