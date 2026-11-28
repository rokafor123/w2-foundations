-- Fictional seed data for local development and testing only.
-- Safe to rerun: looks up assets by name (no hardcoded IDs) and skips
-- records that already exist without overwriting remediation updates.

BEGIN;

INSERT INTO assets (name, asset_type, environment, owner_team)
SELECT v.name, v.asset_type, v.environment, v.owner_team
FROM (
    VALUES
        ('fictional-portal-web', 'web_app', 'staging', 'Platform Engineering'),
        ('sandbox-billing-api', 'api', 'development', 'Payments Squad'),
        ('demo-reporting-db', 'database', 'development', 'Data Analytics'),
        ('training-admin-console', 'web_app', 'staging', 'Internal Tools')
) AS v(name, asset_type, environment, owner_team)
WHERE NOT EXISTS (
    SELECT 1
    FROM assets existing
    WHERE existing.name = v.name
);

INSERT INTO vulnerabilities (
    asset_id, title, description, severity, status, remediation_notes
)
SELECT
    a.id,
    v.title,
    v.description,
    v.severity,
    v.status,
    v.remediation_notes
FROM (
    VALUES
        (
            'fictional-portal-web',
            'Missing Content-Security-Policy header on login page',
            'Fictional staging web portal does not send a Content-Security-Policy response header.',
            'medium',
            'open',
            'Pending review by Platform Engineering.'
        ),
        (
            'sandbox-billing-api',
            'Verbose error stack trace in sandbox invoice endpoint',
            'Fictional billing API returns debug exception details when given malformed JSON input.',
            'high',
            'in_progress',
            'Drafting generic JSON error handler for 400 and 500 responses.'
        ),
        (
            'demo-reporting-db',
            'Outdated TLS cipher suite enabled on demo database replica',
            'Fictional reporting database allows legacy TLS 1.1 connections in the dev lab.',
            'critical',
            'remediated',
            'Updated PostgreSQL ssl_min_protocol_version to TLSv1.3 in lab config.'
        ),
        (
            'training-admin-console',
            'Session cookie missing SameSite attribute in training lab',
            'Fictional internal training console sets session cookies without SameSite=Lax.',
            'low',
            'accepted_risk',
            'Accepted for isolated offline training environment only; scheduled for next refactor.'
        )
) AS v(asset_name, title, description, severity, status, remediation_notes)
JOIN assets a
    ON a.id = (
        SELECT MIN(a2.id)
        FROM assets a2
        WHERE a2.name = v.asset_name
    )
WHERE NOT EXISTS (
    SELECT 1
    FROM vulnerabilities existing
    WHERE existing.asset_id = a.id
      AND existing.title = v.title
);

COMMIT;
