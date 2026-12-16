# Project 46 architecture

Telemetry batch → schema validation → Project 45 SLI/SLO assessment → alert fingerprint and deduplication → SQLite incident store → operator lifecycle → audit and metrics.

## Incident lifecycle
- open: new signal requires review.
- acknowledged: a named operator accepts ownership.
- resolved: an operator records a resolution note after investigation.
- Stale updates are rejected through optimistic version checks (HTTP 409).
- Repeated batches with the same idempotency key do not create duplicate processing; repeated active signals increment occurrence_count.

## Security controls
Only service, HTTP status, latency, timestamp and optional correlation ID are accepted. Request bodies, patient identifiers and clinical payloads are prohibited. No automated action is triggered. Production use requires identity, RBAC, TLS, secrets, immutable audit, alert routing, retention, backup and load testing.

## Integration roadmap
1. Add authenticated telemetry exporters for Project 41 gateway and Project 42 sync service.
2. Add OpenTelemetry trace/span context and Prometheus scrape configuration.
3. Add role-based operator workflows and on-call notification integration.
4. Validate alert deduplication and SLO burn rates using approved historical operational telemetry.
5. Add AI incident summarization only after evidence-grounding evaluation, privacy review and human approval.
