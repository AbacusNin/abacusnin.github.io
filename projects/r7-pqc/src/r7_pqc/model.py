"""Versioned interchange model and bounded, dependency-free validation."""
from __future__ import annotations

import json
import math
from datetime import date, datetime, timezone
from pathlib import Path
from uuid import uuid4

SCHEMA_VERSION = "1.0"
MAX_DOCUMENT_BYTES = 10 * 1024 * 1024
MAX_ITEMS = 10000
MAX_STRING = 20000

ENUMS = {
    "mode": ("internal", "contracted", "volunteer"),
    "profile": ("general", "nss", "undetermined"),
    "asset_type": ("application", "endpoint", "network", "database", "storage", "backup", "firmware", "pki", "other"),
    "purpose": ("key_establishment", "signature", "data_encryption", "key_wrapping", "hash", "password_hash", "unknown"),
    "evidence_type": ("observed", "configured", "declared", "inferred", "unknown"),
    "internet_exposed": ("yes", "no", "unknown"),
    "criticality": ("high", "medium", "low", "unknown"),
    "hardware_bound": ("yes", "no", "unknown"),
    "vendor_status": ("available", "roadmap", "unavailable", "unknown"),
    "migration_status": ("not_started", "planned", "in_progress", "verified", "exception"),
}
ASSET_STRING_FIELDS = ("id", "name", "owner", "location", "algorithm", "protocol", "version", "evidence_ref", "observed_at", "target", "due_date", "notes")
ASSET_ENUM_FIELDS = tuple(k for k in ENUMS if k not in ("mode", "profile"))


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def new_asset(**values) -> dict:
    asset = {name: "" for name in ASSET_STRING_FIELDS}
    asset.update(id="asset-" + uuid4().hex[:12], asset_type="other", purpose="unknown",
                 evidence_type="unknown", internet_exposed="unknown", criticality="unknown",
                 hardware_bound="unknown", vendor_status="unknown", migration_status="not_started",
                 key_bits=None, confidentiality_years=None, migration_years=None)
    asset["depends_on"] = []
    asset.update(values)
    return asset


def new_document(organization: str = "", mode: str = "internal") -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "engagement": {
            "id": "eng-" + uuid4().hex[:12], "organization": organization, "mode": mode,
            "owner": "", "scope": "", "authorization_ref": "", "profile": "undetermined",
            "assessment_date": date.today().isoformat(), "quantum_horizon_years": None, "notes": "",
        },
        "assets": [],
        "coverage": [{"surface": name, "status": "not_assessed", "method": "", "evidence_ref": "", "limitations": ""}
                     for name in ("Applications and configuration", "PKI and certificates", "Network protocols", "Storage and databases", "Backups and historical copies", "Firmware and hardware trust")],
        "actions": [], "sources": [],
    }


def _finite_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate_document(document) -> list[str]:
    """Return actionable errors. Unknown extension properties are retained."""
    errors = []
    if not isinstance(document, dict):
        return ["Document must be a JSON object."]
    def check_extensions(value, depth=0):
        if depth > 64:
            errors.append("Document nesting exceeds 64 levels.")
            return
        if isinstance(value, float) and not math.isfinite(value):
            errors.append("Document contains a nonfinite number.")
        elif isinstance(value, dict):
            for key, item in value.items():
                if not isinstance(key, str):
                    errors.append("Document object keys must be strings.")
                check_extensions(item, depth + 1)
        elif isinstance(value, list):
            for item in value:
                check_extensions(item, depth + 1)
    check_extensions(document)
    if document.get("schema_version") != SCHEMA_VERSION:
        errors.append('schema_version must be "1.0".')

    def string(obj, key, where, nonempty=False):
        value = obj.get(key)
        if not isinstance(value, str) or len(value) > MAX_STRING:
            errors.append(f"{where}.{key} must be a string of at most {MAX_STRING} characters.")
        elif nonempty and not value.strip():
            errors.append(f"{where}.{key} must not be blank.")

    def choice(obj, key, choices, where):
        if obj.get(key) not in choices:
            errors.append(f"{where}.{key} must be one of: {', '.join(choices)}.")

    def number(obj, key, where, positive_integer=False):
        value = obj.get(key)
        if key not in obj:
            errors.append(f"{where}.{key} is required; use null when unknown.")
        elif value is not None and (not _finite_number(value) or value < 0 or
                                    (positive_integer and (not isinstance(value, int) or value <= 0))):
            errors.append(f"{where}.{key} must be {'a positive integer' if positive_integer else 'a finite nonnegative number'} or null.")

    def iso_date(obj, key, where, allow_empty=True):
        value = obj.get(key)
        if not isinstance(value, str):
            return
        if allow_empty and value == "":
            return
        try:
            parsed = date.fromisoformat(value)
            if parsed.isoformat() != value:
                raise ValueError()
        except ValueError:
            errors.append(f"{where}.{key} must use YYYY-MM-DD{' or be empty' if allow_empty else ''}.")

    engagement = document.get("engagement")
    if not isinstance(engagement, dict):
        errors.append("engagement must be an object.")
    else:
        for key in ("id", "organization", "owner", "scope", "authorization_ref", "assessment_date", "notes"):
            string(engagement, key, "engagement", key == "id")
        for key in ("mode", "profile"):
            choice(engagement, key, ENUMS[key], "engagement")
        number(engagement, "quantum_horizon_years", "engagement")
        iso_date(engagement, "assessment_date", "engagement", False)

    arrays = {}
    for key in ("assets", "coverage", "actions", "sources"):
        if not isinstance(document.get(key), list):
            errors.append(f"{key} must be an array.")
            arrays[key] = []
        elif len(document[key]) > MAX_ITEMS:
            errors.append(f"{key} exceeds the {MAX_ITEMS} item limit.")
            arrays[key] = []
        else:
            arrays[key] = document[key]

    ids = set()
    for i, asset in enumerate(arrays["assets"]):
        where = f"assets[{i}]"
        if not isinstance(asset, dict):
            errors.append(f"{where} must be an object.")
            continue
        for key in ASSET_STRING_FIELDS:
            string(asset, key, where, key in ("id", "name"))
        aid = asset.get("id")
        if isinstance(aid, str):
            if aid in ids:
                errors.append(f"{where}.id is duplicated: {aid}.")
            ids.add(aid)
        for key in ASSET_ENUM_FIELDS:
            choice(asset, key, ENUMS[key], where)
        number(asset, "key_bits", where, True)
        number(asset, "confidentiality_years", where)
        number(asset, "migration_years", where)
        iso_date(asset, "due_date", where)
        observed = asset.get("observed_at")
        if isinstance(observed, str) and observed:
            try:
                datetime.fromisoformat(observed.replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"{where}.observed_at must be an ISO date/time or empty.")

    for i, asset in enumerate(arrays["assets"]):
        if isinstance(asset, dict) and "depends_on" in asset:
            dependencies = asset["depends_on"]
            if not isinstance(dependencies, list) or any(not isinstance(x, str) for x in dependencies):
                errors.append(f"assets[{i}].depends_on must be an array of asset IDs.")
            elif any(x not in ids for x in dependencies):
                errors.append(f"assets[{i}].depends_on references an absent asset.")
            elif asset.get("id") in dependencies:
                errors.append(f"assets[{i}].depends_on must not reference itself.")

    for array, fields, status_choices in (
        ("coverage", ("surface", "method", "evidence_ref", "limitations"), ("assessed", "partial", "not_assessed", "excluded")),
        ("actions", ("id", "title", "owner", "due_date", "evidence_ref", "notes"), ("open", "in_progress", "blocked", "done")),
        ("sources", ("id", "title", "url", "checked_at"), ("verified", "partial", "pending")),
    ):
        row_ids = set()
        for i, row in enumerate(arrays[array]):
            where = f"{array}[{i}]"
            if not isinstance(row, dict):
                errors.append(f"{where} must be an object.")
                continue
            for key in fields:
                string(row, key, where, key in ("id", "surface", "title"))
            choice(row, "status", status_choices, where)
            if array == "actions":
                iso_date(row, "due_date", where)
                links = row.get("asset_ids")
                if not isinstance(links, list) or any(not isinstance(x, str) for x in links):
                    errors.append(f"{where}.asset_ids must be an array of strings.")
                elif any(x not in ids for x in links):
                    errors.append(f"{where}.asset_ids references an absent asset.")
            if "id" in fields and isinstance(row.get("id"), str):
                if row["id"] in row_ids:
                    errors.append(f"{where}.id is duplicated.")
                row_ids.add(row["id"])
    if "collector" in document and not isinstance(document["collector"], dict):
        errors.append("collector must be an object when present.")
    return errors


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate JSON property: {key}")
        obj[key] = value
    return obj


def load_document(path: str | Path) -> dict:
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_DOCUMENT_BYTES + 1)
    if len(raw) > MAX_DOCUMENT_BYTES:
        raise ValueError(f"Document exceeds {MAX_DOCUMENT_BYTES} bytes.")
    def invalid_constant(value):
        raise ValueError(f"Invalid JSON numeric constant: {value}")
    def finite_float(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("JSON number is outside the supported finite range.")
        return number
    document = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_object,
                          parse_constant=invalid_constant, parse_float=finite_float)
    errors = validate_document(document)
    if errors:
        raise ValueError("\n".join(errors[:30]) + ("\nAdditional errors omitted." if len(errors) > 30 else ""))
    return document


def save_document(document: dict, path: str | Path) -> None:
    errors = validate_document(document)
    if errors:
        raise ValueError("\n".join(errors[:30]))
    Path(path).write_text(json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
