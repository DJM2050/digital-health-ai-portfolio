# Security, privacy and responsible-use baseline

- Use synthetic data only. Do not upload, commit or log real patient information.
- Never commit `.env`, access tokens, API keys or private certificates.
- Replace the development API key and use a managed secret store outside local development.
- Enforce TLS, OIDC, role-based access control, least privilege, rate limiting and audit logging before deployment.
- Validate and sanitize all external payloads; apply FHIR profile and terminology validation.
- Complete threat modelling, privacy impact assessment, security testing and data-retention review.
- Treat retrieved documents as untrusted content. A future LLM layer must resist prompt injection and must not follow instructions found in retrieved source text.
- Do not use outputs for diagnosis, triage, prescribing or individual patient-care decisions.
- DHIS2/eCHIS adapters are non-operational stubs and must be reviewed before connection to any live environment.
