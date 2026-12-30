"""Operator-attested approval of one exact mirror snapshot; not a loader receipt."""

import hashlib
import json
from datetime import datetime, timedelta, timezone
from uuid import uuid4


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _evidence(company, config, latest, completed, failure_id, cutoff, types, headers, inventory):
    return {
        "company": company, "config": config, "latest": latest, "completed": completed,
        "failure_id": failure_id, "recovery_after_run_id": int(cutoff),
        "fulfillment_type_guids": sorted(set(types or [])),
        "headers": sorted(_canonical(dict(row)) for row in headers),
        "inventory": sorted(_canonical(dict(row)) for row in inventory),
    }


def fingerprint(company, config, latest, completed, failure_id, cutoff, types, headers, inventory):
    evidence = _evidence(company, config, latest, completed, failure_id, cutoff, types, headers, inventory)
    return hashlib.sha256(_canonical(evidence).encode()).hexdigest()


def create_approval(company, config, latest, completed, failure_id, cutoff, types, headers, inventory, now=None):
    now = now or datetime.now(timezone.utc)
    if not types or not headers or int(cutoff) <= 0:
        raise ValueError("Snapshot approval requires a recovery cutoff, headers and approved voucher types")
    return {
        "version": 1, "id": uuid4().hex, "company": company,
        "assurance": "operator_assumed_complete",
        "basis": "User explicitly requested acceptance assuming current PostgreSQL data is complete",
        "approved_at": now.isoformat(), "expires_at": (now + timedelta(hours=24)).isoformat(),
        "fingerprint": fingerprint(company, config, latest, completed, failure_id, cutoff, types, headers, inventory),
        "header_checkpoint": max(row["alterid"] for row in headers),
    }


def validate_approval(approval, company, config, latest, completed, failure_id, cutoff, types, headers, inventory, now=None):
    now = now or datetime.now(timezone.utc)
    if not isinstance(approval, dict) or approval.get("version") != 1:
        raise ValueError("Invalid operator snapshot approval")
    if not approval.get("id") or approval.get("company") != company or approval.get("assurance") != "operator_assumed_complete" or not approval.get("basis"):
        raise ValueError("Invalid operator snapshot approval identity")
    try:
        approved = datetime.fromisoformat(approval["approved_at"])
        expiry = datetime.fromisoformat(approval["expires_at"])
        if approved.tzinfo is None or expiry.tzinfo is None or not approved <= now < expiry or expiry - approved > timedelta(hours=24):
            raise ValueError("Operator snapshot approval is expired or has an invalid time window")
    except (KeyError, TypeError) as error:
        raise ValueError("Invalid operator snapshot approval time") from error
    expected = fingerprint(company, config, latest, completed, failure_id, cutoff, types, headers, inventory)
    if not types or approval.get("fingerprint") != expected:
        raise ValueError("PostgreSQL snapshot or import settings changed since operator approval")
    marker = max((row["alterid"] for row in headers), default=0)
    if approval.get("header_checkpoint") != marker or not isinstance(marker, int) or marker < 0:
        raise ValueError("Operator approval checkpoint does not match the exact snapshot")
    return marker
