package org.bari.project36.data
import androidx.room.*
import kotlinx.coroutines.flow.Flow
@Entity(tableName = "encounters")
data class EncounterRow(@PrimaryKey val id: String, val workflowType: String, val facilityCode: String, val capturedAtEpochMs: Long, val encryptedPayload: ByteArray, val state: String, val updatedAtEpochMs: Long)
@Entity(tableName = "sync_outbox")
data class OutboxRow(@PrimaryKey val idempotencyKey: String, val encounterId: String, val attempts: Int = 0, val lastErrorCode: String? = null, val createdAtEpochMs: Long)
@Dao
interface EncounterDao {
 @Insert(onConflict = OnConflictStrategy.ABORT) suspend fun insertEncounter(row: EncounterRow)
 @Insert(onConflict = OnConflictStrategy.ABORT) suspend fun insertOutbox(row: OutboxRow)
 @Query("SELECT * FROM encounters ORDER BY capturedAtEpochMs DESC") fun observeEncounters(): Flow<List<EncounterRow>>
 @Query("SELECT * FROM sync_outbox ORDER BY createdAtEpochMs LIMIT :limit") suspend fun pendingOutbox(limit: Int = 50): List<OutboxRow>
 @Query("SELECT * FROM encounters WHERE id = :id LIMIT 1") suspend fun encounter(id: String): EncounterRow?
 @Query("UPDATE encounters SET state = :state, updatedAtEpochMs = :now WHERE id = :id") suspend fun updateState(id: String, state: String, now: Long)
 @Query("UPDATE sync_outbox SET attempts = attempts + 1, lastErrorCode = :error WHERE idempotencyKey = :key") suspend fun recordAttempt(key: String, error: String?)
 @Query("DELETE FROM sync_outbox WHERE idempotencyKey = :key") suspend fun removeOutbox(key: String)
 @Transaction suspend fun markSynced(id: String, key: String, now: Long) { updateState(id, SyncState.SYNCED.name, now); removeOutbox(key) }
 @Transaction suspend fun markConflict(id: String, key: String, now: Long) { updateState(id, SyncState.CONFLICT.name, now); removeOutbox(key) }
 @Transaction suspend fun markFailed(id: String, key: String, now: Long, error: String) { updateState(id, SyncState.FAILED.name, now); recordAttempt(key, error); removeOutbox(key) }
}
@Database(entities = [EncounterRow::class, OutboxRow::class], version = 1, exportSchema = true)
abstract class LocalDatabase : RoomDatabase() { abstract fun encounterDao(): EncounterDao }
