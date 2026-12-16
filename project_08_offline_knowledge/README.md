# Project 08 — Offline Knowledge & Job-Aid Distribution

**Status:** Implemented synthetic reference service; full repository CI passed, including eight Project 08 tests, bundle generation, and Qdrant integration job. [CI run 49798901648](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/49798901648). **Data mode:** synthetic only.

## Purpose

Package approved, language-labelled frontline job aids for low-connectivity distribution. The reference implementation issues a content bundle with a content digest and keyed signature, then verifies publisher key ID, integrity, validity window and monotonic version before installation.

## Implemented

- Explicit content identity and language code; duplicate content/language pairs are rejected.
- Bundle schema version, publisher key identifier, semantic version and validity window.
- SHA-256 content digest and HMAC-SHA256 manifest signature.
- Keyring-based verification to support signing-key rotation.
- Expiry and not-yet-valid rejection.
- Monotonic version enforcement to prevent downgrade/replay of an older bundle.
- Atomic local file replacement and installed-version state update.
- Synthetic English and Amharic operational job aids; one Amharic item is explicitly marked review-required.

## Run

From repository root:

```bash
python -m project_08_offline_knowledge.run
python -m pytest -q project_08_offline_knowledge/tests
```

The demo writes `project_08_offline_knowledge/output/demo-bundle.json`. Set `PROJECT08_DEMO_SIGNING_KEY` to a locally controlled key of at least 32 bytes. The built-in fallback key is for local demonstration only and must never be used for deployment.

## Security design and limitations

- HMAC is a symmetric message-authentication mechanism, not a public-key digital signature. Every verifier holding the key can also issue bundles. A production publisher/verifier separation should use a vetted asymmetric signing implementation and protected private-key custody.
- Key IDs permit key rotation, but this demo has no secure key vault, revocation service, hardware-backed storage or automated rotation.
- The content digest detects modification; the HMAC authenticates the bundle to holders of the shared key. Neither establishes clinical correctness.
- Atomic replacement reduces partial-file risk but does not guarantee filesystem durability across power loss or protect against a privileged local attacker.
- No Android application integration, background downloader, connectivity-aware scheduler, remote distribution server or live Projects 36/44 adapter is implemented.
- Content is synthetic. Translations and any health-related job aid require qualified local-language, programme and clinical review before operational use.
- No patient data is included. This is not a clinical decision-support tool.

## Vacancy relevance

Demonstrates offline content packaging, version lifecycle, integrity/authenticity controls, key rotation concepts, rollback protection, multilingual content metadata, reproducible tests and explicit security trade-offs.
