package com.gp200.modstudio

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.wifi.WifiManager
import android.os.Build
import android.os.IBinder
import android.os.PowerManager
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors
import java.util.concurrent.ScheduledExecutorService
import java.util.concurrent.TimeUnit

/**
 * Lightweight Foreground Service + WifiLock that keeps the Wi-Fi link to the
 * desktop Live Studio server alive while the app is in the background or screen is off.
 */
class WifiKeepAliveService : Service() {

    private var wifiLock: WifiManager.WifiLock? = null
    private var wakeLock: PowerManager.WakeLock? = null
    private var heartbeatExec: ScheduledExecutorService? = null

    @Volatile private var baseUrl: String = ""
    @Volatile private var pin: String = ""

    companion object {
        private const val CHANNEL_ID = "livestudio_wifi_keepalive"
        private const val NOTIF_ID = 4201
        private const val EXTRA_BASE_URL = "baseUrl"
        private const val EXTRA_PIN = "pin"
        private const val EXTRA_FLASH_MODE = "flashMode"
        private const val ACTION_STOP = "com.gp200.modstudio.STOP_WIFI_KEEPALIVE"

        fun startForFlash(context: Context) {
            try {
                val i = Intent(context, WifiKeepAliveService::class.java).apply {
                    putExtra(EXTRA_FLASH_MODE, true)
                    putExtra(EXTRA_BASE_URL, "usb-flash")
                }
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    context.startForegroundService(i)
                } else {
                    context.startService(i)
                }
            } catch (_: Exception) {}
        }

        fun stopForFlash(context: Context) {
            stop(context)
        }

        fun start(context: Context, baseUrl: String, pin: String) {
            val clean = baseUrl.trim().trimEnd('/')
            if (clean.isEmpty()) return
            try {
                val i = Intent(context, WifiKeepAliveService::class.java).apply {
                    putExtra(EXTRA_BASE_URL, clean)
                    putExtra(EXTRA_PIN, pin)
                }
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    context.startForegroundService(i)
                } else {
                    context.startService(i)
                }
            } catch (_: Exception) {}
        }

        fun stop(context: Context) {
            try {
                context.stopService(Intent(context, WifiKeepAliveService::class.java))
            } catch (_: Exception) {}
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopSelf()
            return START_NOT_STICKY
        }
        val isFlashMode = intent?.getBooleanExtra(EXTRA_FLASH_MODE, false) == true
        val urlArg = intent?.getStringExtra(EXTRA_BASE_URL)?.trim()?.trimEnd('/') ?: ""
        if (!isFlashMode && urlArg.isEmpty()) {
            stopSelf()
            return START_NOT_STICKY
        }
        baseUrl = urlArg
        pin = intent?.getStringExtra(EXTRA_PIN) ?: ""

        try {
            ensureChannel()
            val notif = buildNotification(if (isFlashMode) "Actualizando firmware GP-200 · No desconectes USB-C" else baseUrl)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                startForeground(NOTIF_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
            } else {
                startForeground(NOTIF_ID, notif)
            }
        } catch (_: Exception) {
            stopSelf()
            return START_NOT_STICKY
        }

        acquireLocks()
        if (!isFlashMode) startHeartbeat()
        return START_REDELIVER_INTENT
    }

    private fun ensureChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if (nm.getNotificationChannel(CHANNEL_ID) == null) {
                val ch = NotificationChannel(
                    CHANNEL_ID,
                    "Conexión Wi-Fi Live Studio",
                    NotificationManager.IMPORTANCE_LOW
                ).apply {
                    description = "Mantiene activa la conexión Wi-Fi con Live Studio PC en segundo plano."
                    setShowBadge(false)
                }
                nm.createNotificationChannel(ch)
            }
        }
    }

    private fun buildNotification(url: String): Notification {
        val openIntent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP
        }
        val piFlags = PendingIntent.FLAG_UPDATE_CURRENT or
            (if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) PendingIntent.FLAG_IMMUTABLE else 0)
        val openPi = PendingIntent.getActivity(this, 0, openIntent, piFlags)

        val hostLabel = url.removePrefix("http://").removePrefix("https://")
        val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }
        return builder
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle("Live Studio · Wi-Fi conectado")
            .setContentText("Enlace activo en segundo plano ($hostLabel)")
            .setOngoing(true)
            .setContentIntent(openPi)
            .build()
    }

    @Suppress("DEPRECATION")
    private fun acquireLocks() {
        try {
            if (wifiLock == null) {
                val wm = applicationContext.getSystemService(Context.WIFI_SERVICE) as? WifiManager
                val mode = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    WifiManager.WIFI_MODE_FULL_LOW_LATENCY
                } else {
                    WifiManager.WIFI_MODE_FULL_HIGH_PERF
                }
                wifiLock = wm?.createWifiLock(mode, "LiveStudio:WifiKeepAlive")?.apply {
                    setReferenceCounted(false)
                }
            }
            if (wifiLock?.isHeld == false) wifiLock?.acquire()
        } catch (_: Exception) {}

        try {
            if (wakeLock == null) {
                val pm = applicationContext.getSystemService(Context.POWER_SERVICE) as? PowerManager
                wakeLock = pm?.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "LiveStudio:WifiHeartbeat")?.apply {
                    setReferenceCounted(false)
                }
            }
            if (wakeLock?.isHeld == false) wakeLock?.acquire(4 * 60 * 60 * 1000L) // up to 4h gig session
        } catch (_: Exception) {}
    }

    private fun startHeartbeat() {
        heartbeatExec?.shutdownNow()
        val exec = Executors.newSingleThreadScheduledExecutor()
        heartbeatExec = exec
        exec.scheduleWithFixedDelay({
            val target = baseUrl
            if (target.isEmpty()) return@scheduleWithFixedDelay
            var conn: HttpURLConnection? = null
            try {
                conn = (URL("$target/api/health").openConnection() as HttpURLConnection).apply {
                    requestMethod = "GET"
                    connectTimeout = 2500
                    readTimeout = 2500
                    if (pin.isNotEmpty()) setRequestProperty("X-GP200-Pin", pin)
                }
                val code = conn.responseCode
                (if (code in 200..299) conn.inputStream else conn.errorStream)?.use { it.readBytes() }
            } catch (_: Exception) {
            } finally {
                try { conn?.disconnect() } catch (_: Exception) {}
            }
        }, 8L, 10L, TimeUnit.SECONDS)
    }

    override fun onDestroy() {
        try { heartbeatExec?.shutdownNow() } catch (_: Exception) {}
        heartbeatExec = null
        try { if (wifiLock?.isHeld == true) wifiLock?.release() } catch (_: Exception) {}
        wifiLock = null
        try { if (wakeLock?.isHeld == true) wakeLock?.release() } catch (_: Exception) {}
        wakeLock = null
        super.onDestroy()
    }
}
