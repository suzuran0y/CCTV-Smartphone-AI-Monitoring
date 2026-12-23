package com.example.phonecamsender

import android.content.SharedPreferences

data class StreamSettings(
    val resolution: String = "Medium",
    val rate: String = "Medium",
    val quality: String = "Medium",
    val front: Boolean = false
) {
    val intervalMs get() = when (rate) { "Low" -> 500L; "High" -> 120L; else -> 250L }
    val jpegQuality get() = when (quality) { "Low" -> 35; "High" -> 75; else -> 55 }
    val lens get() = if (front) "front" else "rear"
    val profile get() = if (resolution == rate && rate == quality) levels.indexOf(rate) else 3

    fun save(prefs: SharedPreferences) {
        prefs.edit().putString("resolutionLabel", resolution).putString("uploadRateLabel", rate)
            .putString("imageQualityLabel", quality).putBoolean("frontCamera", front).apply()
    }

    companion object {
        val levels = listOf("Low", "Medium", "High")
        val profiles = listOf("Battery saver", "Balanced", "High detail", "Custom")
        fun load(prefs: SharedPreferences): StreamSettings {
            fun value(key: String, fallback: String = "Medium") =
                prefs.getString(key, fallback)?.takeIf { it in levels } ?: fallback
            val legacy = prefs.contains("baseUrl") && !prefs.contains("profileInitialized")
            return StreamSettings(value("resolutionLabel"), value("uploadRateLabel", if (legacy) "High" else "Medium"),
                value("imageQualityLabel"), prefs.getBoolean("frontCamera", false))
        }
    }
}

/** Only a newer result may change the connection state. */
class FrameReceipts {
    private val times = ArrayDeque<Long>()
    private var latest = 0L
    private var firstAttempt: Long? = null
    var lastSuccess: Long? = null
        private set
    var accepted = 0
        private set

    fun sent(now: Long) { if (firstAttempt == null) firstAttempt = now }

    fun completed(sequence: Long, ok: Boolean, now: Long): Boolean {
        if (ok) {
            accepted++
            lastSuccess = now
            times.addLast(now)
            trim(now)
        }
        if (sequence <= latest) return false
        latest = sequence
        return true
    }

    private fun trim(now: Long) {
        while (times.isNotEmpty() && now - times.first() >= 10000) times.removeFirst()
    }

    fun fps(now: Long): Double {
        trim(now)
        return times.size * 1000.0 / (now - (firstAttempt ?: now)).coerceIn(1000L, 10000L)
    }
}

fun retryDelayMs(attempt: Int): Long = minOf(15000L, 1000L shl attempt.coerceIn(0, 4))
