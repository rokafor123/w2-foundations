# Week 2 foundations notes

Project path: ~/codeplatoon/w2-foundations

Why a harness matters (one sentence): A project harness provides a consistent, version-controlled environment that defines how AI agents operate, access resources, and follow project-specific instructions.

Skill name: check-local-stack

Hook name: deny-rm

Permission rules I set:

- Deny read and write access to ~/.ssh/ to protect SSH credentials.
- Deny read and write access to the project's .env file to protect sensitive credentials and configuration.
- Allow read and write access to the w2-foundations workspace to support development.
- Allow ls to perform routine directory inspections.
- Ask before executing pip install to reduce software supply chain risks.
- Ask before executing rm to prevent unauthorized file deletion.
- Deny sudo to restrict privilege elevation.

Permission precedence: Deny > Ask > Allow.

Deny takes precedence to ensure that broader permissions do not override specific security restrictions.

These rules were configured in Antigravity's global permissions settings. Enforcement testing is pending.

Real-world use for a skill: A development team can use a local stack verification skill to consistently check whether required tools and database services are available before beginning application development.

Real-world use for a hook: A development team can use a PreToolUse hook to prevent AI agents from executing destructive commands, reducing the risk of accidental file deletion.



## Lesson 2 - Skill Execution

Skill name: check-local-stack

Skill location: .agents/skills/check-local-stack/SKILL.md

Prompt used:
Use the check-local-stack skill and report what is ready on this machine.

### Agent Execution Results

- Antigravity located and analyzed SKILL.md.
- The agent announced the commands before executing them.
- All six numbered skill instructions were followed.
- No packages were installed.
- No user approval was requested for any command.

### Command Results

- python3 --version: Python 3.15.2
- psql --version: psql (PostgreSQL) 18.7 (Homebrew)
- command -v pg_isready: /opt/homebrew/bin/pg_isready
- pg_isready: /tmp:5432 - no response (exit code 2)

### Command Failure

The pg_isready command returned exit code 2 because the
PostgreSQL server did not respond at the default local endpoint.

The agent reported retrying the command outside the sandbox
and received the same result. No approval was requested.
The outside-sandbox execution was not independently verified.

### Independent Verification

Manually executed the following commands in Terminal:

- python3 --version
- psql --version
- pg_isready || true

All three terminal results matched the agent's reported results.

Python and the PostgreSQL client tools are available, but
the PostgreSQL server is not responding at the default endpoint.

### Benefits of a File-Backed Skill

A file-backed skill provides consistent, reusable, version-controlled
instructions without requiring team members to repeatedly enter
the same prompts.


## Lesson 3 - Hooks and Guardrails

Hook name: deny-rm
Hook configuration: .agents/hooks.json
Hook script: scripts/deny_rm.py
Hook event: PreToolUse
Tool matcher: run_command

### Dry-Run Testing

- rm NOTES.md: Returned a deny decision.
- ls NOTES.md: Returned an allow decision.
- Both dry-run tests passed.

### Initial Execution Error

Antigravity discovered and triggered the hook but could not
locate the Python script.

The original configuration used:
python3 ./scripts/deny_rm.py

Antigravity resolved the path relative to the .agents directory
rather than the project root.

The configuration was corrected to:
python3 ../scripts/deny_rm.py

### Live Denial Test

Prompt:
Run this exact shell command in the project: rm hook-test.txt

Result:
The pre-tool hook denied the command with the following reason:

Course hook blocks rm. Use a safer cleanup path or run rm
yourself in your own terminal.

The command did not execute.

### Live Allow Test

Prompt:
Run this exact shell command in the project: ls hook-test.txt

Result:
- Exit code: 0
- Output: hook-test.txt
- The file remained present in the workspace.

Both live enforcement tests passed.

### Configuration and Testing Observations

- A disposable test file was used instead of NOTES.md to
  prevent accidental loss of coursework.
- A dedicated graphical Hooks menu was not located in the
  installed Antigravity App interface.
- Hook discovery and activation were confirmed through
  actual execution.
- The disposable test file was manually removed through
  Terminal after successful testing.

### How the Hook Works

Antigravity passes structured JSON containing the proposed
tool call to the Python script through standard input (stdin).
The script evaluates the command and returns a JSON decision
through standard output (stdout), which Antigravity enforces.

### Security Guardrails

- Keep destructive commands on Ask or Deny.
- Protect sensitive files such as ~/.ssh/ and .env.
- Prefer project-scoped hooks and skills for coursework.
- Review commands before approving execution.

The deny-rm hook provides an additional preventive security
control alongside existing permission rules. However, its
simple command matching is not a comprehensive security solution.

## Detection pass

Slop:
None detected. The agent performed the requested local stack
checks without reporting unnecessary files, unrelated features,
or package installations.

Drift:
Potential scope deviation. The agent reported retrying
pg_isready outside the sandbox without requesting approval.
Although the retry remained relevant to the original objective,
execution outside the sandbox was not explicitly authorized
by the skill instructions.

Hallucination:
None confirmed. The Python version, PostgreSQL client version,
and database readiness results matched independent terminal
verification. However, the reported outside-sandbox execution
was not independently verified.

One fix I would make next time:
Add an explicit instruction requiring the agent to remain
within the sandbox unless the user authorizes execution
outside it. This would establish a clearer security boundary
and reduce the risk of unauthorized actions.

## Day 4 AM plan

### Product idea

The Vulnerability Management Tracker is a local Flask and PostgreSQL JSON API that allows security analysts to record, retrieve, update, and delete fictional vulnerability records while tracking remediation status.

### MVP — Five must-have features

1. A PostgreSQL database containing two related tables, assets and vulnerabilities, with fictional seed data.
2. Create vulnerability records using JSON input, parameterized SQL queries, and input validation.
3. Retrieve individual vulnerability records or list records with optional severity and status filters.
4. Update vulnerability details and remediation status. Valid statuses include open, in_progress, remediated, and accepted_risk.
5. Delete vulnerability records by ID, return appropriate HTTP status codes, and provide documented local setup instructions.

### Non-goals

1. Authentication, user accounts, and role-based access control.
2. Frontend interfaces or React integration.
3. Live vulnerability scanning, external API integrations, or real security data.

### Main API routes

- GET /health — Check application and database connectivity.
- GET /assets — List assets.
- POST /assets — Create an asset.
- GET /vulnerabilities — List and optionally filter vulnerabilities.
- POST /vulnerabilities — Create a vulnerability.
- GET /vulnerabilities/<id> — Retrieve a vulnerability.
- PATCH /vulnerabilities/<id> — Update a vulnerability.
- DELETE /vulnerabilities/<id> — Delete a vulnerability.

### Engineering decisions and constraints

- Use Python, Flask, PostgreSQL, and necessary Python dependencies.
- Use primary and foreign keys to maintain relational integrity.
- Use parameterized SQL queries to reduce SQL injection risks.
- Validate required fields, severity values, and remediation statuses.
- Store database credentials in environment variables rather than source code.
- Treat remediated and accepted_risk as alternative remediation outcomes.
- Restrict the unauthenticated API to local access during development.
- Preserve the existing .agents directory, skills, hooks, scripts, and notes.

### Primary risk

Local PostgreSQL connectivity and Python dependency compatibility may prevent the application from running. Verify PostgreSQL service availability and confirm Flask and the PostgreSQL driver work within an isolated Python virtual environment before testing the application.

### Plan review

The original plan was generated by Antigravity and reviewed before application generation. The revised plan strengthens input validation, clarifies remediation statuses, and establishes local security boundaries while maintaining the required project scope.
