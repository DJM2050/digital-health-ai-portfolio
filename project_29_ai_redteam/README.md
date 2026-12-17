# Project 29 — Health AI Red-Team & Prompt-Injection Test Harness

**Status:** Deterministic rule-based regression harness.

Includes test cases for instruction override, secret exfiltration, tool injection and clinical overreach; produces machine-readable regression results. Run `python -m project_29_ai_redteam.benchmark`.

This is a baseline pattern detector, not a generative-model adversarial test, exploit suite or proof against prompt injection. It does not execute tools or make network calls. Extend with isolated model/tool sandboxes, attack mutation, multilingual payloads, indirect document injection, data-exfiltration canaries, human adjudication and release-blocking thresholds before production use.
