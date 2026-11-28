-- Fictional seed data for local development and testing only

INSERT INTO assets (name, asset_type, environment, owner_team) VALUES
    ('fictional-portal-web', 'web_app', 'staging', 'Platform Engineering'),
    ('sandbox-billing-api', 'api', 'development', 'Payments Squad'),
    ('demo-reporting-db', 'database', 'development', 'Data Analytics'),
    ('training-admin-console', 'web_app', 'staging', 'Internal Tools');

INSERT INTO vulnerabilities (asset_id, title, description, severity, status, remediation_notes) VALUES
    (
        1,
        'Missing Content-Security-Policy header on login page',
        'Fictional staging web portal does not send a Content-Security-Policy response header.',
        'medium',
        'open',
        'Pending review by Platform Engineering.'
    ),
    (
        2,
        'Verbose error stack trace in sandbox invoice endpoint',
        'Fictional billing API returns debug exception details when given malformed JSON input.',
        'high',
        'in_progress',
        'Drafting generic JSON error handler for 400 and 500 responses.'
    ),
    (
        3,
        'Outdated TLS cipher suite enabled on demo database replica',
        'Fictional reporting database allows legacy TLS 1.1 connections in the dev lab.',
        'critical',
        'remediated',
        'Updated PostgreSQL ssl_min_protocol_version to TLSv1.3 in lab config.'
    ),
    (
        4,
        'Session cookie missing SameSite attribute in training lab',
        'Fictional internal training console sets session cookies without SameSite=Lax.',
        'low',
        'accepted_risk',
        'Accepted for isolated offline training environment only; scheduled for next refactor.'
    );
