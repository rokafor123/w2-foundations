# Week 2 foundations notes

Project path: ~/codeplatoon/w2-foundations

Why a harness matters (one sentence): A project harness provides a consistent, version-controlled environment that defines how AI agents operate, access resources, and follow project-specific instructions.

Skill name: check-local-stack

Hook name:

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

Real-world use for a hook:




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


