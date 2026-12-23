package com.example.phonecamsender

import android.content.SharedPreferences
import android.os.Build
import android.os.SystemClock
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import androidx.camera.core.*
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.core.content.ContextCompat
import androidx.core.view.isVisible
import com.google.zxing.BinaryBitmap
import com.google.zxing.PlanarYUVLuminanceSource
import com.google.zxing.common.HybridBinarizer
import com.google.zxing.qrcode.QRCodeReader
import okhttp3.*
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.IOException
import java.util.concurrent.Executors

class PairPanel(private val activity: AppCompatActivity, private val prefs: SharedPreferences,
                private val paired: () -> Unit) {
    private val address = activity.findViewById<EditText>(R.id.address)
    private val code = activity.findViewById<EditText>(R.id.code)
    private val name = activity.findViewById<EditText>(R.id.deviceName)
    private val hint = activity.findViewById<TextView>(R.id.pairHint)
    private val scanner = activity.findViewById<PreviewView>(R.id.scanner)
    private val scan = activity.findViewById<Button>(R.id.scan)
    private val client = UploadHttp.client()
    private var current: Call? = null
    private val worker = Executors.newSingleThreadExecutor()
    private var ticket = 0
    private var stopScan: (() -> Unit)? = null
    private var lastRead = 0L
    val scanning get() = scanner.isVisible
    val busy get() = current != null

    fun open() {
        address.setText(prefs.getString("baseUrl", null) ?: prefs.getString("serverInput", ""))
        name.setText(prefs.getString("deviceName", Build.MODEL))
        code.text.clear()
        hint.text = "Check the address before pairing. Use a trusted LAN or HTTPS."
    }

    fun close() {
        current?.cancel()
        current = null
        editable(true)
        endScan()
    }

    fun destroy() { close(); worker.shutdown() }

    fun endScan() {
        ticket++
        stopScan?.invoke()
        stopScan = null
        scanner.isVisible = false
        scan.text = "Scan QR code"
    }

    fun beginScan() {
        if (scanning || busy) return
        scanner.isVisible = true
        scan.text = "Cancel scan"
        val currentTicket = ++ticket
        val future = ProcessCameraProvider.getInstance(activity)
        future.addListener({
            if (ticket != currentTicket) return@addListener
            try {
                val cameras = future.get()
                val preview = Preview.Builder().build().apply { setSurfaceProvider(scanner.surfaceProvider) }
                val analysis = ImageAnalysis.Builder().setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST).build()
                val selector = if (cameras.hasCamera(CameraSelector.DEFAULT_BACK_CAMERA))
                    CameraSelector.DEFAULT_BACK_CAMERA else CameraSelector.DEFAULT_FRONT_CAMERA
                cameras.bindToLifecycle(activity, selector, preview, analysis)
                stopScan = { analysis.clearAnalyzer(); cameras.unbind(preview, analysis) }
                analysis.setAnalyzer(worker) { image ->
                    try {
                        val now = SystemClock.elapsedRealtime()
                        if (now - lastRead < 220) return@setAnalyzer
                        lastRead = now
                        val value = decode(image) ?: return@setAnalyzer
                        activity.runOnUiThread {
                            if (ticket != currentTicket) return@runOnUiThread
                            val body = runCatching { JSONObject(value) }.getOrNull()
                            val input = body?.optString("server").orEmpty()
                            val key = body?.optString("code").orEmpty()
                            if (body?.optInt("camflow") != 1 || input.length > 260 ||
                                NetworkDiscover.inputToBaseUrlOrNull(input) == null || !validCode(key)) {
                                hint.text = "Scan a code from Sentinel → Add CamFlow."
                            } else {
                                endScan()
                                address.setText(input)
                                code.setText(key)
                                hint.text = "Confirm this is your PC, then tap Pair with PC."
                            }
                        }
                    } finally { image.close() }
                }
            } catch (_: Exception) {
                endScan()
                hint.text = "Scanner unavailable · Enter the address and code manually."
            }
        }, ContextCompat.getMainExecutor(activity))
    }

    private fun decode(image: ImageProxy): String? = runCatching {
        val plane = image.planes.first()
        val buffer = plane.buffer.duplicate()
        val start = buffer.position()
        val width = image.width
        val height = image.height
        val bytes = ByteArray(width * height)
        for (y in 0 until height) {
            buffer.position(start + y * plane.rowStride)
            buffer.get(bytes, y * width, width)
        }
        val source = PlanarYUVLuminanceSource(bytes, width, height, 0, 0, width, height, false)
        QRCodeReader().decode(BinaryBitmap(HybridBinarizer(source))).text
    }.getOrNull()

    private fun editable(enabled: Boolean) {
        listOf(address, code, name, scan, activity.findViewById<Button>(R.id.ping)).forEach { it.isEnabled = enabled }
    }

    private fun validCode(input: String) = Regex("[A-Fa-f0-9]{8}").matches(input)

    fun connect(checkOnly: Boolean) {
        if (busy) return
        endScan()
        val server = NetworkDiscover.inputToBaseUrlOrNull(address.text.toString())
        val key = code.text.toString().trim().uppercase()
        val label = name.text.toString().trim()
        if (server == null) { address.error = "Enter a PC address and port"; return }
        if (!checkOnly && !validCode(key)) { code.error = "Enter the 8-character code"; return }
        if (!checkOnly && label.isEmpty()) { name.error = "Enter a device name"; return }
        val request = Request.Builder().header("X-Sentinel-Request", "1")
        if (checkOnly) request.url("$server/ping")
        else request.url("$server/api/devices/pair").post(
            JSONObject().put("name", label).put("code", key).toString().toRequestBody("application/json".toMediaType()))
        val pending = client.newCall(request.build())
        current = pending
        editable(false)
        hint.text = if (checkOnly) "Checking PC…" else "Pairing…"
        pending.enqueue(object : Callback {
            private fun done(status: Int, body: String) {
                activity.runOnUiThread {
                    if (pending !== current) return@runOnUiThread
                    current = null
                    editable(true)
                    hint.text = when {
                        status == 0 -> "Cannot reach PC · Check Wi-Fi, address and port."
                        checkOnly -> if (status == 200 && body.trim() == "OK") "PC reachable · Pairing still required." else "Check the PC address."
                        status == 401 -> "Invalid or expired code · Select Add CamFlow again."
                        status == 429 -> "Too many attempts · Wait a minute and retry."
                        status != 200 -> "Pairing failed · HTTP $status"
                        else -> try {
                            val result = JSONObject(body)
                            require(result.getBoolean("ok"))
                            val token = result.getString("device_token")
                            require(Regex("[A-Za-z0-9_-]{32,256}").matches(token))
                            DeviceCredentials.save(activity, server, token)
                            prefs.edit().putString("serverInput", address.text.toString().trim())
                                .putString("baseUrl", server).putString("deviceName", label)
                                .remove("lastUploadSuccess").apply()
                            code.text.clear()
                            paired()
                            "Paired"
                        } catch (_: Exception) { "Unable to save pairing · Check the server and retry." }
                    }
                }
            }
            override fun onFailure(call: Call, e: IOException) = done(0, "")
            override fun onResponse(call: Call, response: Response) {
                try { response.use { done(it.code, it.peekBody(4096).string()) } }
                catch (_: IOException) { done(0, "") }
            }
        })
    }
}
