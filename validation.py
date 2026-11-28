"""Request payload and query parameter validation helpers."""

from typing import Any

VALID_SEVERITIES = ("low", "medium", "high", "critical")
VALID_STATUSES = ("open", "in_progress", "remediated", "accepted_risk")

ASSET_MAX_LENGTHS = {
    "name": 120,
    "asset_type": 60,
    "environment": 40,
    "owner_team": 100,
}
TITLE_MAX_LENGTH = 200


def _require_non_empty_string(
    data: dict[str, Any],
    field: str,
    max_length: int | None = None,
) -> tuple[str | None, str | None]:
    """Return a stripped non-empty string within max_length, or an error message."""
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        return None, f"Field '{field}' must be a non-empty string."
    stripped = value.strip()
    if max_length is not None and len(stripped) > max_length:
        return None, f"Field '{field}' must be at most {max_length} characters."
    return stripped, None


def _require_positive_int(value: Any, field: str) -> tuple[int | None, str | None]:
    """Validate that value is a positive integer (excluding booleans)."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return None, f"Field '{field}' must be a positive integer."
    return value, None


def validate_asset_payload(data: Any) -> tuple[dict[str, str] | None, str | None]:
    """Validate JSON body for creating an asset."""
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object."

    allowed = {"name", "asset_type", "environment", "owner_team"}
    unknown = set(data.keys()) - allowed
    if unknown:
        return None, f"Unknown field(s): {', '.join(sorted(unknown))}."

    cleaned: dict[str, str] = {}
    for field, max_length in ASSET_MAX_LENGTHS.items():
        value, err = _require_non_empty_string(data, field, max_length=max_length)
        if err or value is None:
            return None, err
        cleaned[field] = value

    return cleaned, None


def validate_vulnerability_create(data: Any) -> tuple[dict[str, Any] | None, str | None]:
    """Validate JSON body for creating a vulnerability."""
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object."

    allowed = {
        "asset_id",
        "title",
        "description",
        "severity",
        "status",
        "remediation_notes",
    }
    unknown = set(data.keys()) - allowed
    if unknown:
        return None, f"Unknown field(s): {', '.join(sorted(unknown))}."

    asset_id, err = _require_positive_int(data.get("asset_id"), "asset_id")
    if err or asset_id is None:
        return None, err

    title, err = _require_non_empty_string(data, "title", max_length=TITLE_MAX_LENGTH)
    if err or title is None:
        return None, err

    description, err = _require_non_empty_string(data, "description")
    if err or description is None:
        return None, err

    severity = data.get("severity")
    if not isinstance(severity, str) or severity not in VALID_SEVERITIES:
        return None, f"Field 'severity' must be one of: {', '.join(VALID_SEVERITIES)}."

    status = data.get("status", "open")
    if not isinstance(status, str) or status not in VALID_STATUSES:
        return None, f"Field 'status' must be one of: {', '.join(VALID_STATUSES)}."

    remediation_notes = data.get("remediation_notes", "")
    if not isinstance(remediation_notes, str):
        return None, "Field 'remediation_notes' must be a string."

    return {
        "asset_id": asset_id,
        "title": title,
        "description": description,
        "severity": severity,
        "status": status,
        "remediation_notes": remediation_notes.strip(),
    }, None


def validate_vulnerability_update(data: Any) -> tuple[dict[str, Any] | None, str | None]:
    """Validate JSON body for partially updating a vulnerability."""
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object."
    if not data:
        return None, "Request body must include at least one field to update."

    allowed = {
        "asset_id",
        "title",
        "description",
        "severity",
        "status",
        "remediation_notes",
    }
    unknown = set(data.keys()) - allowed
    if unknown:
        return None, f"Unknown field(s): {', '.join(sorted(unknown))}."

    updates: dict[str, Any] = {}

    if "asset_id" in data:
        asset_id, err = _require_positive_int(data["asset_id"], "asset_id")
        if err or asset_id is None:
            return None, err
        updates["asset_id"] = asset_id

    if "title" in data:
        value, err = _require_non_empty_string(data, "title", max_length=TITLE_MAX_LENGTH)
        if err or value is None:
            return None, err
        updates["title"] = value

    if "description" in data:
        value, err = _require_non_empty_string(data, "description")
        if err or value is None:
            return None, err
        updates["description"] = value

    if "severity" in data:
        severity = data["severity"]
        if not isinstance(severity, str) or severity not in VALID_SEVERITIES:
            return None, f"Field 'severity' must be one of: {', '.join(VALID_SEVERITIES)}."
        updates["severity"] = severity

    if "status" in data:
        status = data["status"]
        if not isinstance(status, str) or status not in VALID_STATUSES:
            return None, f"Field 'status' must be one of: {', '.join(VALID_STATUSES)}."
        updates["status"] = status

    if "remediation_notes" in data:
        notes = data["remediation_notes"]
        if not isinstance(notes, str):
            return None, "Field 'remediation_notes' must be a string."
        updates["remediation_notes"] = notes.strip()

    return updates, None
