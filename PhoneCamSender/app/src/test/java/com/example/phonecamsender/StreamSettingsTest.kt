package com.example.phonecamsender

import org.junit.Assert.*
import org.junit.Test

class StreamSettingsTest {
    @Test fun profilesAndLegacyCustom() {
        assertEquals(1, StreamSettings().profile)
        assertEquals(3, StreamSettings(rate = "High").profile)
        assertEquals(listOf(500L, 250L, 120L), StreamSettings.levels.map { StreamSettings(rate = it).intervalMs })
        assertEquals(listOf(35, 55, 75), StreamSettings.levels.map { StreamSettings(quality = it).jpegQuality })
        assertEquals("front", StreamSettings(front = true).lens)
    }

    @Test fun lateResultsAndRollingWindow() {
        val receipts = FrameReceipts()
        receipts.sent(0)
        assertTrue(receipts.completed(2, true, 100))
        assertFalse(receipts.completed(1, false, 200))
        assertEquals(1.0, receipts.fps(1000), 0.001)
        assertEquals(0.0, receipts.fps(10100), 0.001)
        assertEquals(1, receipts.accepted)
    }

    @Test fun boundedRetry() {
        assertEquals(listOf(1000L, 2000L, 4000L, 8000L, 15000L, 15000L), (0..5).map(::retryDelayMs))
    }
}
