# Week 2 Day 4 — AI Prompt Log

## Project: Vulnerability Management Tracker

### Objective

Transform an AI-generated Flask and PostgreSQL application into an engineered, independently verified full-stack application.

### AI Tools Used

- Antigravity: Planning, code generation, engineering review and implementation.
- ChatGPT: Technical supervision, troubleshooting, independent verification guidance and documentation.

### Version Control Checkpoints

- Approved application plan: `9af8796`
- Original AI-generated application: `75e0a31`
- Original application tag: `day4-am-original`
- AM engineered application: `20e1e67`
- PM deployment readiness improvements: `1485e44`
- Working branch: `w2d4-challenges`

---

## Prompt 1 — AM Application Planning

**Purpose:** Establish the MVP, non-goals, API routes, constraints and implementation risks before generating code.

**Outcome:** Successful.

**Human intervention:** Reviewed and refined the proposed plan, clarified remediation statuses, strengthened validation requirements and established local security boundaries.

**Verification:** Approved plan documented in NOTES.md and committed before application generation.

### Exact Prompt

I need a local Flask + PostgreSQL JSON API for a beginner project called Vulnerability Management Tracker.

The application should allow a security analyst to record, retrieve, update, and delete fictional vulnerability records and track their remediation status.

Constraints:
- Python, Flask, and PostgreSQL only, with necessary Python dependencies.
- Runnable locally.
- Simple CRUD JSON API.
- Use a simple relational database schema.
- Use fictional data only.
- Use parameterized SQL queries.
- Do not hardcode database credentials.
- Include a README with setup steps.
- Preserve the existing .agents directory, skills, hooks, scripts, and NOTES.md.

Do not write application code yet.
Do not create or modify files.
Do not install packages or start services.

Draft a short plan with:

1. One-sentence product idea.
2. Five must-have features (MVP).
3. Three non-goals for today.
4. Main API routes (HTTP method + path).
5. One risk I should watch for.

Keep the plan under one page and appropriate for a beginner learning Flask and PostgreSQL.

Return the proposed plan in the conversation only.
---

## Prompt 2 — Original Application Generation

**Purpose:** Generate the initial Flask and PostgreSQL application according to the approved plan.

**Outcome:** Functionally successful, but engineering improvements were required.

**Identified issues:**
- Undocumented asset_id filter.
- Seed script assumptions about database IDs.
- Duplicate seed records during repeated initialization.
- Inadequate exception information protection.
- Missing maximum string length validation.
- Transaction consistency concerns.

**Verification:** All eight API routes, four CRUD operations, six negative tests and database persistence were manually verified.

**Version control:** Original generated application preserved in commit `75e0a31` and tagged `day4-am-original`.

### Exact Prompt

Build the Vulnerability Management Tracker Flask application using PostgreSQL for CRUD operations and expose a simple JSON API.

Follow the approved MVP, non-goals, API routes, and engineering constraints in NOTES.md under "Day 4 AM plan".

Implementation requirements:

- Use Python, Flask, PostgreSQL, and a suitable PostgreSQL Python adapter.
- Create the assets and vulnerabilities tables with primary and foreign key relationships.
- Include fictional seed data and database initialization instructions.
- Implement all eight API routes specified in the approved plan.
- Use parameterized SQL queries and validate incoming JSON data.
- Return appropriate JSON responses and HTTP status codes.
- Load database connection settings from environment variables.
- Bind the application to localhost by default.
- Include requirements.txt for Python dependencies.
- Include a .env.example containing placeholder configuration values only.
- Update README.md with application setup, database initialization, execution, and API testing instructions. Preserve the existing Day 1 documentation.
- Keep the code simple, readable, and appropriate for a beginner learning Flask and PostgreSQL.

Guardrails:

- Preserve .agents/, scripts/, NOTES.md, and existing Git history.
- Ensure .gitignore protects virtual environments and actual credential files.
- Do not introduce React, Docker, authentication, external APIs, or live vulnerability scanning.
- Do not use real security data or hardcoded credentials.
- Do not install packages, start services, or modify databases yet.
- Do not execute commands outside the sandbox without my explicit approval.
- Do not commit, push, or create Git branches or tags. I will handle Git operations manually.

After generating the application, report:
1. Files created or modified.
2. Purpose of each file.
3. Important implementation decisions.
4. Dependencies and setup requirements.
5. Any known limitations or unverified functionality.

Stop after generating the initial application so I can preserve the original generated version in Git before making improvements.
---

## Prompt 3 — AM Read-Only Engineering Review

**Purpose:** Identify slop, drift, hallucinations, security weaknesses and reliability concerns.

**Outcome:** Successful.

**Human intervention:** Reviewed findings and selected targeted improvements instead of authorizing unnecessary architectural changes.

**Verification:** Findings evaluated against the approved plan, application source and observed runtime behavior.

### Exact Prompt

Perform a read-only engineering review of the generated Vulnerability Management Tracker application.

Compare the implementation against the approved Day 4 AM plan in NOTES.md.

Review app.py, db.py, validation.py, requirements.txt, .env.example, sql/schema.sql, sql/seed.sql, and README.md.

Evaluate the following:

1. Slop — unnecessary code, dependencies, files, or complexity.
2. Drift — deviations from the approved MVP, constraints, or non-goals.
3. Hallucination — inaccurate documentation, unsupported claims, or incorrect implementation assumptions.
4. Security — parameterized SQL, input validation, credential handling, error handling, and local-only access.
5. Reliability — database transactions, connection management, and repeatability of database initialization.

We have already manually verified all eight API routes, six negative tests, filtering, and database persistence.

Known issues:
- The seed script assumes asset IDs start at 1 and can create duplicate records when rerun.
- README.md contains an unnecessary trailing blank line.

For each additional finding, provide the filename, line number, explanation, severity, and recommended minimal fix.

Distinguish confirmed findings from potential concerns.

Do not read the private .env file, modify files, install packages, execute database changes, perform Git operations, or execute commands outside the sandbox.

Provide a concise report and stop.
---

## Prompt 4 — AM Corrective Implementation

**Purpose:** Implement targeted improvements identified during the engineering review.

**Outcome:** Successful with remaining limitations.

**Engineering improvements:**
- Generic client-facing exception responses.
- Schema-aligned input length validation.
- Improved sequential seed repeatability.
- Removal of undocumented filtering.
- Explicit transaction rollbacks.
- Documentation corrections.

**Verification:** All 24 regression tests and both sequential seed repeatability tests passed.

**Remaining limitations:** Concurrent seed execution was not verified. Initial exception logging protection required additional PM improvements.

### Exact Prompt

Implement the following targeted engineering improvements to the Vulnerability Management Tracker based on the completed read-only engineering review.

Continue following the approved Day 4 AM plan in NOTES.md.

### Required fixes

1. Security — Error handling
- Remove raw database and runtime exception details from API responses.
- Log appropriate exception information server-side without exposing credentials.
- Return generic JSON error messages.
- Preserve appropriate HTTP status codes.

2. Input validation
- Add maximum string length validation matching the PostgreSQL schema:
  - name: 120 characters
  - asset_type: 60 characters
  - environment: 40 characters
  - owner_team: 100 characters
  - title: 200 characters
- Apply the relevant validation to both creation and update operations.
- Return HTTP 400 for oversized input.

3. Database seed reliability
- Remove assumptions that asset IDs start at 1.
- Associate seed vulnerabilities with their intended fictional assets using reliable database lookups or returned IDs.
- Make repeated seed execution safe without duplicating records or overwriting existing remediation information.
- Preserve the original fictional seed records.
- Do not introduce destructive SQL operations.
- Ensure the solution is compatible with the existing database schema, or clearly explain any required schema changes before implementing them.

4. Scope control
- Remove the undocumented asset_id query filter from GET /vulnerabilities.
- Preserve severity and status filtering.

5. Transaction consistency
- Add explicit rollback before the identified early 404 returns where appropriate.

6. Documentation
- Remove the unnecessary trailing blank line in README.md.
- Update setup instructions to accurately reflect the improved seed behavior.

### Constraints

- Preserve all eight approved API routes.
- Preserve Python, Flask, PostgreSQL and existing dependencies.
- Preserve parameterized SQL queries.
- Preserve localhost binding and disabled debug mode by default.
- Preserve existing project harness, skills, hooks, scripts and NOTES.md.
- Do not introduce authentication, React, Docker, connection pooling, database triggers or unrelated refactoring.
- Do not access or modify the private .env file.
- Do not execute database changes, install packages, restart services or perform Git operations.
- Do not execute commands outside the sandbox.

Verify the findings against the actual source before making changes.

After implementing the fixes, report:
- Files modified.
- Changes made and reasons.
- Any schema compatibility concerns.
- Recommended regression tests.
- Any unresolved issues.

Stop after providing the implementation report.
---

## Prompt 5 — PM Deployment Readiness Review

**Purpose:** Evaluate deployment readiness using Security, Operability and Simplicity engineering lenses.

**Outcome:** Successful with conditional deployment readiness.

**Human intervention:**
- Rejected passwords embedded in shell commands.
- Rejected public PostgreSQL exposure.
- Selected restricted EC2 network access.
- Qualified seed idempotency claims.
- Deferred unnecessary persistent service configuration.

**Verification:** Reviewed proposed changes before authorizing implementation.

### Exact Prompt

Act as a senior Python, cloud security, and DevOps engineer reviewing a beginner student's existing Flask and PostgreSQL application for AWS EC2 deployment.

## Context

This project is the Vulnerability Management Tracker developed during Code Platoon Week 2 Day 4 AM.

- Current branch: w2d4-challenges
- Original generated commit: 75e0a31
- Original version tag: day4-am-original
- Engineered application commit: 20e1e67
- All 24 application regression tests passed locally.
- Sequential database seed repeatability was verified.
- The application must remain functional locally for Week 3.

## Task

Perform a read-only deployment readiness review of app.py, db.py, validation.py, requirements.txt, .env.example, README.md, sql/schema.sql, and sql/seed.sql.

Evaluate the application using three engineering lenses:

### Security
- Database credential management.
- Flask host binding and debug configuration.
- Database connection security.
- Exception handling and sensitive information exposure.
- Appropriate EC2 security group restrictions.

### Operability
- Python and dependency compatibility with Ubuntu 22.04.
- PostgreSQL installation and database initialization.
- Database user permissions.
- Environment variable configuration.
- Application startup and port configuration.
- Health checks and remote API verification.

### Simplicity
- Reuse of the existing application and SQL scripts.
- Avoidance of unnecessary dependencies and infrastructure.
- Preservation of the existing eight API routes.
- Consistent local and remote startup instructions.

## Proposed deployment constraints
- Ubuntu 22.04 EC2 instance.
- Python, Flask, and PostgreSQL.
- PostgreSQL and Flask hosted on the same instance.
- Local Flask port remains 5000.
- Remote Flask port is 8000.
- Restrict SSH and remote API access to my public IP address.
- Do not expose PostgreSQL publicly.
- Use a dedicated PostgreSQL application user.
- Retain SCRAM-SHA-256 authentication where configured.
- Store database credentials in environment variables.
- Preserve the existing JSON API without adding a frontend or CSV export.

## Output format
Provide:
1. Deployment readiness findings organized by Security, Operability, and Simplicity.
2. Existing improvements that satisfy the three engineering lenses.
3. Any additional changes required before deployment, with file names and line references.
4. A proposed step-by-step EC2 deployment plan.
5. Potential slop, drift, or hallucinations.
6. Any assumptions requiring manual verification.

## Restrictions
Do not modify files, install packages, execute deployment commands, create AWS resources, access private .env contents, access SSH keys, perform Git operations, or execute outside the sandbox.

Provide the review and proposed plan only, then stop.
---

## Prompt 6 — PM Security and Operability Improvements

**Purpose:** Implement approved deployment readiness improvements without changing the existing application architecture.

**Outcome:** Successful with two reviewed scope deviations.

**Engineering improvements:**
- Exception-type logging instead of raw exception messages.
- One MiB request body limit.
- JSON HTTP 413 and HTTP 500 responses.
- Five-second database connection timeout.
- Empty port configuration fallback.
- Updated Python compatibility documentation.

**AI drift:** Antigravity additionally implemented a general exception handler and an empty host configuration fallback.

**Human decision:** Both deviations were reviewed and accepted.

**Verification:** Local startup, database connectivity, CRUD regression tests, validation tests and simulated exception handling tests passed.

**Remaining limitation:** Database connection timeout behavior was not independently tested against an actual network timeout.

### Exact Prompt

Act as a senior Python and DevOps engineer implementing supervisor-approved deployment readiness improvements for the existing Vulnerability Management Tracker.

Follow the deployment readiness review you just completed and implement only the following approved changes.

## Security
1. Replace incomplete exception-message sanitization with safe server-side logging that records the exception type and relevant operation without logging raw exception messages, database credentials, connection strings, or sensitive request contents.
2. Set Flask MAX_CONTENT_LENGTH to 1 MB. Add a JSON HTTP 413 error handler for oversized requests.

## Operability
3. Add a five-second PostgreSQL connection timeout to both supported database connection configuration paths in db.py.
4. Add a generic HTTP 500 JSON error handler that returns a safe error message. Preserve existing specialized database, configuration, 404, 405, and health-check error handling.

## Simplicity
5. Handle an empty FLASK_PORT environment variable by falling back to port 5000. Preserve the ability to configure port 8000 on EC2.
6. Update README.md to specify Python 3.10 or later. Preserve existing local setup instructions. Do not write unverified EC2 deployment instructions yet.

## Constraints
- Modify only app.py, db.py, and README.md.
- Preserve all eight existing API routes.
- Preserve the existing PostgreSQL schema and seed data.
- Preserve existing input validation and parameterized SQL queries.
- Preserve local defaults of 127.0.0.1:5000 with debug disabled.
- Do not introduce new dependencies.
- Do not modify .env, .env.example, requirements.txt, NOTES.md, or existing skills, hooks, and scripts.
- Do not install packages, change databases, start or stop services, create AWS resources, access SSH keys, or perform Git operations.
- Do not execute outside the sandbox.

## Verification
Perform syntax checks and any safe isolated tests available within the sandbox. Do not claim that runtime or integration tests passed unless they were actually executed successfully.

## Output format
Report:
1. Files modified.
2. Each change and its purpose.
3. Relevant code and line references.
4. Tests actually performed and their results.
5. Remaining limitations.
6. Any deviations from the approved instructions.

Stop after implementing and reporting these changes.
---

## Prompt 7 — Frontend Planning and Implementation

**Purpose:** Generate a functional frontend using HTML, CSS and vanilla JavaScript while preserving the existing backend.

**Outcome:** Successful.

**Human intervention:** Selected a framework-free frontend and prioritized working functionality over unnecessary architectural complexity.

**Verification:**
- Dashboard rendering.
- Database health indicator.
- Asset registration.
- Vulnerability CRUD operations.
- Severity and status filtering.
- Database persistence after browser refresh.
- Targeted JavaScript source review.
- Authenticated remote HTTP 200 response.
- Unauthenticated dashboard HTTP 401 response.

**Potential improvements:** Client-side timeouts, overlapping filter requests, error notification accuracy, frontend complexity and table responsiveness.

### Exact Prompt

Act as a senior full-stack Flask engineer. I have a 15-minute deadline.

Implement a functional, professional frontend for my existing Vulnerability Management Tracker.

Current branch: w2d4-challenges.
Current backend checkpoint: 1485e44.

First inspect app.py, validation.py and the existing API request and response structures. Produce a brief implementation plan, then immediately implement it.

### Create
- templates/index.html
- static/style.css
- static/app.js

### Modify
- app.py: Add a GET / route using render_template to serve the dashboard.
- README.md: Document how to access the frontend.

### Frontend requirements
- Professional dark navy cybersecurity dashboard.
- Live asset and vulnerability summary cards.
- Database health indicator.
- Asset inventory and asset registration form.
- Vulnerability listing, creation, editing and deletion.
- Severity and status filters.
- Color-coded severity and remediation status.
- All required fields based on existing backend validation.
- Delete confirmation.
- Success and error notifications.
- Responsive layout.

### Constraints
- Plain HTML, CSS and vanilla JavaScript only.
- No React, Node.js, npm, Bootstrap, or external dependencies.
- Use relative API URLs and Fetch API.
- Connect to actual existing backend data.
- Do not hardcode sample records.
- Preserve all eight existing API routes.
- Preserve existing database schema, validation and security controls.
- Render untrusted data safely using textContent or equivalent safe DOM methods.
- Do not modify db.py, validation.py, .env, SQL files or existing agent configuration.
- Do not install packages, access credentials, change database records, perform Git operations or execute outside the sandbox.

Perform available syntax checks and report any limitations.

Keep the implementation simple and prioritize working functionality over elaborate styling.

Implement now and report modified files, completed features and test results.
---

## Confirmed AI Mistake and Correction

The original generated application included an undocumented asset_id filter that was outside the approved MVP.

The filter was identified during engineering review, removed through a targeted corrective prompt, and independently retested to confirm that the approved severity and status filters remained functional.

A second security improvement addressed incomplete exception sanitization by replacing raw exception-message handling with exception-type logging and generic client-facing error responses.

## Deployment Decision

Ngrok was used as an instructor-approved temporary alternative to AWS EC2 due to time constraints.

An initial HTTP 403 response was investigated using HTTP response headers. Explicitly forwarding ngrok traffic to 127.0.0.1:5000 resolved the connectivity issue.

AWS EC2 deployment remains a future coursework requirement.

## Final Engineering Reflection

AI-generated code provided a functional starting point, but human-directed planning, scope control, source inspection, security review, independent testing and version control were necessary to establish confidence in the application.

The original generated application remains available in Git for comparison with the engineered implementation.
