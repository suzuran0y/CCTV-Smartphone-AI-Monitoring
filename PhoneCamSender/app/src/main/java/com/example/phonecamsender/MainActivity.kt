package com.example.phonecamsender

import android.Manifest
import android.content.*
import android.content.pm.PackageManager
import android.net.Uri
import android.os.*
import android.provider.Settings
import android.view.View
import android.widget.*
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowCompat
import androidx.core.view.isVisible
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.google.android.material.materialswitch.MaterialSwitch
import java.text.DateFormat
import java.util.Date
import java.util.Locale

class MainActivity : AppCompatActivity() {
    private val prefs by lazy { getSharedPreferences("phonecam", MODE_PRIVATE) }
    private val main = Handler(Looper.getMainLooper())
    private lateinit var options: SettingsPanel
    private lateinit var pair: PairPanel
    private lateinit var preview: ImageView
    private lateinit var mode: MaterialSwitch
    private var service: CameraService? = null
    private var bound = false
    private var visible = false
    private var hidden = false
    private var diagnostics = false
    private var page = R.id.home
    private var scanningPermission = false
    private var paired = false
    private var previous: StreamSession? = null
    private var pendingStart = false
    private val server get() = prefs.getString("baseUrl", "").orEmpty()
    private val connectionName get() = "${prefs.getString("deviceName", Build.MODEL)} · $server"
    private fun label(id: Int) = findViewById<TextView>(id)
    private fun click(id: Int, action: () -> Unit) = findViewById<View>(id).setOnClickListener { action(); render() }
    private fun granted(permission: String) = ContextCompat.checkSelfPermission(this, permission) == PackageManager.PERMISSION_GRANTED

    private val connection = object : ServiceConnection {
        override fun onServiceConnected(name: ComponentName, binder: IBinder) {
            if (!visible) return
            service = (binder as CameraService.LocalBinder).service
            if (prefs.getBoolean("backgroundMode", false) && !service!!.notificationsAvailable()) {
                service!!.background(false)
                toast("Notifications disabled · Foreground only")
            }
            if (pendingStart) begin()
            render()
        }
        override fun onServiceDisconnected(name: ComponentName) { service = null; render() }
    }

    private val cameraPermission = registerForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
        if (!ok) permissionHelp("Camera access is required to scan or stream. You can still enter a code manually.")
        else if (scanningPermission && page == R.id.pairing && visible) pair.beginScan()
        else if (!scanningPermission && page == R.id.home && visible) begin()
    }
    private val notifications = registerForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
        if (ok && visible) enableBackground()
        else permissionHelp("Allow CamFlow notifications to use Background mode and its Stop button.")
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.root)) { view, insets ->
            val safe = insets.getInsets(WindowInsetsCompat.Type.systemBars() or
                WindowInsetsCompat.Type.displayCutout() or WindowInsetsCompat.Type.ime())
            view.setPadding(safe.left, safe.top, safe.right, safe.bottom)
            insets
        }
        if (!prefs.contains("profileInitialized")) {
            StreamSettings.load(prefs).save(prefs)
            prefs.edit().putBoolean("profileInitialized", true).apply()
        }
        diagnostics = prefs.getBoolean("showDebug", false)
        options = SettingsPanel(this, prefs)
        pair = PairPanel(this, prefs) {
            paired = true
            service?.paired()
            show(R.id.home)
            toast("Paired with Sentinel")
        }
        preview = findViewById(R.id.preview)
        val card = findViewById<View>(R.id.cameraCard)
        val height = (resources.configuration.screenHeightDp * 0.34f).coerceIn(150f, 360f)
        card.layoutParams = card.layoutParams.apply { this.height = (height * resources.displayMetrics.density).toInt() }
        mode = findViewById(R.id.backgroundMode)
        click(R.id.backgroundMode) {
            if (mode.isChecked) {
                mode.isChecked = false
                MaterialAlertDialogBuilder(this).setTitle("Allow background capture?")
                    .setMessage("After you start the camera, it can keep sending images when you switch apps or turn the screen off. Stop from CamFlow or its notification. This choice is remembered.")
                    .setNegativeButton("Cancel", null).setPositiveButton("Allow") { _, _ ->
                        if (Build.VERSION.SDK_INT >= 33 && !granted(Manifest.permission.POST_NOTIFICATIONS))
                            notifications.launch(Manifest.permission.POST_NOTIFICATIONS)
                        else enableBackground()
                    }.show()
            } else service?.background(false)
        }
        click(R.id.primary) {
            when {
                page == R.id.pairing -> pair.connect(false)
                service?.session != null -> service?.stop()
                else -> requestCamera(false)
            }
        }
        click(R.id.settings) { if (page == R.id.home) show(R.id.options) else back() }
        click(R.id.hidePreview) { hidden = !hidden }
        click(R.id.switchCamera) {
            val values = StreamSettings.load(prefs)
            service?.configure(values.copy(front = !values.front))
        }
        click(R.id.diagnostics) {
            diagnostics = !diagnostics
            prefs.edit().putBoolean("showDebug", diagnostics).apply()
        }
        click(R.id.retry) { service?.session?.retryNow() }
        click(R.id.applyOptions) {
            if (service?.configure(options.values()) == true) toast("Capture settings applied")
            show(R.id.home)
        }
        click(R.id.changePC) {
            if (service?.session == null) show(R.id.pairing)
            else confirm("Stop the camera and pair with another PC?", "The current pairing stays available until a new one succeeds.") {
                service?.stop()
                show(R.id.pairing)
            }
        }
        click(R.id.forget) {
            confirm("Stop and forget this PC?", "This removes the credential from this phone. Use Revoke on the PC to remove the device there.") {
                service?.stop()
                DeviceCredentials.clear(this)
                prefs.edit().remove("baseUrl").remove("serverInput").remove("lastUploadSuccess").apply()
                paired = false
                show(R.id.pairing)
            }
        }
        click(R.id.scan) { if (pair.scanning) pair.endScan() else requestCamera(true) }
        click(R.id.ping) { pair.connect(true) }
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() = back()
        })
        paired = DeviceCredentials.tokenFor(this, server) != null
        val home = if (paired) R.id.home else R.id.pairing
        show(savedInstanceState?.getInt("page", home) ?: home)
    }

    private fun toast(message: String) = Toast.makeText(this, message, Toast.LENGTH_LONG).show()

    private fun confirm(title: String, explanation: String, action: () -> Unit) {
        MaterialAlertDialogBuilder(this).setTitle(title).setMessage(explanation)
            .setNegativeButton("Cancel", null).setPositiveButton("Continue") { _, _ -> action() }.show()
    }

    private fun permissionHelp(message: String) {
        MaterialAlertDialogBuilder(this).setTitle("Check permissions").setMessage(message)
            .setNegativeButton("Cancel", null).setPositiveButton("App settings") { _, _ ->
                startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
            }.show()
    }

    private fun requestCamera(scan: Boolean) {
        scanningPermission = scan
        if (!granted(Manifest.permission.CAMERA)) cameraPermission.launch(Manifest.permission.CAMERA)
        else if (scan) pair.beginScan() else begin()
    }

    private fun begin() {
        if (!visible || !paired) return
        pendingStart = service == null
        val key = DeviceCredentials.tokenFor(this, server)
        if (key == null) { paired = false; show(R.id.pairing); return }
        service?.start(server, key)
        render()
    }

    private fun enableBackground() {
        if (service?.background(true) != true) permissionHelp("Enable camera session notifications to use Background mode.")
        render()
    }

    private fun back() {
        when {
            page == R.id.pairing && pair.scanning -> pair.endScan()
            page != R.id.home && paired -> show(R.id.home)
            else -> finish()
        }
    }

    private fun show(id: Int) {
        if (page == R.id.pairing) pair.close()
        page = id
        listOf(R.id.home, R.id.options, R.id.pairing).forEach { findViewById<View>(it).isVisible = it == page }
        label(R.id.titleBar).text = if (page == R.id.options) "Settings" else "CamFlow"
        label(R.id.settings).isVisible = paired
        label(R.id.settings).text = if (page == R.id.home) "Settings" else "Back"
        if (id == R.id.pairing) pair.open()
        if (id == R.id.options) options.open(connectionName)
        findViewById<ScrollView>(R.id.scroll).scrollTo(0, 0)
        WindowCompat.getInsetsController(window, window.decorView).hide(WindowInsetsCompat.Type.ime())
        render()
    }

    private fun render() {
        val camera = service
        val stream = camera?.session
        if (previous !== stream) {
            hidden = false
            previous = stream
            if (stream == null && paired && DeviceCredentials.tokenFor(this, server) == null) {
                paired = false
                toast("Access revoked · Pair again")
                show(R.id.pairing)
                return
            }
        }
        val active = stream != null
        val showPreview = visible && active && page == R.id.home && !hidden
        camera?.attach(if (showPreview) preview else null, preview.display?.rotation ?: 0)
        if (!showPreview && preview.drawable != null) preview.setImageDrawable(null)
        label(R.id.primary).apply {
            isVisible = page != R.id.options || active
            isEnabled = if (page == R.id.pairing) !pair.busy && !pair.scanning else camera != null
            text = when {
                page == R.id.pairing -> "Pair with PC"
                active -> "Stop camera"
                else -> "Start camera"
            }
            backgroundTintList = android.content.res.ColorStateList.valueOf(
                com.google.android.material.color.MaterialColors.getColor(this,
                    if (active) com.google.android.material.R.attr.colorError else com.google.android.material.R.attr.colorPrimary))
        }
        if (page != R.id.home) return
        val values = stream?.settings ?: StreamSettings.load(prefs)
        val lens = if (values.front) "Front" else "Rear"
        val profile = StreamSettings.profiles[values.profile]
        label(R.id.connection).text = connectionName
        label(R.id.state).text = stream?.state ?: camera?.message ?: "Ready"
        label(R.id.warning).apply {
            text = camera?.warning?.takeIf { it.isNotBlank() }
                ?: if (stream?.legacy == true) "Legacy PC · Phone status unavailable" else ""
            isVisible = text.isNotEmpty()
        }
        label(R.id.retry).isVisible = stream?.state?.startsWith("Waiting for Ingest") == true
        label(R.id.hidePreview).apply { isEnabled = active; text = if (hidden) "Show preview" else "Hide preview" }
        label(R.id.switchCamera).isEnabled = camera != null
        label(R.id.placeholder).apply {
            isVisible = !showPreview || stream?.state?.startsWith("Waiting for Ingest") == true && stream.lastAck == null
            text = when {
                !active -> "$lens camera\nTap Start camera to begin"
                hidden -> "Preview hidden\nCamera session active"
                else -> "Waiting for Ingest"
            }
        }
        val summary = stream?.resolution?.summary(values.resolution)
        val last = prefs.getLong("lastUploadSuccess", 0)
        val recent = stream?.lastAck?.let { "Last upload ${(SystemClock.elapsedRealtime() - it) / 1000}s ago" }
            ?: if (last == 0L) "No confirmed uploads yet" else "Last upload " + DateFormat.getDateTimeInstance(
                DateFormat.SHORT, DateFormat.SHORT).format(Date(last))
        val measured = if (stream != null) " · ${summary?.substringAfter("Frame size: ")} · ${String.format(Locale.US, "%.1f", stream.fps)} fps" else ""
        label(R.id.metrics).text = "$lens · $profile$measured\n$recent"
        mode.isChecked = prefs.getBoolean("backgroundMode", false)
        mode.isEnabled = camera != null
        label(R.id.backgroundHint).text = if (mode.isChecked) "Keeps sending when you switch apps or lock the screen. Stop here or from the notification."
            else "Leaving CamFlow or locking the screen stops the camera."
        label(R.id.diagnostics).text = if (diagnostics) "Hide diagnostics" else "Show diagnostics"
        label(R.id.debug).apply {
            isVisible = diagnostics
            if (diagnostics) text = "CamFlow ${BuildConfig.VERSION_NAME} · Build ${BuildConfig.VERSION_CODE}\n" +
                (summary ?: "Resolution preference: ${values.resolution}") +
                "\nInterval ${values.intervalMs} ms · JPEG ${values.jpegQuality}\n" + stream?.diagnostics.orEmpty()
        }
    }

    private val tick = object : Runnable {
        override fun run() { render(); main.postDelayed(this, 500) }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        outState.putInt("page", page)
        super.onSaveInstanceState(outState)
    }

    override fun onStart() {
        super.onStart()
        visible = true
        bound = bindService(Intent(this, CameraService::class.java), connection, BIND_AUTO_CREATE)
        main.post(tick)
    }

    override fun onStop() {
        visible = false
        pendingStart = false
        main.removeCallbacks(tick)
        pair.endScan()
        service?.let {
            it.attach(null)
            if (!isChangingConfigurations && it.session?.background == false) it.stop()
        }
        hidden = false
        service = null
        if (bound) unbindService(connection)
        bound = false
        super.onStop()
    }

    override fun onDestroy() {
        pair.destroy()
        super.onDestroy()
    }
}
