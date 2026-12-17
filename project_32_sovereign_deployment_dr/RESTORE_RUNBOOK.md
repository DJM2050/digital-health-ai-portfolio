# Local database restore runbook

1. Stop writers and identify the authoritative backup plus its expected SHA-256.
2. Verify the backup checksum using a trusted manifest or separately stored digest.
3. Restore to a new target path; never overwrite the only known-good database.
4. Run SQLite `PRAGMA integrity_check` and inspect required tables.
5. Start the application against the restored copy in an isolated environment.
6. Validate record counts, application invariants and dependent services.
7. Record actual recovery time and the latest restored transaction timestamp.
8. Obtain service-owner approval before switching production traffic.

This runbook covers a local SQLite demonstration only. Enterprise DR requires independent failure domains, encrypted backups, access controls, immutable retention, tested key recovery, application-consistent snapshots and measured RPO/RTO.
