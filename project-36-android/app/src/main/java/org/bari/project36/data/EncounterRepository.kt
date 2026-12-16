package org.bari.project36.data
import androidx.room.withTransaction
import org.bari.project36.security.PayloadCipher
import java.util.UUID

class EncounterRepository(private val database: LocalDatabase, private val cipher: PayloadCipher, private val now: () -> Long = System::currentTimeMillis) {
 private val dao get() = database.encounterDao()
 suspend fun capture(draft: EncounterDraft) {
  require(draft.workflowType.isNotBlank()) { "Workflow type is required" }
  require(draft.facilityCode.matches(Regex("[A-Z0-9_-]{2,32}"))) { "Use a non-identifying synthetic facility code" }
  require(draft.syntheticPayload.isNotBlank()) { "Payload is required" }
  val timestamp = now(); val encrypted = cipher.encrypt(draft.syntheticPayload)
  val idempotencyKey = UUID.randomUUID().toString()
  database.withTransaction {
   dao.insertEncounter(EncounterRow(draft.id, draft.workflowType, draft.facilityCode, draft.capturedAtEpochMs, encrypted, SyncState.PENDING.name, timestamp))
   dao.insertOutbox(OutboxRow(idempotencyKey, draft.id, createdAtEpochMs = timestamp))
  }
 }
 fun observe() = dao.observeEncounters()
}
