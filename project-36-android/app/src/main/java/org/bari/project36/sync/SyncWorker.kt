package org.bari.project36.sync
import android.content.Context
import androidx.room.Room
import androidx.work.*
import org.bari.project36.BuildConfig
import org.bari.project36.data.LocalDatabase
import org.bari.project36.security.PayloadCipher
import org.bari.project36.security.SyncTokenStore
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
class SyncWorker(context: Context, params: WorkerParameters) : CoroutineWorker(context, params) {
 override suspend fun doWork(): Result {
  val db = Room.databaseBuilder(applicationContext, LocalDatabase::class.java, "project36.db").build()
  return try {
   val token = SyncTokenStore(applicationContext).read()
    ?: return Result.failure(workDataOf("reason" to "SYNC_TOKEN_NOT_CONFIGURED"))
   val dao = db.encounterDao()
   for (item in dao.pendingOutbox()) {
    val encounter = dao.encounter(item.encounterId)
    if (encounter == null) { dao.recordAttempt(item.idempotencyKey, "MISSING_LOCAL_RECORD"); continue }
    try {
     val payload = PayloadCipher().decrypt(encounter.encryptedPayload)
     val code = post(token, encounter.id, item.idempotencyKey, encounter.workflowType, encounter.facilityCode, encounter.capturedAtEpochMs, payload)
     when (code) {
      in 200..299 -> dao.markSynced(encounter.id, item.idempotencyKey, System.currentTimeMillis())
      409 -> dao.markConflict(encounter.id, item.idempotencyKey, System.currentTimeMillis())
      in 400..499 -> dao.markFailed(encounter.id, item.idempotencyKey, System.currentTimeMillis(), "HTTP_$code")
      else -> { dao.recordAttempt(item.idempotencyKey, "HTTP_$code"); return Result.retry() }
     }
    } catch (e: Exception) { dao.recordAttempt(item.idempotencyKey, e.javaClass.simpleName.take(80)); return Result.retry() }
   }
   Result.success()
  } finally { db.close() }
 }
 private fun post(token: String, encounterId: String, idempotencyKey: String, workflow: String, facility: String, capturedAt: Long, payload: String): Int {
  val connection = (URL(BuildConfig.SYNC_BASE_URL.trimEnd('/') + "/api/v1/encounters").openConnection() as HttpURLConnection).apply {
   requestMethod = "POST"; connectTimeout = 10000; readTimeout = 15000; doOutput = true
   setRequestProperty("Content-Type", "application/json"); setRequestProperty("Idempotency-Key", idempotencyKey)
   setRequestProperty("Authorization", "Bearer $token")
  }
  return try {
   val body = JSONObject().put("id", encounterId).put("schemaVersion", 1).put("workflowType", workflow)
    .put("facilityCode", facility).put("capturedAtEpochMs", capturedAt).put("payload", payload).toString()
   connection.outputStream.use { it.write(body.toByteArray(Charsets.UTF_8)) }; connection.responseCode
  } finally { connection.disconnect() }
 }
 companion object {
  private const val UNIQUE_WORK = "project36-outbox-sync"
  fun enqueue(context: Context) {
   val constraints = Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()
   val request = OneTimeWorkRequestBuilder<SyncWorker>().setConstraints(constraints).build()
   WorkManager.getInstance(context).enqueueUniqueWork(UNIQUE_WORK, ExistingWorkPolicy.APPEND_OR_REPLACE, request)
  }
 }
}
