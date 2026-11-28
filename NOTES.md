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

## Day 4 AM — Engineering Review and Detection Pass

### Original generated application

The original AI-generated Flask and PostgreSQL application was preserved before engineering improvements.

- Approved plan commit: 9af8796
- Original generated application commit: 75e0a31
- Original application tag: day4-am-original

### Slop

The engineering review identified minor duplicated validation logic and unnecessary trailing whitespace in README.md.

The README formatting was corrected. Validation refactoring was deferred to avoid unnecessary complexity.

### Drift

The generated application included an undocumented asset_id query filter that was not part of the approved MVP.

The additional filter was removed to maintain the approved scope. Severity and status filtering were preserved and successfully retested.

### Hallucination

No hallucinations were confirmed during the engineering review and functional testing.

Application behavior, database relationships, API routes, and documented configuration were evaluated through source inspection and runtime verification.

### Engineering improvements

1. Removed internal database and runtime exception details from client-facing JSON responses.
2. Added maximum string length validation consistent with PostgreSQL column limits.
3. Improved the seed script to resolve asset IDs dynamically and prevent duplicate records during sequential execution.
4. Removed the undocumented asset_id query filter.
5. Added explicit transaction rollbacks before early 404 responses.
6. Corrected README formatting and documented improved seed behavior.

### Testing results

Original application:

- All eight API routes passed functional testing.
- All four CRUD operations were verified.
- All six planned negative tests passed.
- Database persistence was independently verified using PostgreSQL.

Improved application:

- Retrieval and filtering regression tests: 7/7 passed.
- Maximum string length validation tests: 6/6 passed.
- CRUD and transaction regression tests: 8/8 passed.
- Simulated error-handling tests: 3/3 passed.
- Total regression tests: 24/24 passed.
- Sequential seed repeatability tests: 2/2 passed.

Final database state:

- Assets: 6, including two fictional testing assets.
- Vulnerabilities: 4.
- Temporary vulnerability test records were successfully deleted.
- Repeated seed execution did not increase database record counts.

### Remaining limitations

- The application uses Flask's development server and is intended for local development.
- Authentication and authorization remain outside the approved MVP.
- Server-side exception sanitization does not guarantee removal of all sensitive information.
- Seed duplicate prevention is designed for sequential execution, not concurrent execution.
- Seed initialization with different starting IDs and preservation of modified remediation information were reviewed in code but not independently runtime-tested.
- Error-handling tests simulated database failures rather than interrupting the running PostgreSQL service.
- PostgreSQL was started manually using pg_ctl because the Homebrew-managed service did not start successfully.
- Connection pooling, database triggers, dependency locking, and validation refactoring were deferred.

### One fix I would make next time

Include database schema limits, safe exception handling, and repeatable seed initialization in the original generation prompt to reduce corrective work after generation.

### Engineering reflection

The generated application provided a functional starting point, but successful execution alone did not establish its reliability or security.

Human-directed planning, source review, detection, regression testing, and Git version control helped transform the generated application into a more reliable and maintainable backend while preserving the original implementation for comparison.

The application is working locally and ready to serve as the foundation for the Day 4 PM deployment exercise.


## Day 4 PM — Pre-Deployment Engineering Review

### Objective

Prepare the existing Vulnerability Management Tracker Flask and PostgreSQL JSON API for AWS EC2 deployment while preserving local functionality for Week 3.

### Git Checkpoints

- Original AI-generated application: `75e0a31`
- Original application tag: `day4-am-original`
- AM engineered application: `20e1e67`
- Working branch: `w2d4-challenges`

### Technical Supervisor Review

Antigravity performed a read-only deployment readiness review using the Security, Operability, and Simplicity engineering lenses.

The application was determined to be conditionally ready for EC2 deployment, subject to environment configuration, database permissions, network restrictions, and additional hardening.

The proposed changes were reviewed before implementation. Only app.py, db.py, and README.md were authorized for modification.

### Security Improvements

- Replaced incomplete regex-based exception sanitization with logging that records exception types rather than raw exception messages.
- Implemented a 1 MiB request body limit.
- Added a JSON HTTP 413 response for oversized requests.
- Preserved parameterized SQL queries, input validation, environment-based credentials, and disabled debug mode.

### Operability Improvements

- Added a five-second PostgreSQL connection timeout to both supported database configuration methods.
- Added generic JSON HTTP 500 error handling.
- Preserved specialized database, configuration, and health-check error responses.

### Simplicity Improvements

- Implemented a fallback to port 5000 when FLASK_PORT is empty or contains only whitespace.
- Preserved configurable remote port support.
- Updated README.md to specify Python 3.10 or later.
- Preserved all eight existing API routes without introducing additional dependencies.

### Detection Pass — Slop, Drift, and Hallucination

**Slop:** No unnecessary dependencies, infrastructure, or substantial redundant code were introduced.

**Drift:** Antigravity disclosed two additional implementation changes:

- A general Exception handler to reduce the risk of Flask logging raw exception details.
- An empty FLASK_HOST fallback to 127.0.0.1.

Both deviations were independently reviewed and accepted because they supported the approved security and configuration objectives.

**Hallucination:** No confirmed hallucinations were identified in the implemented changes. Deployment environment assumptions remain subject to verification on EC2.

### AI Recommendations Rejected or Modified

- Rejected database passwords embedded directly in shell commands because they could expose credentials.
- Selected interactive password entry for remote database configuration.
- Selected restricted EC2 security group access rather than unrestricted public access.
- Rejected unnecessary public PostgreSQL exposure.
- Qualified the AI's seed idempotency claim because only sequential repeatability has been verified.
- Rejected assumptions about automatically assigned PostgreSQL sequence IDs.
- Deferred optional persistent service configuration until basic deployment is verified.

### Independent Verification Results

- Git diff inspection: Passed.
- Authorized file scope: Passed.
- Git whitespace verification: Passed.
- Local Flask startup: Passed.
- Database connectivity and read operations: 5/5 passed.
- CRUD and database persistence checks: 8/8 passed.
- Input validation and request size checks: 3/3 passed.
- Isolated exception handling, sensitive logging, and port configuration checks: 7/7 passed.
- All eight API routes exercised successfully.
- Python dependency verification: Passed.

### Final Local Application State

- Flask host: 127.0.0.1
- Flask port: 5000
- Debug mode: Disabled
- PostgreSQL: Accepting connections
- Database: vuln_tracker
- Assets: 7
- Vulnerabilities: 4
- Health endpoint: HTTP 200

The fictional PM test vulnerability was deleted and its removal independently confirmed through PostgreSQL. The associated test asset was retained.

### Remaining Limitations

- Flask's development server is not suitable for production.
- Direct remote HTTP access does not provide TLS encryption.
- The API does not implement authentication and must remain restricted to authorized network access.
- Exception tests used simulated failures rather than actual database outages.
- Logging checks were limited to the tested application exception paths.
- Database connection timeout configuration was reviewed and tested through agent-reported mocked checks, not an actual network timeout.
- EC2 deployment and remote integration testing have not yet been performed.

### Engineering Reflection

The AI assistant acted as an implementation tool rather than an independent decision-maker. Deployment recommendations were reviewed, implementation scope was explicitly controlled, deviations were evaluated, and application behavior was independently verified before deployment.

The application remains functional locally and is ready to proceed to EC2 environment preparation.


## Week 2 Day 4 — Frontend Engineering and Remote Deployment

### Implementation

Used Antigravity to generate a frontend for the existing Vulnerability Management Tracker using HTML, CSS and vanilla JavaScript.

Created:
- `templates/index.html`
- `static/style.css`
- `static/app.js`

Modified:
- `app.py`
- `README.md`

Preserved all eight original API endpoints, database schema, backend validation and existing security controls.

### Engineering Review

**Security**
- Used `textContent` and `createElement()` to safely render database records.
- Preserved server-side input validation and parameterized SQL queries.
- Implemented HTTP Basic Authentication through ngrok.
- Stored ngrok authentication configuration outside the Git repository.
- Added confirmation before vulnerability deletion.

**Operability**
- Implemented a database health indicator.
- Added success and error notifications.
- Implemented dashboard refreshes following database modifications.
- Verified record persistence after browser refresh.
- Established remote HTTPS connectivity through ngrok.

**Simplicity**
- Used HTML, CSS and vanilla JavaScript without introducing frontend frameworks.
- Reused the existing Flask API and PostgreSQL database.
- Implemented a reusable JavaScript API request function.
- Used relative API endpoints to support local and remote access.

### Independent Verification

The following manual tests passed:

- Local Flask health check: HTTP 200.
- Authenticated remote health check: HTTP 200.
- Unauthenticated dashboard access: HTTP 401.
- Dashboard rendering and database connectivity.
- Severity and status filtering.
- Vulnerability creation and persistence.
- Vulnerability editing and persistence.
- Vulnerability deletion and persistence.
- Asset registration.
- Preliminary frontend security checks.
- Targeted JavaScript source code review.
- Git diff whitespace checks.

The temporary vulnerability was deleted after testing. The fictional Training-Web-Server asset was retained because asset deletion is not supported by the existing API.

### Deployment Troubleshooting

The initial ngrok tunnel returned HTTP 403 with an Apple AirTunes server header.

The local Flask health endpoint returned HTTP 200 with a Werkzeug server header, indicating that Flask and PostgreSQL were operational.

The issue was resolved by explicitly configuring ngrok to forward requests to `127.0.0.1:5000`.

Subsequent authenticated remote requests returned HTTP 200.

### AI Output Review and Potential Improvements

The generated frontend was reviewed for unsafe DOM manipulation, hardcoded URLs, API communication, input handling and error handling.

Potential improvements identified:

- Add explicit client-side API request timeouts.
- Prevent overlapping filter requests from displaying stale results.
- Distinguish successful database modifications from subsequent dashboard refresh failures.
- Simplify frontend code where practical.
- Improve table responsiveness on smaller screens.

These improvements were deferred to preserve the verified working application.

### Deployment Decision

Due to time constraints, ngrok was selected as a temporary alternative to AWS EC2. The instructor approved this approach for the current assignment.

AWS EC2 deployment remains a future coursework requirement. No AWS resources were provisioned during this deployment.

The application is intended for educational demonstrations using fictional data and is not production-ready.

### Lessons Learned

- AI-generated code must be independently reviewed and tested.
- Successful syntax checks do not guarantee successful application integration.
- HTTP response headers can help identify the actual source of connectivity problems.
- Security controls must be verified through both authenticated and unauthenticated requests.
- A working application should include reproducible documentation and transparent limitations.
