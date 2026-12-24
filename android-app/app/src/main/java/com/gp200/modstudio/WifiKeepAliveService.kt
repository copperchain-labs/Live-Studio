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
 * Lightweight Foreground Service + WifiLock/WakeLock that keeps either:
 *  - Wi-Fi link to desktop Live Studio alive in background, and/or
 *  - USB-C OTG GP-200 firmware flash session protected from OS process kills.
 * Tracks Wi-Fi and Flash modes independently so starting/stopping a flash never
 * breaks Wi-Fi keepalive or causes ForegroundServiceDidNotStartInTimeException.
 */
class WifiKeepAliveService : Service() {

    private var wifiLock: WifiManager.WifiLock? = null
    private var wakeLock: PowerManager.WakeLock? = null
    private var heartbeatExec: ScheduledExecutorService? = null

    @Volatile private var baseUrl: String = ""
    @Volatile private var pin: String = ""
    @Volatile private var wifiActive: Boolean = false
    @Volatile private var flashActive: Boolean = false

    companion object {
        private const val CHANNEL_ID = "livestudio_wifi_keepalive"
        private const val NOTIF_ID = 4201
        private const val EXTRA_BASE_URL = "baseUrl"
        private const val EXTRA_PIN = "pin"
        private const val ACTION_WIFI_START = "com.gp200.modstudio.START_WIFI_KEEPALIVE"
        private const val ACTION_WIFI_STOP = "com.gp200.modstudio.STOP_WIFI_KEEPALIVE"
        private const val ACTION_FLASH_START = "com.gp200.modstudio.START_FLASH_KEEPALIVE"
        private const val ACTION_FLASH_STOP = "com.gp200.modstudio.STOP_FLASH_KEEPALIVE"

        fun start(context: Context, baseUrl: String, pin: String) {
            val clean = baseUrl.trim().trimEnd('/')
            if (clean.isEmpty()) return
            try {
                val i = Intent(context, WifiKeepAliveService::class.java).apply {
                    action = ACTION_WIFI_START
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
                val i = Intent(context, WifiKeepAliveService::class.java).apply {
                    action = ACTION_WIFI_STOP
                }
                context.startService(i)
            } catch (_: Exception) {
                try { context.stopService(Intent(context, WifiKeepAliveService::class.java)) } catch (_: Exception) {}
            }
        }

        fun startForFlash(context: Context) {
            try {
                val i = Intent(context, WifiKeepAliveService::class.java).apply {
                    action = ACTION_FLASH_START
                }
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    context.startForegroundService(i)
                } else {
                    context.startService(i)
                }
            } catch (_: Exception) {}
        }

        fun stopForFlash(context: Context) {
            try {
                val i = Intent(context, WifiKeepAliveService::class.java).apply {
                    action = ACTION_FLASH_STOP
                }
                context.startService(i)
            } catch (_: Exception) {}
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun promoteForeground(isFlash: Boolean): Boolean {
        return try {
            ensureChannel()
            val notif = buildNotification(isFlash, baseUrl)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                startForeground(NOTIF_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
            } else {
                startForeground(NOTIF_ID, notif)
            }
            true
        } catch (_: Exception) {
            false
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val act = intent?.action ?: ACTION_WIFI_START
        when (act) {
            ACTION_FLASH_START -> {
                flashActive = true
                if (!promoteForeground(isFlash = true)) {
                    flashActive = false
                    stopSelf()
                    return START_NOT_STICKY
                }
                stopHeartbeat()
                acquireLocks(needWifi = wifiActive)
                return START_NOT_STICKY
            }
            ACTION_FLASH_STOP -> {
                flashActive = false
                if (wifiActive && baseUrl.isNotEmpty()) {
                    promoteForeground(isFlash = false)
                    acquireLocks(needWifi = true)
                    startHeartbeat()
                    return START_REDELIVER_INTENT
                }
                stopSelf()
                return START_NOT_STICKY
            }
            ACTION_WIFI_STOP -> {
                wifiActive = false
                stopHeartbeat()
                if (flashActive) {
                    promoteForeground(isFlash = true)
                    return START_NOT_STICKY
                }
                stopSelf()
                return START_NOT_STICKY
            }
            else -> {
                val urlArg = intent?.getStringExtra(EXTRA_BASE_URL)?.trim()?.trimEnd('/') ?: ""
                if (urlArg.isEmpty()) {
                    // Must still call startForeground before stopSelf if started via startForegroundService on API 26+
                    if (!flashActive) {
                        promoteForeground(isFlash = false)
                        stopSelf()
                    }
                    return START_NOT_STICKY
                }
                baseUrl = urlArg
                pin = intent?.getStringExtra(EXTRA_PIN) ?: ""
                wifiActive = true
                if (!promoteForeground(isFlash = flashActive)) {
                    wifiActive = false
                    stopSelf()
                    return START_NOT_STICKY
                }
                acquireLocks(needWifi = true)
                if (!flashActive) startHeartbeat()
                return START_REDELIVER_INTENT
            }
        }
    }

    private fun ensureChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if (nm.getNotificationChannel(CHANNEL_ID) == null) {
                val ch = NotificationChannel(
                    CHANNEL_ID,
                    "Live Studio en segundo plano",
                    NotificationManager.IMPORTANCE_LOW
                ).apply {
                    description = "Mantiene activa la conexión Wi-Fi y protege actualizaciones USB-C de la GP-200."
                    setShowBadge(false)
                }
                nm.createNotificationChannel(ch)
            }
        }
    }

    private fun buildNotification(isFlash: Boolean, url: String): Notification {
        val openIntent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP
        }
        val piFlags = PendingIntent.FLAG_UPDATE_CURRENT or
            (if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) PendingIntent.FLAG_IMMUTABLE else 0)
        val openPi = PendingIntent.getActivity(this, 0, openIntent, piFlags)

        val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }
        val title = if (isFlash) "Live Studio · Actualizando GP-200" else "Live Studio · Wi-Fi conectado"
        val hostLabel = url.removePrefix("http://").removePrefix("https://")
        val text = if (isFlash) {
            "Grabando firmware por USB-C OTG · No desconectes el cable"
        } else if (hostLabel.isNotEmpty()) {
            "Enlace activo en segundo plano ($hostLabel)"
        } else {
            "Servicio activo en segundo plano"
        }
        return builder
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle(title)
            .setContentText(text)
            .setOngoing(true)
            .setContentIntent(openPi)
            .build()
    }

    @Suppress("DEPRECATION")
    private fun acquireLocks(needWifi: Boolean) {
        if (needWifi) {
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
        }

        try {
            if (wakeLock == null) {
                val pm = applicationContext.getSystemService(Context.POWER_SERVICE) as? PowerManager
                wakeLock = pm?.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "LiveStudio:WifiHeartbeat")?.apply {
                    setReferenceCounted(false)
                }
            }
            if (wakeLock?.isHeld == false) wakeLock?.acquire(4 * 60 * 60 * 1000L)
        } catch (_: Exception) {}
    }

    private fun stopHeartbeat() {
        try { heartbeatExec?.shutdownNow() } catch (_: Exception) {}
        heartbeatExec = null
    }

    private fun startHeartbeat() {
        stopHeartbeat()
        val exec = Executors.newSingleThreadScheduledExecutor()
        heartbeatExec = exec
        exec.scheduleWithFixedDelay({
            val target = baseUrl
            if (target.isEmpty() || !wifiActive || flashActive) return@scheduleWithFixedDelay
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
        stopHeartbeat()
        try { if (wifiLock?.isHeld == true) wifiLock?.release() } catch (_: Exception) {}
        wifiLock = null
        try { if (wakeLock?.isHeld == true) wakeLock?.release() } catch (_: Exception) {}
        wakeLock = null
        super.onDestroy()
    }
}
