package org.bari.project36.data

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.runBlocking
import org.bari.project36.BuildConfig
import org.bari.project36.security.PayloadCipher
import org.bari.project36.security.SyncTokenStore
import org.bari.project36.sync.SyncWorker
import kotlinx.coroutines.delay
import java.net.HttpURLConnection
import java.net.URL
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNotNull
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class LocalPersistenceIntegrationTest {
    @Test
    fun encryptedPayloadAndDurableOutboxSurviveDatabaseReopen() = runBlocking {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val databaseName = "project36-instrumentation.db"
        context.deleteDatabase(databaseName)
        val cipher = PayloadCipher("project36_instrumentation_payload_v1")
        val payload = """{"visitType":"routine_follow_up","synthetic":true,"observations":[{"code":"SYNTH-WEIGHT","value":12.4}]}"""
        val encounterId = "synthetic-instrumentation-001"

        val firstOpen = Room.databaseBuilder(context, LocalDatabase::class.java, databaseName).build()
        try {
            val repository = EncounterRepository(firstOpen, cipher) { 1_765_000_000_000L }
            repository.capture(
                EncounterDraft(
                    id = encounterId,
                    workflowType = "home_visit",
                    facilityCode = "SYNTH-FAC",
                    capturedAtEpochMs = 1_765_000_000_000L,
                    syntheticPayload = payload,
                )
            )
            val stored = firstOpen.encounterDao().encounter(encounterId)
            assertNotNull(stored)
            assertNotEquals(payload, stored!!.encryptedPayload.toString(Charsets.UTF_8))
            val outboxBeforeClose = firstOpen.encounterDao().pendingOutbox()
            assertEquals(1, outboxBeforeClose.size)
        } finally {
            firstOpen.close()
        }

        val secondOpen = Room.databaseBuilder(context, LocalDatabase::class.java, databaseName).build()
        try {
            val restored = secondOpen.encounterDao().encounter(encounterId)
            assertNotNull(restored)
            assertEquals(payload, cipher.decrypt(restored!!.encryptedPayload))
            val outboxAfterReopen = secondOpen.encounterDao().pendingOutbox()
            assertEquals(1, outboxAfterReopen.size)
            assertEquals(encounterId, outboxAfterReopen.single().encounterId)
            assertEquals("PENDING", restored.state)
            assertNotEquals("", outboxAfterReopen.single().idempotencyKey)
        } finally {
            secondOpen.close()
            context.deleteDatabase(databaseName)
        }
    }
    @Test
    fun workManagerSyncsEncryptedOutboxToProject42AndVerifiesServerReceipt() = runBlocking {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val databaseName = "project36.db"
        context.deleteDatabase(databaseName)
        val token = "project36-instrumentation-token"
        val encounterId = "synthetic-live-sync-002"
        val payload = """{"visitType":"synthetic_sync_test","synthetic":true}"""
        val database = Room.databaseBuilder(context, LocalDatabase::class.java, databaseName).build()
        try {
            SyncTokenStore(context).save(token)
            EncounterRepository(database, PayloadCipher()).capture(
                EncounterDraft(
                    id = encounterId,
                    workflowType = "home_visit",
                    facilityCode = "SYNTH-FAC",
                    capturedAtEpochMs = 1_765_000_000_001L,
                    syntheticPayload = payload,
                )
            )
            SyncWorker.enqueue(context)

            var state: String? = null
            var attempts = 0
            while (state != "SYNCED" && attempts < 120) {
                state = database.encounterDao().encounter(encounterId)?.state
                if (state != "SYNCED") delay(500)
                attempts += 1
            }
            assertEquals("SYNCED", state)
            assertEquals(0, database.encounterDao().pendingOutbox().size)

            val connection = (URL(
                BuildConfig.SYNC_BASE_URL.trimEnd('/') +
                    "/v1/sync/encounters/" + encounterId + "/version"
            ).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 5000
                readTimeout = 5000
                setRequestProperty("Authorization", "Bearer $token")
            }
            try {
                assertEquals(200, connection.responseCode)
                val receipt = JSONObject(connection.inputStream.bufferedReader().use { it.readText() })
                assertEquals(encounterId, receipt.getString("record_id"))
                assertEquals(1, receipt.getInt("version"))
            } finally {
                connection.disconnect()
            }
        } finally {
            database.close()
            SyncTokenStore(context).clear()
            context.deleteDatabase(databaseName)
        }
    }
}
