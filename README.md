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

