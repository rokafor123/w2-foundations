# Week 2 - IDE Foundations

## Project Overview

This project demonstrates how to configure an AI agent's
development environment using Antigravity, workspace skills,
hooks, and permission rules.

The purpose is to establish a consistent and controlled
environment for AI-assisted software development.

## Skills

A skill is a reusable set of instructions that guides an AI
agent through a specific task. Skills help ensure that tasks
are performed consistently without requiring the user to
repeat the same instructions each time.

This project uses the check-local-stack skill to verify
Python, PostgreSQL client tools, and database readiness
before beginning local application development.

## Hooks

A hook is an automated program that executes at a specific
point during an AI agent's workflow.

This project uses a PreToolUse hook to evaluate proposed
shell commands before execution. The deny_rm.py script
reads JSON input and returns an allow or deny decision.

The purpose of this hook is to reduce the risk of accidental
file deletion by blocking matching rm commands submitted
through the agent.

## Permissions

Permissions control which resources and actions an AI agent
is authorized to access or execute.

- Allow: Permits an action without requiring additional
  user approval under the applicable permission rule.
- Ask: Requires user approval before an action proceeds.
- Deny: Prevents an action from being performed.

Permission precedence:

Deny > Ask > Allow

When permission rules conflict, Deny takes precedence over
Ask and Allow. This prevents broader permissions from
overriding specific security restrictions.

## Project Structure

- .agents/skills/check-local-stack/SKILL.md
  - Reusable local environment verification instructions.
- .agents/hooks.json
  - Registers the PreToolUse hook.
- scripts/deny_rm.py
  - Evaluates shell commands and returns a JSON decision.
- NOTES.md
  - Documents configuration, testing, observations, and
    the detection pass.
- README.md
  - Provides an overview of the project and its controls.

## Verification

The local stack skill was successfully executed in
Antigravity, and its main results were independently
verified in Terminal.

The deny-rm hook successfully blocked a destructive command
attempt and allowed a safe directory inspection command.

## Security Considerations

Skills, hooks, and permissions work together to reduce
unnecessary actions and security risks. Human review is
still necessary to identify slop, drift, hallucinations,
and other errors.

The deny-rm hook is a basic preventive control and is not
a comprehensive solution for detecting destructive commands.

Additional testing details and limitations are documented
in NOTES.md.

---

## Vulnerability Management Tracker API (Day 4)

A beginner-friendly local Flask and PostgreSQL JSON API for recording, retrieving, updating, and deleting fictional vulnerability records and tracking their remediation status.

### Application Files

- `app.py`: Flask application, dashboard route (`GET /`), and JSON API routes (`GET /health`, `GET/POST /assets`, `GET/POST /vulnerabilities`, `GET/PATCH/DELETE /vulnerabilities/<id>`).
- `templates/index.html`: Dashboard HTML template served at `GET /`.
- `static/style.css`: Dark navy dashboard styles and responsive layout.
- `static/app.js`: Vanilla JavaScript Fetch client for live inventory, vulnerability CRUD, filtering, and health checks.
- `db.py`: Environment-based PostgreSQL connection helper and row serialization.
- `validation.py`: Input validation for asset and vulnerability payloads.
- `sql/schema.sql`: Relational schema for `assets` and `vulnerabilities` tables.
- `sql/seed.sql`: Fictional seed records for local development.
- `requirements.txt`: Python dependencies (`Flask`, `psycopg[binary]`, `python-dotenv`).
- `.env.example`: Placeholder environment configuration template.

### 1. Prerequisites

- Python 3.10 or later (`python3 --version`)
- PostgreSQL client and local PostgreSQL server running (`psql --version`, `pg_isready`)

### 2. Virtual Environment and Dependencies

Create and activate an isolated Python virtual environment, then install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your local PostgreSQL settings (`.env` is ignored by `.gitignore` and must never be committed):

```bash
cp .env.example .env
```

Update `.env` with your local database values (`PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`, or `DATABASE_URL`).

### 4. Initialize the PostgreSQL Database

Ensure your local PostgreSQL service is running, create the database, and apply the schema and fictional seed data:

```bash
createdb vuln_tracker
psql -d vuln_tracker -f sql/schema.sql
psql -d vuln_tracker -f sql/seed.sql
```

`sql/seed.sql` looks up each fictional asset by name rather than assuming starting IDs and skips records that already exist, so rerunning it will not duplicate seed rows or overwrite existing remediation updates.

*(If your PostgreSQL setup requires a specific user, pass `-U <your_user>` to `createdb` and `psql`.)*

### 5. Run the Application Locally

With your virtual environment activated and `.env` configured, start the Flask server (binds to `127.0.0.1:5000` by default):

```bash
python3 app.py
```

### 6. Access the Web Dashboard

Once the server is running, open the dashboard in your browser:

- Local URL: `http://127.0.0.1:5000/`

The dashboard connects directly to the Flask JSON API to display live database health, summary metrics, asset registration/inventory, and vulnerability filtering, creation, editing, and deletion.

### 7. Test the API Endpoints

Valid `severity` values: `low`, `medium`, `high`, `critical`.
Valid `status` values: `open`, `in_progress`, `remediated`, `accepted_risk`.

```bash
# 1. Health check
curl http://127.0.0.1:5000/health

# 2. List assets
curl http://127.0.0.1:5000/assets

# 3. Create a fictional asset
curl -X POST http://127.0.0.1:5000/assets \
  -H "Content-Type: application/json" \
  -d '{"name":"demo-payments-worker","asset_type":"service","environment":"staging","owner_team":"Platform"}'

# 4. List vulnerabilities (and filter by status or severity)
curl http://127.0.0.1:5000/vulnerabilities
curl "http://127.0.0.1:5000/vulnerabilities?status=open&severity=medium"

# 5. Create a fictional vulnerability
curl -X POST http://127.0.0.1:5000/vulnerabilities \
  -H "Content-Type: application/json" \
  -d '{"asset_id":1,"title":"Unrestricted CORS in staging","description":"Fictional staging endpoint allows wildcard origin.","severity":"medium","status":"open","remediation_notes":"Assigned for sprint review."}'

# 6. Get a single vulnerability by ID
curl http://127.0.0.1:5000/vulnerabilities/1

# 7. Update vulnerability details or remediation status
curl -X PATCH http://127.0.0.1:5000/vulnerabilities/1 \
  -H "Content-Type: application/json" \
  -d '{"status":"remediated","remediation_notes":"Added strict CSP header in staging."}'

# 8. Delete a vulnerability by ID
curl -X DELETE http://127.0.0.1:5000/vulnerabilities/1
```

## Temporary Remote Deployment — Ngrok

For Week 2 Day 4, the instructor approved ngrok as a temporary alternative to AWS EC2 deployment. AWS EC2 deployment remains a future course requirement.

### Deployment Architecture

Browser → Ngrok HTTPS Tunnel → Flask Application → PostgreSQL Database

### Deployment Steps

1. Start the local PostgreSQL database.
2. Activate the Python virtual environment.
3. Start the Flask application using `python3 app.py`.
4. Verify local connectivity at `http://127.0.0.1:5000/health`.
5. Install and authenticate ngrok.
6. Configure HTTP Basic Authentication using a private ngrok traffic policy file stored outside the repository.
7. Start the authenticated HTTPS tunnel:

```bash
ngrok http http://127.0.0.1:5000 --traffic-policy-file ~/ngrok-policy.yml
```

8. Open the generated HTTPS forwarding URL and authenticate.

### Deployment Troubleshooting

The initial ngrok connection returned HTTP 403 with an Apple AirTunes server header. Explicitly forwarding traffic to `127.0.0.1:5000` instead of the default localhost target resolved the issue.

### Verification Results

- Local Flask health check: HTTP 200.
- Authenticated remote health check: HTTP 200.
- Unauthenticated dashboard request: HTTP 401.
- Database connectivity: successful.
- Asset registration: successful.
- Vulnerability creation, retrieval, updating and deletion: successful.
- Severity and status filtering: successful.
- Record persistence after browser refresh: verified.

### Security and Deployment Limitations

- Ngrok credentials and authentication tokens must never be committed to GitHub.
- PostgreSQL remains locally hosted and is not directly exposed to the internet.
- The local machine, Flask application, PostgreSQL database and ngrok tunnel must remain operational for remote access.
- Only fictional training data should be used.
- This configuration is intended for educational demonstrations, not production use.
- Permanent AWS EC2 deployment will be configured during future coursework.
- Stop the ngrok tunnel when remote access is no longer required.
