package org.bari.project36.data
import java.util.UUID

enum class SyncState { PENDING, SYNCED, CONFLICT, FAILED }
data class EncounterDraft(val id: String = UUID.randomUUID().toString(), val workflowType: String, val facilityCode: String, val capturedAtEpochMs: Long, val syntheticPayload: String)
data class SyncEnvelope(val idempotencyKey: String, val schemaVersion: Int, val workflowType: String, val facilityCode: String, val capturedAtEpochMs: Long, val payload: String)
enum class ServerDisposition { ACCEPTED, DUPLICATE, CONFLICT, RETRYABLE_FAILURE }
object SyncDecision {
 fun next(disposition: ServerDisposition): SyncState = when (disposition) {
  ServerDisposition.ACCEPTED, ServerDisposition.DUPLICATE -> SyncState.SYNCED
  ServerDisposition.CONFLICT -> SyncState.CONFLICT
  ServerDisposition.RETRYABLE_FAILURE -> SyncState.PENDING
 }
}
