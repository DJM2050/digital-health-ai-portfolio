package org.bari.project36.data
import org.junit.Assert.assertEquals
import org.junit.Test
class SyncDecisionTest {
 @Test fun acceptedBecomesSynced() = assertEquals(SyncState.SYNCED, SyncDecision.next(ServerDisposition.ACCEPTED))
 @Test fun duplicateReplayIsIdempotentlySynced() = assertEquals(SyncState.SYNCED, SyncDecision.next(ServerDisposition.DUPLICATE))
 @Test fun conflictIsNotSilentlyOverwritten() = assertEquals(SyncState.CONFLICT, SyncDecision.next(ServerDisposition.CONFLICT))
 @Test fun transientFailureRemainsPending() = assertEquals(SyncState.PENDING, SyncDecision.next(ServerDisposition.RETRYABLE_FAILURE))
}
