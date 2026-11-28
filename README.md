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

- `app.py`: Flask application and JSON API routes (`GET /health`, `GET/POST /assets`, `GET/POST /vulnerabilities`, `GET/PATCH/DELETE /vulnerabilities/<id>`).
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

### 6. Test the API Endpoints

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
