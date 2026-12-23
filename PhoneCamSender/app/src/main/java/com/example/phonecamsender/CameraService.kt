package com.example.phonecamsender

import android.app.*
import android.content.*
import android.content.pm.ServiceInfo
import android.net.ConnectivityManager
import android.net.Network
import android.os.*
import android.util.Size
import android.view.Surface
import android.widget.ImageView
import androidx.camera.core.*
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.LifecycleRegistry
import java.util.concurrent.Executors

/** One local service owns both capture modes. Only the visible activity may start a session. */
class CameraService : Service(), LifecycleOwner {
    private val registry = LifecycleRegistry(this)
    override val lifecycle: Lifecycle get() = registry
    private val prefs by lazy { getSharedPreferences("phonecam", MODE_PRIVATE) }
    private val executor = Executors.newSingleThreadExecutor()
    private val main = Handler(Looper.getMainLooper())
    private val guard = CameraStartGuard()
    private var provider: ProcessCameraProvider? = null
    private var analysis: ImageAnalysis? = null
    private var camera: Camera? = null
    private var rotation = Surface.ROTATION_0
    private var promoted = false
    private var watching = false
    var session: StreamSession? = null
        private set
    var message = "Ready"
        private set
    var warning = ""
        private set
    inner class LocalBinder : Binder() { val service get() = this@CameraService }
    override fun onBind(intent: Intent) = LocalBinder()

    private val screen = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (intent.action == Intent.ACTION_SCREEN_OFF && session?.background == false) stop()
            else session?.changed()
        }
    }

    private val network = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) { main.post { session?.networkAvailable() } }
    }

    override fun onCreate() {
        super.onCreate()
        registry.currentState = Lifecycle.State.CREATED
        getSystemService(NotificationManager::class.java).createNotificationChannel(
            NotificationChannel(CHANNEL, "Camera session", NotificationManager.IMPORTANCE_LOW))
        ContextCompat.registerReceiver(this, screen, IntentFilter(Intent.ACTION_SCREEN_OFF).apply {
            addAction(Intent.ACTION_SCREEN_ON)
        }, ContextCompat.RECEIVER_NOT_EXPORTED)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == STOP) stop()
        if (session == null) stopSelf(startId)
        return START_NOT_STICKY
    }

    private fun promote() {
        val flags = PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        val open = PendingIntent.getActivity(this, 1, Intent(this, MainActivity::class.java)
            .addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP), flags)
        val stop = PendingIntent.getService(this, 2, Intent(this, CameraService::class.java).setAction(STOP), flags)
        val notification = NotificationCompat.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_camera).setContentTitle("CamFlow · Camera session")
            .setContentText("Background mode is on. Tap to return to CamFlow.")
            .setContentIntent(open).setOngoing(true).setOnlyAlertOnce(true)
            .setForegroundServiceBehavior(NotificationCompat.FOREGROUND_SERVICE_IMMEDIATE)
            .addAction(R.drawable.ic_camera, "Stop", stop).build()
        if (Build.VERSION.SDK_INT >= 29) startForeground(12, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA)
        else startForeground(12, notification)
        promoted = true
    }

    fun notificationsAvailable(): Boolean {
        val manager = getSystemService(NotificationManager::class.java)
        return manager.areNotificationsEnabled() &&
            manager.getNotificationChannel(CHANNEL)?.importance != NotificationManager.IMPORTANCE_NONE
    }

    fun background(enable: Boolean): Boolean {
        if (enable && !notificationsAvailable()) return false
        if (enable && session != null && !promoted) {
            try { promote() } catch (_: RuntimeException) { return false }
        }
        if (!enable && promoted) demote()
        prefs.edit().putBoolean("backgroundMode", enable).apply()
        session?.let { it.background = enable; it.changed() }
        return true
    }

    private fun demote() {
        stopForeground(STOP_FOREGROUND_REMOVE)
        promoted = false
    }

    fun paired() {
        message = "Ready"
        warning = ""
    }

    fun start(server: String, token: String) {
        if (session != null) return
        warning = ""
        // Persist once before starting so an old stop or upload cannot replace a newer session.
        val id = maxOf(System.currentTimeMillis(), prefs.getLong("sessionId", 0) + 1)
        if (!prefs.edit().putLong("sessionId", id).commit()) {
            message = "Cannot save session · Check storage"
            return
        }
        val stream = StreamSession(applicationContext, server, token, id, ::openCamera, ::stop)
        session = stream
        try {
            startService(Intent(this, CameraService::class.java))
            if (prefs.getBoolean("backgroundMode", false) && !background(true)) {
                background(false)
                warning = "Background mode unavailable · Foreground only"
            }
            registry.currentState = Lifecycle.State.STARTED
            getSystemService(ConnectivityManager::class.java).registerDefaultNetworkCallback(network)
            watching = true
            stream.start()
        } catch (_: RuntimeException) { stop("Cannot start · Check permissions", "permission") }
    }

    private fun openCamera() {
        val ticket = guard.begin() ?: return
        val future = ProcessCameraProvider.getInstance(this)
        future.addListener({
            if (!guard.isCurrent(ticket)) return@addListener
            try {
                provider = future.get()
                val options = session!!.settings
                val chosen = if (provider!!.hasCamera(selector(options.front))) options
                    else options.copy(front = !options.front)
                bindCamera(chosen)
                guard.complete(ticket, true)
            } catch (_: Exception) { stop("Camera unavailable · Close other camera apps", "camera") }
        }, ContextCompat.getMainExecutor(this))
    }

    private fun selector(front: Boolean) =
        if (front) CameraSelector.DEFAULT_FRONT_CAMERA else CameraSelector.DEFAULT_BACK_CAMERA

    fun configure(options: StreamSettings): Boolean {
        val stream = session
        val old = stream?.settings ?: StreamSettings.load(prefs)
        warning = ""
        if (provider != null && stream != null && (old.front != options.front || old.resolution != options.resolution)) {
            try {
                if (!provider!!.hasCamera(selector(options.front))) {
                    warning = "That camera is unavailable · Using ${old.lens}"
                    return false
                }
                bindCamera(options)
            } catch (_: Exception) {
                try { bindCamera(old); warning = "Change failed · Previous settings restored" }
                catch (_: Exception) { stop("Camera unavailable · Start again", "camera") }
                return false
            }
        } else {
            stream?.settings = options
            options.save(prefs)
        }
        return true
    }

    @Suppress("DEPRECATION")
    private fun bindCamera(options: StreamSettings) {
        val stream = session ?: return
        val cameras = provider ?: return
        releaseCamera()
        val size = when (options.resolution) {
            "Low" -> Size(320, 240)
            "High" -> Size(1280, 960)
            else -> Size(640, 480)
        }
        val frames = ImageAnalysis.Builder().setTargetResolution(size).setTargetRotation(rotation)
            .setOutputImageRotationEnabled(true)
            .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST).build()
        val device = cameras.bindToLifecycle(this, selector(options.front), frames)
        analysis = frames
        camera = device
        stream.settings = options
        options.save(prefs)
        val ticket = stream.resetFrames()
        frames.setAnalyzer(executor) { image -> stream.analyze(image, ticket) }
        device.cameraInfo.cameraState.observe(this) { state ->
            if (camera === device && state.error != null) {
                main.post { if (camera === device) stop("Camera unavailable · Check access", "camera") }
            }
        }
        stream.changed()
    }

    /** The activity samples the analysis stream. No second camera surface survives a screen change. */
    fun attach(value: ImageView?, target: Int = rotation) {
        if (rotation != target) {
            rotation = target
            analysis?.targetRotation = target
        }
        session?.preview = value
    }

    private fun releaseCamera() {
        camera?.cameraInfo?.cameraState?.removeObservers(this)
        camera = null
        analysis?.clearAnalyzer()
        analysis?.let { provider?.unbind(it) }
        analysis = null
    }

    fun stop(label: String = "Ready", error: String? = null) {
        guard.stop()
        message = label
        warning = ""
        val previous = session
        session = null
        previous?.close(error)
        releaseCamera()
        provider = null
        if (watching) getSystemService(ConnectivityManager::class.java).unregisterNetworkCallback(network)
        watching = false
        registry.currentState = Lifecycle.State.CREATED
        if (promoted) demote()
        stopSelf()
    }

    override fun onTaskRemoved(rootIntent: Intent?) {
        if (session?.background != true) stop()
        super.onTaskRemoved(rootIntent)
    }

    override fun onDestroy() {
        if (session != null) stop()
        unregisterReceiver(screen)
        registry.currentState = Lifecycle.State.DESTROYED
        executor.shutdown()
        super.onDestroy()
    }

    companion object {
        const val CHANNEL = "camflow_camera"
        private const val STOP = "com.example.phonecamsender.STOP"
    }
}
