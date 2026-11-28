"""Flask JSON API for the Vulnerability Management Tracker."""

import os
from typing import Any

from flask import Flask, jsonify, render_template, request
import psycopg
from werkzeug.exceptions import HTTPException

from db import check_db_connection, get_db_connection, serialize_row
from validation import (
    VALID_SEVERITIES,
    VALID_STATUSES,
    validate_asset_payload,
    validate_vulnerability_create,
    validate_vulnerability_update,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024  # 1 MB request payload limit

# Hardcoded allowlist mapping validated field names to SQL column assignments.
VULN_UPDATE_COLUMNS = {
    "asset_id": "asset_id = %s",
    "title": "title = %s",
    "description": "description = %s",
    "severity": "severity = %s",
    "status": "status = %s",
    "remediation_notes": "remediation_notes = %s",
}

VULN_SELECT_BASE = """
    SELECT
        v.id,
        v.asset_id,
        a.name AS asset_name,
        v.title,
        v.description,
        v.severity,
        v.status,
        v.remediation_notes,
        v.discovered_at,
        v.updated_at
    FROM vulnerabilities v
    JOIN assets a ON a.id = v.asset_id
"""


def _asset_exists(cur: psycopg.Cursor[dict[str, Any]], asset_id: int) -> bool:
    """Return True if an asset with the given ID exists."""
    cur.execute("SELECT id FROM assets WHERE id = %s;", (asset_id,))
    return cur.fetchone() is not None


@app.get("/")
def index():
    """Serve the Vulnerability Management Tracker dashboard."""
    return render_template("index.html")


@app.get("/health")
def health_check():
    """Verify application and PostgreSQL database connectivity."""
    try:
        check_db_connection()
    except (RuntimeError, psycopg.Error) as exc:
        app.logger.error(
            "Database health check failed (%s).",
            type(exc).__name__,
        )
        return jsonify({"status": "error", "database": "unreachable"}), 503
    return jsonify({"status": "ok", "database": "connected"}), 200


@app.get("/assets")
def list_assets():
    """List all fictional assets ordered by ID."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, asset_type, environment, owner_team, created_at
                FROM assets
                ORDER BY id;
                """
            )
            rows = [serialize_row(row) for row in cur.fetchall()]
        return jsonify({"assets": rows, "count": len(rows)}), 200
    finally:
        conn.close()


@app.post("/assets")
def create_asset():
    """Create a new fictional asset."""
    payload, err = validate_asset_payload(request.get_json(silent=True))
    if err or payload is None:
        return jsonify({"error": err}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO assets (name, asset_type, environment, owner_team)
                VALUES (%s, %s, %s, %s)
                RETURNING id, name, asset_type, environment, owner_team, created_at;
                """,
                (
                    payload["name"],
                    payload["asset_type"],
                    payload["environment"],
                    payload["owner_team"],
                ),
            )
            created = cur.fetchone()
        conn.commit()
        return jsonify({"asset": serialize_row(created)}), 201
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@app.get("/vulnerabilities")
def list_vulnerabilities():
    """List fictional vulnerabilities with optional status and severity filters."""
    conditions: list[str] = []
    params: list[Any] = []

    status = request.args.get("status")
    if status is not None and status != "":
        if status not in VALID_STATUSES:
            return jsonify({"error": f"Invalid status filter. Use one of: {', '.join(VALID_STATUSES)}."}), 400
        conditions.append("v.status = %s")
        params.append(status)

    severity = request.args.get("severity")
    if severity is not None and severity != "":
        if severity not in VALID_SEVERITIES:
            return jsonify({"error": f"Invalid severity filter. Use one of: {', '.join(VALID_SEVERITIES)}."}), 400
        conditions.append("v.severity = %s")
        params.append(severity)

    query = VULN_SELECT_BASE
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY v.id;"

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            rows = [serialize_row(row) for row in cur.fetchall()]
        return jsonify({"vulnerabilities": rows, "count": len(rows)}), 200
    finally:
        conn.close()


@app.post("/vulnerabilities")
def create_vulnerability():
    """Create a new fictional vulnerability record."""
    payload, err = validate_vulnerability_create(request.get_json(silent=True))
    if err or payload is None:
        return jsonify({"error": err}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            if not _asset_exists(cur, payload["asset_id"]):
                conn.rollback()
                return jsonify({"error": f"Asset {payload['asset_id']} not found."}), 404

            cur.execute(
                """
                INSERT INTO vulnerabilities (
                    asset_id, title, description, severity, status, remediation_notes
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id;
                """,
                (
                    payload["asset_id"],
                    payload["title"],
                    payload["description"],
                    payload["severity"],
                    payload["status"],
                    payload["remediation_notes"],
                ),
            )
            inserted = cur.fetchone()
            cur.execute(VULN_SELECT_BASE + " WHERE v.id = %s;", (inserted["id"],))
            created = cur.fetchone()
        conn.commit()
        return jsonify({"vulnerability": serialize_row(created)}), 201
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@app.get("/vulnerabilities/<int:vuln_id>")
def get_vulnerability(vuln_id: int):
    """Retrieve a single fictional vulnerability record by ID."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(VULN_SELECT_BASE + " WHERE v.id = %s;", (vuln_id,))
            row = cur.fetchone()
        if row is None:
            return jsonify({"error": f"Vulnerability {vuln_id} not found."}), 404
        return jsonify({"vulnerability": serialize_row(row)}), 200
    finally:
        conn.close()


@app.patch("/vulnerabilities/<int:vuln_id>")
def update_vulnerability(vuln_id: int):
    """Partially update a fictional vulnerability record and its remediation status."""
    updates, err = validate_vulnerability_update(request.get_json(silent=True))
    if err or updates is None:
        return jsonify({"error": err}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            if "asset_id" in updates and not _asset_exists(cur, updates["asset_id"]):
                conn.rollback()
                return jsonify({"error": f"Asset {updates['asset_id']} not found."}), 404

            assignments = [VULN_UPDATE_COLUMNS[field] for field in updates]
            assignments.append("updated_at = NOW()")
            params = list(updates.values())
            params.append(vuln_id)

            query = (
                "UPDATE vulnerabilities SET "
                + ", ".join(assignments)
                + " WHERE id = %s RETURNING id;"
            )
            cur.execute(query, params)
            updated_row = cur.fetchone()
            if updated_row is None:
                conn.rollback()
                return jsonify({"error": f"Vulnerability {vuln_id} not found."}), 404

            cur.execute(VULN_SELECT_BASE + " WHERE v.id = %s;", (vuln_id,))
            full_row = cur.fetchone()
        conn.commit()
        return jsonify({"vulnerability": serialize_row(full_row)}), 200
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@app.delete("/vulnerabilities/<int:vuln_id>")
def delete_vulnerability(vuln_id: int):
    """Delete a fictional vulnerability record by ID."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM vulnerabilities WHERE id = %s RETURNING id;",
                (vuln_id,),
            )
            deleted = cur.fetchone()
        if deleted is None:
            conn.rollback()
            return jsonify({"error": f"Vulnerability {vuln_id} not found."}), 404
        conn.commit()
        return jsonify({"message": "Vulnerability deleted.", "id": deleted["id"]}), 200
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@app.errorhandler(404)
def handle_not_found(_error):
    """Return JSON for unknown endpoints."""
    return jsonify({"error": "Endpoint not found."}), 404


@app.errorhandler(405)
def handle_method_not_allowed(_error):
    """Return JSON for unsupported HTTP methods."""
    return jsonify({"error": "Method not allowed."}), 405


@app.errorhandler(413)
def handle_request_entity_too_large(_error):
    """Return JSON when request payload exceeds MAX_CONTENT_LENGTH."""
    return jsonify({"error": "Request payload too large."}), 413


@app.errorhandler(psycopg.Error)
def handle_db_error(error: psycopg.Error):
    """Log database errors server-side and return a generic JSON response."""
    app.logger.error(
        "Database operation failed (%s).",
        type(error).__name__,
    )
    return jsonify({"error": "Database operation failed."}), 500


@app.errorhandler(RuntimeError)
def handle_runtime_error(error: RuntimeError):
    """Log runtime configuration errors server-side and return a generic JSON response."""
    app.logger.error(
        "Runtime configuration error (%s).",
        type(error).__name__,
    )
    return jsonify({"error": "Application configuration error."}), 500


def _handle_unexpected_error(error: Exception):
    """Log unexpected error types safely without raw messages and return HTTP 500 JSON."""
    root_error = getattr(error, "original_exception", None) or error
    app.logger.error(
        "Unhandled internal server error (%s).",
        type(root_error).__name__,
    )
    return jsonify({"error": "Internal server error."}), 500


@app.errorhandler(500)
def handle_internal_server_error(error):
    """Return generic JSON for HTTP 500 errors."""
    return _handle_unexpected_error(error)


@app.errorhandler(Exception)
def handle_unhandled_exception(error: Exception):
    """Catch unhandled exceptions safely without exposing raw error messages."""
    if isinstance(error, HTTPException):
        return error
    return _handle_unexpected_error(error)


def _get_flask_port() -> int:
    """Return configured Flask port, falling back to 5000 when unset or empty."""
    raw_port = os.environ.get("FLASK_PORT", "").strip()
    return int(raw_port or "5000")


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST") or "127.0.0.1"
    port = _get_flask_port()
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host=host, port=port, debug=debug)
