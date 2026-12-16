package org.bari.project36.data

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.runBlocking
import org.bari.project36.security.PayloadCipher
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
}
