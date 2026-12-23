package com.example.phonecamsender

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.BatteryManager
import android.os.Handler
import android.os.Looper
import android.os.PowerManager
import android.os.SystemClock.elapsedRealtime
import android.widget.ImageView
import androidx.camera.core.ImageProxy
import okhttp3.*
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.IOException
import kotlin.random.Random

private data class Reply(val status: Int, val text: String, val delay: Long = 0) {
    val json by lazy { runCatching { JSONObject(text) }.getOrNull() }
    val code get() = json?.optString("code")
    val disabled get() = status == 503 && text.trim() == "ingest disabled"
}

/** Camera callbacks encode on one worker. The main thread owns session and network transitions. */
class StreamSession(
    private val context: Context,
    private val server: String,
    private val token: String,
    private val session: Long,
    private val startCamera: () -> Unit,
    private val finish: (String, String?) -> Unit
) {
    private val prefs = context.getSharedPreferences("phonecam", Context.MODE_PRIVATE)
    private val client = UploadHttp.client()
    private val main = Handler(Looper.getMainLooper())
    private val slots = UploadSlots(2)
    private val receipts = FrameReceipts()
    private val active = mutableSetOf<UploadTrace>()
    private var event = 0L
    private var sequence = 0L
    private var lastAttempt = 0L
    private var lastSaved = 0L
    private var started = false
    private var closed = false
    private var reporting = false
    private var dirty = false
    private var protocol: Boolean? = null
    val legacy get() = protocol == false
    private var registered = false
    private var nextProbe = 0L
    private var throttledUntil = 0L
    private var backoff = 0
    private var waitingSince: Long? = elapsedRealtime()
    private var problem: String? = null
    private var lastTrace: UploadTrace? = null
    private var failed = 0
    private var dropped = 0
    private var detail = ""
    private var encodeMs = 0L
    @Volatile private var sending = false
    @Volatile var settings = StreamSettings.load(prefs)
    @Volatile private var generation = 0
    @Volatile var preview: ImageView? = null
    @Volatile private var previewPending = false
    @Volatile private var frameAt = 0L
    private var previewAt = 0L
    var background = false
    var state = "Starting"
        private set
    val resolution = ResolutionStatus()
    val lastAck get() = receipts.lastSuccess
    val fps get() = receipts.fps(elapsedRealtime())
    val diagnostics get() = listOf(
        when (protocol) {
            true -> if (registered) "Protocol 1" else "Establishing session"
            false -> "Legacy PC · device status unavailable"
            null -> "Checking PC"
        }, detail, "Accepted ${receipts.accepted}   Failed $failed   Dropped $dropped",
        "Encode ${encodeMs} ms   In flight ${slots.count()}/2",
        lastTrace?.let { "Last completed\n" + it.summary() },
        active.lastOrNull()?.let { "In progress\n" + it.summary() }
    ).filterNotNull().filter { it.isNotBlank() }.joinToString("\n")

    private fun request(path: String) = Request.Builder().url(server + path).header("X-Sentinel-Request", "1")
    private fun authenticated(path: String) = request(path).header("Authorization", "Bearer $token")

    private fun enqueue(request: Request, complete: (Reply) -> Unit) {
        client.newCall(request).enqueue(object : Callback {
            private fun dispatch(result: Reply) { main.post { if (!closed) complete(result) } }
            override fun onFailure(call: Call, e: IOException) = dispatch(Reply(0, e.javaClass.simpleName))
            override fun onResponse(call: Call, response: Response) {
                val result = try {
                    response.use {
                        val delay = it.header("Retry-After")?.toLongOrNull()?.coerceIn(1, 300) ?: 0L
                        Reply(it.code, it.peekBody(16384).string(), delay * 1000)
                    }
                } catch (e: IOException) { Reply(0, e.javaClass.simpleName) }
                dispatch(result)
            }
        })
    }

    fun start() {
        main.post(object : Runnable {
            override fun run() {
                if (closed) return
                val now = elapsedRealtime()
                if (frameAt != 0L && now - frameAt > 20000) {
                    finish("No camera frames · Check camera access and restart", "camera")
                    return
                }
                if (waitingSince?.let { now - it >= 300000 } == true) {
                    finish("Stopped · No connection or Ingest for 5 minutes", "timeout")
                    return
                }
                if (sending && lastAck?.let { now - it > 5000 } == true) state = "Waiting for new frames"
                if (now >= nextProbe && !reporting) probe()
                main.postDelayed(this, 500)
            }
        })
    }

    fun changed() {
        if (closed) return
        if (reporting) dirty = true
        else if (protocol == true && registered && (sending || problem == "ingest_off")
            && elapsedRealtime() >= throttledUntil) probe()
    }

    fun networkAvailable() {
        if (!closed && !sending && !reporting && problem == "network") nextProbe = throttledUntil
    }

    private fun probe() {
        if (protocol == false) {
            resumeFrames()
            return
        }
        reporting = true
        val checking = protocol == null
        val call = if (checking) request("/api/version").build()
            else report(if (!registered) "starting" else if (sending) "active" else "waiting", problem)
        enqueue(call) { reply ->
            reporting = false
            if (reply.delay > 0) throttledUntil = elapsedRealtime() + reply.delay
            if (checking) {
                val data = reply.json?.optJSONObject("data")
                if (reply.status == 200 && data?.has("sentinel") == true) {
                    protocol = data.optInt("camflow_protocol") == 1
                    nextProbe = 0
                    probe()
                } else retry(reply)
            } else if (reply.status == 200 && reply.json?.opt("ingest_enabled") is Boolean) {
                registered = true
                detail = ""
                if (reply.json!!.getBoolean("ingest_enabled")) {
                    if (!sending) {
                        val recovered = problem != null
                        resumeFrames()
                        if (recovered) dirty = true
                    }
                    nextProbe = elapsedRealtime() + reply.json!!.optInt("interval_sec", 10).coerceIn(2, 30) * 1000L
                } else waitForIngest()
            } else if (!terminal(reply)) {
                if (reply.code == "session_required") {
                    registered = false
                    pause("Reconnecting", "server", 500)
                } else if (sending && registered) {
                    detail = "Status report delayed · HTTP ${reply.status}"
                    nextProbe = elapsedRealtime() + maxOf(5000, reply.delay)
                } else retry(reply)
            }
            if (dirty && reply.status == 200 && !closed) nextProbe = throttledUntil
            dirty = false
        }
    }

    private fun report(value: String, error: String?): Request {
        val power = context.getSystemService(PowerManager::class.java)
        val battery = context.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
        val level = battery?.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) ?: -1
        val scale = battery?.getIntExtra(BatteryManager.EXTRA_SCALE, -1) ?: -1
        val body = JSONObject().put("protocol", 1).put("session", session).put("seq", ++event)
            .put("app", BuildConfig.VERSION_NAME).put("state", value).put("error", error)
            .put("lens", settings.lens).put("interactive", power.isInteractive).put("background", background)
        if (scale > 0 && level in 0..scale) body.put("battery", 100 * level / scale)
        if (battery != null) body.put("charging", context.getSystemService(BatteryManager::class.java).isCharging)
        return authenticated("/api/camflow/status")
            .post(body.toString().toRequestBody("application/json".toMediaType())).build()
    }

    private fun resumeFrames() {
        sending = true
        problem = null
        state = "Starting"
        nextProbe = Long.MAX_VALUE
        if (!started) {
            started = true
            startCamera()
        }
    }

    private fun pause(label: String, error: String, delay: Long) {
        sending = false
        if (waitingSince == null) waitingSince = elapsedRealtime()
        state = label
        problem = error
        nextProbe = maxOf(throttledUntil, elapsedRealtime() + delay)
    }

    private fun waitForIngest() = pause("Waiting for Ingest · Enable Ingest on PC", "ingest_off",
        if (protocol == true) 5000 else 10000)

    fun retryNow() {
        if (!reporting && problem == "ingest_off") nextProbe = throttledUntil
    }

    private fun retry(reply: Reply) {
        if (reply.delay > 0) throttledUntil = elapsedRealtime() + reply.delay
        val delay = maxOf(reply.delay, minOf(15000, retryDelayMs(backoff++) + Random.nextLong(250)))
        detail = if (reply.status == 0) reply.text else "HTTP ${reply.status}"
        pause("Reconnecting · Check PC and network", if (reply.status == 0) "network" else "server", delay)
    }

    private fun terminal(reply: Reply): Boolean {
        when {
            reply.status == 401 && (reply.code == "pair_again" || reply.json?.optString("error")?.startsWith("device pairing required") == true) -> {
                DeviceCredentials.clearIfCurrent(context, server, token)
                finish("Pair again · Access revoked", null)
            }
            reply.status == 401 || reply.status == 403 -> finish("Check PC access · Pairing kept", "permission")
            reply.code == "session_ended" -> finish("Session ended · Start again", null)
            reply.status == 413 -> finish("Frame too large · Lower quality", "encoding")
            else -> return false
        }
        return true
    }

    fun resetFrames(): Int {
        preview?.setImageDrawable(null)
        frameAt = elapsedRealtime()
        generation = resolution.start(settings.resolution)
        return generation
    }

    fun analyze(image: ImageProxy, ticket: Int) {
        val current = generation
        try {
            if (ticket != current) return
            val crop = image.cropRect
            resolution.record(ticket, crop.width(), crop.height())
            val now = elapsedRealtime()
            frameAt = now
            val options = settings
            val target = preview
            if (target != null && !previewPending && now - previewAt >= 125) {
                previewPending = true
                previewAt = now
                val bitmap = runCatching { image.toBitmap() }.getOrNull()
                main.post {
                    previewPending = false
                    if (!closed && bitmap != null && target === preview && current == generation)
                        target.setImageBitmap(bitmap)
                }
            }
            if (!sending || now - lastAttempt < options.intervalMs) return
            lastAttempt = now
            val lease = slots.tryAcquire() ?: run { main.post { dropped++ }; return }
            val data = try { ImageUtil.yuvToJpeg(image, options.jpegQuality) }
            catch (_: Exception) {
                lease.close()
                main.post { if (!closed && current == generation) finish("Could not encode image", "encoding") }
                return
            }
            val elapsed = elapsedRealtime() - now
            main.post {
                if (closed || !sending || current != generation) lease.close()
                else {
                    encodeMs = elapsed
                    upload(data, lease, current)
                }
            }
        } finally { image.close() }
    }

    private fun upload(data: ByteArray, lease: UploadSlots.Lease, current: Int) {
        val trace = UploadTrace(data.size)
        val number = ++sequence
        val body = MultipartBody.Builder().setType(MultipartBody.FORM)
            .addFormDataPart("image", "frame.jpg", data.toRequestBody("image/jpeg".toMediaType())).build()
        val builder = authenticated("/upload").header("X-CamFlow-Upload-ID", trace.id)
            .tag(UploadTrace::class.java, trace).post(body)
        if (protocol == true) builder.header("X-CamFlow-Session", session.toString())
            .header("X-CamFlow-Frame", number.toString())
        active.add(trace)
        receipts.sent(elapsedRealtime())
        enqueue(builder.build()) { reply ->
            lease.close()
            active.remove(trace)
            if (current != generation) return@enqueue
            val ok = reply.status == 200 && reply.text.trim() == "OK"
            if (reply.code == "old_frame") { dropped++; return@enqueue }
            if (!ok) failed++
            if (!receipts.completed(number, ok, elapsedRealtime())) return@enqueue
            lastTrace = trace
            if (ok) {
                if (!sending) {
                    if (problem != "network" && problem != "server") return@enqueue
                    sending = true
                    problem = null
                    nextProbe = if (protocol == true) throttledUntil else Long.MAX_VALUE
                }
                backoff = 0
                waitingSince = null
                state = "Streaming"
                val now = System.currentTimeMillis()
                if (now - lastSaved >= 10000) {
                    lastSaved = now
                    prefs.edit().putLong("lastUploadSuccess", now).apply()
                }
            } else if (!terminal(reply)) {
                when {
                    reply.disabled -> waitForIngest()
                    reply.code == "session_required" -> {
                        registered = false
                        pause("Reconnecting", "server", 500)
                    }
                    else -> retry(reply)
                }
            }
        }
    }

    fun close(error: String?) {
        closed = true
        preview = null
        generation++
        sending = false
        slots.stopAccepting()
        client.dispatcher.cancelAll()
        resolution.stop()
        lastAck?.let {
            prefs.edit().putLong("lastUploadSuccess", System.currentTimeMillis() - (elapsedRealtime() - it)).apply()
        }
        if (protocol == true && event > 0) enqueue(report("stopped", error)) {}
    }
}
