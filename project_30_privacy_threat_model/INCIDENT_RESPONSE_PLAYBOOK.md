# Synthetic health-data incident response playbook

1. **Detect and triage:** record alert ID, discovery time, affected service, suspected data classes and reporter. Do not copy sensitive payloads into tickets.
2. **Contain:** revoke exposed credentials, isolate affected integration, pause unsafe export/sync and preserve minimum necessary forensic metadata.
3. **Assess:** identify controller/processor responsibilities, affected populations, data types, access scope, exfiltration evidence and ongoing risk.
4. **Escalate:** notify designated security, privacy, legal, clinical/programme and executive owners under approved organizational and jurisdictional timelines.
5. **Preserve evidence:** retain access-controlled logs, hashes, system snapshots and chain-of-custody notes; do not alter original evidence.
6. **Recover:** rotate secrets, patch the root cause, restore from verified backup and validate integrity before resuming service.
7. **Communicate and remediate:** use approved notification channels, document decisions, support affected people and track corrective actions.
8. **Learn:** conduct a blameless review, update threat model, controls, tests and training.

This is a generic planning template. It does not specify statutory notification deadlines or replace an approved organizational incident response plan.
