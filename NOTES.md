# Week 2 foundations notes

Project path: ~/codeplatoon/w2-foundations

Why a harness matters (one sentence):

Skill name:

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

Real-world use for a skill:

Real-world use for a hook:
