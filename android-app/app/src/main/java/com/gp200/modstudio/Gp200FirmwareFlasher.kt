package com.gp200.modstudio

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.hardware.usb.UsbConstants
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbDeviceConnection
import android.hardware.usb.UsbEndpoint
import android.hardware.usb.UsbInterface
import android.hardware.usb.UsbManager
import android.media.midi.MidiDevice
import android.media.midi.MidiDeviceInfo
import android.media.midi.MidiInputPort
import android.media.midi.MidiManager
import android.media.midi.MidiOutputPort
import android.media.midi.MidiReceiver
import android.os.BatteryManager
import android.os.Build
import android.os.Handler
import android.os.HandlerThread
import android.os.Looper
import android.os.PowerManager
import android.os.Process
import android.os.SystemClock
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import java.util.ArrayDeque
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicReference
import java.util.zip.ZipInputStream
import kotlin.math.ceil

/**
 * Native Android USB-C OTG Firmware Flasher for Valeton GP-200.
 *
 * Exact byte-for-byte port of the verified GP-200 sequential USB-MIDI SysEx
 * bootloader protocol (F0 7E 48 ... F7) against VID:PID 84EF:002B:
 *  - Validates FRMW magic, exact GP-200 product field (rejects LT/JR), additive
 *    payload checksum, and 4 non-overlapping sections before touching Flash.
 *  - Enforces battery >= 25% (or charging), WakeLock, KeepScreenOn, and
 *    Foreground Service during the entire transfer.
 *  - Waits for explicit 0x7F ACK on every single block and halts immediately on
 *    NAK (0x7E), global error (0x06), or timeout.
 */
class Gp200FirmwareFlasher(
    private val context: Context,
    private val usbMidi: Gp200UsbMidi,
    private val onKeepScreenOn: (Boolean) -> Unit,
    private val onStatePush: ((JSONObject) -> Unit)? = null
) {
    companion object {
        const val VALETON_VID = 0x84EF
        const val PID_NORMAL = 0x002A
        const val PID_BOOT = 0x002B
        private const val ACTION_USB_BOOT_PERM = "com.gp200.modstudio.USB_BOOT_PERMISSION"

        private val PREFIX = byteArrayOf(0xF0.toByte(), 0x7E, 0x48)
        private val PKT_IDENTITY_QUERY = byteArrayOf(0xF0.toByte(), 0x7E, 0x48, 0x01, 0xF7.toByte())
        private val PKT_ACK = byteArrayOf(0xF0.toByte(), 0x7E, 0x48, 0x03, 0x7F, 0xF7.toByte())
        private val PKT_SECTION_TERMINATOR = byteArrayOf(0xF0.toByte(), 0x7E, 0x48, 0x05, 0x7B, 0xF7.toByte())
        private val PKT_GLOBAL_ERROR = byteArrayOf(0xF0.toByte(), 0x7E, 0x48, 0x06, 0xF7.toByte())
        private val PKT_TERMINAL_QUERY = byteArrayOf(0xF0.toByte(), 0x7E, 0x48, 0x07, 0xF7.toByte())
        private val PKT_FINISH_REBOOT = byteArrayOf(0xF0.toByte(), 0x7E, 0x48, 0x09, 0xF7.toByte())

        private val PKT_ENTER_BOOT_1 = byteArrayOf(
            0xF0.toByte(), 0x21, 0x25, 0x7E, 0x47, 0x50, 0x2D, 0x32,
            0x12, 0x04, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02,
            0x00, 0x00, 0x00, 0x00, 0x00, 0xF7.toByte()
        )
        private val PKT_ENTER_BOOT_2 = byteArrayOf(
            0xF0.toByte(), 0x21, 0x25, 0x7E, 0x47, 0x50, 0x2D, 0x32,
            0x12, 0x12, 0x00, 0x20, 0x00, 0xF7.toByte()
        )

        private val WIRE_SECTIONS = listOf(
            Triple(0x00, 0, "Sección 1/4 · Aplicación principal (0x00)"),
            Triple(0x01, 2, "Sección 2/4 · Recursos / UI (0x01)"),
            Triple(0x02, 3, "Sección 3/4 · Datos auxiliares (0x02)"),
            Triple(0x10, 1, "Sección 4/4 · Banco DSP / Assets (0x10)")
        )

        private const val ANNOUNCEMENT_GAP_MS = 35L
        private const val ACTION_TIMEOUT_MS = 15_000L
        private const val MAX_FRMW_BYTES = 24 * 1024 * 1024
        private const val STOCK_182_SHA256 = "c368618773097b07c556c951eb10792f9d57be929323366648eb6e083d0d23af"
        private const val GOALTODAY_API_URL = "https://api.github.com/repos/Goaltoday/GP-200-FIRMWARE-MODS/contents"
        private const val VALETON_WPFD_URL = "https://www.valeton.net/wp-admin/admin-ajax.php?juwpfisadmin=false&action=wpfd&task=files.display&view=files&id=131"
        private const val HOSTED_FW_CATALOG_URL = "https://copperchain-labs.github.io/downloads/firmware/catalog.json"
        private const val GPFORGE_FALLBACK_URL = "https://copperchain-labs.github.io/downloads/firmware/GP200_GPForge_v38.bin"
        private const val GPFORGE_FALLBACK_FILE = "GP200_GPForge_v38.bin"
        private const val GPFORGE_FALLBACK_SHA256 = "37c5e3e4be9066e6ef86c791bff696906243d696020ef10d882f539e29ca8b52"
        private const val GPSNAP_FALLBACK_URL = "https://copperchain-labs.github.io/downloads/firmware/gp-snap-1.0.0-V182.bin"
        private const val GPSNAP_FALLBACK_FILE = "gp-snap-1.0.0-V182.bin"
        private const val GPSNAP_FALLBACK_SHA256 = "22e874d4c90a6bc4824dfbc21dcbedd69f9e1f40fd6e710b437b2ae8c118a35d"
    }

    data class FrmwSection(val slot: Int, val relOff: Int, val fileOff: Int, val length: Int)

    data class FrmwImage(
        val raw: ByteArray,
        val filename: String,
        val model: String,
        val productRaw: ByteArray,
        val versionTag: String,
        val versionPretty: String,
        val announcement: ByteArray,
        val sha256: String,
        val checksumByte: Int,
        val isStock182: Boolean,
        val isMod: Boolean,
        val detectedLabel: String,
        val sections: List<FrmwSection>
    ) {
        fun toSummaryJson(chunkBytes: Int = 180): JSONObject {
            val totalBlocks = sections.sumOf { ceil(it.length.toDouble() / chunkBytes).toInt() }
            return JSONObject().apply {
                put("valid", true)
                put("filename", filename)
                put("model", model)
                put("bytes", raw.size)
                put("sha256", sha256)
                put("versionTag", versionTag)
                put("versionPretty", versionPretty)
                put("checksumByte", "0x%02X".format(checksumByte))
                put("isStock182", isStock182)
                put("isMod", isMod)
                put("detectedLabel", detectedLabel)
                put("estimatedBlocks", totalBlocks)
            }
        }
    }

    private val usbManager: UsbManager? = context.getSystemService(Context.USB_SERVICE) as? UsbManager
    private val midiManager: MidiManager? = context.getSystemService(Context.MIDI_SERVICE) as? MidiManager
    private val uiPushExec = Executors.newSingleThreadExecutor()
    private val stateLock = Any()
    private val cancelRequested = AtomicBoolean(false)
    @Volatile private var active = false
    @Volatile private var lastPushMs = 0L
    @Volatile private var cachedUsbJson: JSONObject? = null
    @Volatile private var cachedBatJson: JSONObject? = null
    private var state = JSONObject()
    @Volatile private var stagedImage: FrmwImage? = null

    init {
        resetIdleState()
    }

    fun isActive(): Boolean = active

    private fun resetIdleState() {
        synchronized(stateLock) {
            state = JSONObject().apply {
                put("running", false)
                put("phase", "idle")
                put("message", "Conectá tu GP-200 por cable USB-C OTG (en Modo Normal o Modo Update).")
                put("filename", JSONObject.NULL)
                put("imageSha256", JSONObject.NULL)
                put("sectionIndex", 0)
                put("sectionLabel", "")
                put("blocksSent", 0)
                put("totalBlocks", 0)
                put("percent", 0.0)
                put("blocksPerSec", 0.0)
                put("etaSec", JSONObject.NULL)
                put("chunkBytes", JSONObject.NULL)
                put("transport", JSONObject.NULL)
                put("bootloaderProduct", JSONObject.NULL)
                put("bootloaderVersion", JSONObject.NULL)
                put("error", JSONObject.NULL)
                put("completed", false)
                put("reconnectedNormal", false)
            }
        }
    }

    private fun updateState(forcePush: Boolean = false, block: JSONObject.() -> Unit) {
        val (snap, isFlashingTick) = synchronized(stateLock) {
            state.block()
            val now = SystemClock.elapsedRealtime()
            val ph = state.optString("phase", "")
            val important = forcePush || ph in setOf("done", "error", "entering_bootloader", "waiting_bootloader", "identity", "section_setup", "finalizing", "rebooting", "waiting_reboot")
            val minGap = if (ph == "flashing") 320L else 180L
            if (onStatePush != null && (important || now - lastPushMs >= minGap)) {
                lastPushMs = now
                JSONObject(state.toString()) to (ph == "flashing" && !forcePush)
            } else {
                null to false
            }
        }
        if (snap != null) {
            // Dispatch WebView state push off the flasher hot-path thread and skip Binder IPC during block writes
            uiPushExec.execute {
                try {
                    val usbObj = if (isFlashingTick && cachedUsbJson != null) {
                        cachedUsbJson!!
                    } else {
                        detectUsbMode().also { cachedUsbJson = it }
                    }
                    val batObj = if (isFlashingTick && cachedBatJson != null) {
                        cachedBatJson!!
                    } else {
                        getBatteryInfo().also { cachedBatJson = it }
                    }
                    snap.put("usb", usbObj)
                    snap.put("battery", batObj)
                    onStatePush?.invoke(snap)
                } catch (_: Exception) {}
            }
        }
    }

    fun getBatteryInfo(): JSONObject {
        var level = -1
        var charging = false
        try {
            val intent = context.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
            if (intent != null) {
                val lv = intent.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
                val sc = intent.getIntExtra(BatteryManager.EXTRA_SCALE, 100)
                if (lv >= 0 && sc > 0) level = (lv * 100) / sc
                val status = intent.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
                charging = status == BatteryManager.BATTERY_STATUS_CHARGING || status == BatteryManager.BATTERY_STATUS_FULL
            }
            if (level < 0) {
                val bm = context.getSystemService(Context.BATTERY_SERVICE) as? BatteryManager
                val cap = bm?.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY) ?: -1
                if (cap in 1..100) level = cap
            }
        } catch (_: Exception) {}
        val safe = charging || level < 0 || level >= 25
        return JSONObject().apply {
            put("level", level)
            put("charging", charging)
            put("safe", safe)
            put("minRequired", 25)
        }
    }

    fun detectUsbMode(): JSONObject {
        val devs = usbManager?.deviceList?.values ?: emptyList()
        var bootDev: UsbDevice? = null
        var normDev: UsbDevice? = null
        for (d in devs) {
            if (d.vendorId != VALETON_VID) continue
            when (d.productId) {
                PID_BOOT -> if (bootDev == null) bootDev = d
                PID_NORMAL -> if (normDev == null) normDev = d
            }
        }
        return when {
            bootDev != null -> JSONObject().apply {
                put("platformSupported", true)
                put("mode", "bootloader")
                put("bootloaderReady", true)
                put("normalReady", false)
                put("hasPermission", usbManager?.hasPermission(bootDev) == true)
                put("vidPid", "84ef:002b")
                put("productName", (bootDev.productName ?: "").trim().ifEmpty { "Valeton GP-200 Update" })
                put("message", "GP-200 detectada en MODO UPDATE (84EF:002B) lista para flashear por USB-C OTG.")
            }
            normDev != null -> JSONObject().apply {
                put("platformSupported", true)
                put("mode", "normal")
                put("bootloaderReady", false)
                put("normalReady", true)
                put("hasPermission", usbManager?.hasPermission(normDev) == true)
                put("vidPid", "84ef:002a")
                put("productName", (normDev.productName ?: "").trim().ifEmpty { "Valeton GP-200" })
                put("message", "GP-200 detectada en Modo Normal (84EF:002A). Al iniciar, Live Studio la pasará a Modo Update automáticamente.")
            }
            else -> JSONObject().apply {
                put("platformSupported", true)
                put("mode", "disconnected")
                put("bootloaderReady", false)
                put("normalReady", false)
                put("hasPermission", false)
                put("vidPid", JSONObject.NULL)
                put("productName", JSONObject.NULL)
                put("message", "Conectá tu Valeton GP-200 por cable USB-C OTG (en Modo Normal o Modo Update).")
            }
        }
    }

    fun getStatus(): JSONObject {
        val snap = synchronized(stateLock) { JSONObject(state.toString()) }
        snap.put("usb", detectUsbMode())
        snap.put("battery", getBatteryInfo())
        stagedImage?.let { snap.put("stagedImage", it.toSummaryJson()) }
        return snap
    }

    fun cancel(): JSONObject {
        cancelRequested.set(true)
        return getStatus()
    }

    // ---- FRMW validation & packet encoding ----

    private fun u16le(b: ByteArray, off: Int): Int =
        (b[off].toInt() and 0xFF) or ((b[off + 1].toInt() and 0xFF) shl 8)

    private fun u32le(b: ByteArray, off: Int): Long =
        (b[off].toLong() and 0xFFL) or
            ((b[off + 1].toLong() and 0xFFL) shl 8) or
            ((b[off + 2].toLong() and 0xFFL) shl 16) or
            ((b[off + 3].toLong() and 0xFFL) shl 24)

    private fun containsAscii(haystack: ByteArray, needle: String): Boolean {
        val n = needle.toByteArray(Charsets.US_ASCII)
        if (n.isEmpty() || haystack.size < n.size) return false
        outer@ for (i in 0..(haystack.size - n.size)) {
            for (j in n.indices) {
                if (haystack[i + j] != n[j]) continue@outer
            }
            return true
        }
        return false
    }

    private fun sha256Hex(data: ByteArray): String {
        val md = MessageDigest.getInstance("SHA-256")
        val d = md.digest(data)
        val sb = StringBuilder(64)
        for (b in d) sb.append("%02x".format(b.toInt() and 0xFF))
        return sb.toString()
    }

    fun inspectFrmwImage(raw: ByteArray, filename: String = "firmware.bin"): FrmwImage {
        if (raw.size < 92 || raw.size > MAX_FRMW_BYTES) {
            throw IllegalArgumentException("Tamaño de archivo inválido (debe ser un .bin FRMW de GP-200).")
        }
        if (raw[0] != 'F'.code.toByte() || raw[1] != 'R'.code.toByte() ||
            raw[2] != 'M'.code.toByte() || raw[3] != 'W'.code.toByte()
        ) {
            throw IllegalArgumentException("El archivo no tiene cabecera FRMW de Valeton GP-200.")
        }
        val payloadBytes = u32le(raw, 4)
        if (payloadBytes != (raw.size - 48).toLong()) {
            throw IllegalArgumentException("Longitud declarada en FRMW (${payloadBytes}B) no coincide con el tamaño real (${raw.size - 48}B).")
        }
        val productRaw = raw.copyOfRange(16, 32)
        val expectedGp200 = ByteArray(16).also {
            val s = "GP-200".toByteArray(Charsets.US_ASCII)
            System.arraycopy(s, 0, it, 0, s.size)
        }
        val prodStr = String(productRaw, Charsets.US_ASCII).substringBefore('\u0000').trim()
        if (!productRaw.contentEquals(expectedGp200)) {
            if (prodStr == "GP-200LT" || prodStr == "GP-200JR") {
                throw IllegalArgumentException("Esta imagen es para $prodStr; este flasheador solo admite GP-200 estándar por seguridad.")
            }
            throw IllegalArgumentException("Producto FRMW incompatible: '$prodStr'.")
        }

        var sum = 0
        for (i in 48 until raw.size) sum = (sum + (raw[i].toInt() and 0xFF)) and 0xFF
        val storedCksum = u16le(raw, 14) and 0xFF
        if (sum != storedCksum) {
            throw IllegalArgumentException("Checksum FRMW inválido (calculado 0x%02X != cabecera 0x%02X). El archivo podría estar corrupto.".format(sum, storedCksum))
        }

        val sections = mutableListOf<FrmwSection>()
        val rawSizeLong = raw.size.toLong()
        for (idx in 0 until 4) {
            val relOffL = u32le(raw, 48 + idx * 8)
            val lenL = u32le(raw, 52 + idx * 8)
            val fileOffL = 48L + relOffL
            val endL = fileOffL + lenL
            if (relOffL < 32L || lenL <= 0L || endL > rawSizeLong || fileOffL > Int.MAX_VALUE || lenL > Int.MAX_VALUE) {
                throw IllegalArgumentException("Sección FRMW #$idx inválida o fuera de límites.")
            }
            for (other in sections) {
                val oStart = other.fileOff.toLong()
                val oEnd = oStart + other.length.toLong()
                if (fileOffL < oEnd && oStart < endL) {
                    throw IllegalArgumentException("Sección FRMW #$idx se solapa con sección #${other.slot}.")
                }
            }
            sections.add(FrmwSection(idx, relOffL.toInt(), fileOffL.toInt(), lenL.toInt()))
        }

        val v0 = raw[88].toInt() and 0xFF
        val d0 = raw[89].toInt() and 0xFF
        val d1 = raw[90].toInt() and 0xFF
        val d2 = raw[91].toInt() and 0xFF
        if (v0 !in listOf('V'.code, 'v'.code, 'B'.code, 'b'.code) || d0 !in 48..57 || d1 !in 48..57 || d2 !in 48..57) {
            throw IllegalArgumentException("Tag de versión FRMW no reconocido en offset 88.")
        }
        val famByte = if (v0 == 'B'.code) 'B'.code.toByte() else 'V'.code.toByte()
        val announcement = byteArrayOf(
            0xF0.toByte(), 0x7E, 0x48, 0x0B, 0x01,
            famByte, d0.toByte(), d1.toByte(), d2.toByte(), 0xF7.toByte()
        )
        val versionTag = String(raw, 88, 4, Charsets.US_ASCII)
        val versionPretty = "V${d0.toChar()}.${d1.toChar()}.${d2.toChar()}"

        val digest = sha256Hex(raw)
        val isStock182 = digest == STOCK_182_SHA256
        val hasGoaltoday = containsAscii(raw, "MXE1") || containsAscii(raw, "NAM1") || containsAscii(raw, "A2L1") || containsAscii(raw, "MX42")
        val hasGpForge = hasGoaltoday && (containsAscii(raw, "GP-PETRUCCI") || containsAscii(raw, "GP GOJIRA") || containsAscii(raw, "EQ - FORTIN") || containsAscii(raw, "DG B7K"))
        val hasGpSnap = containsAscii(raw, "GP-Snap") || (containsAscii(raw, "GPAJ") && containsAscii(raw, "GG"))
        val isMod = hasGoaltoday || hasGpSnap || containsAscii(raw, "Carry-over")

        val label = when {
            isStock182 -> "Valeton GP-200 Stock oficial V1.8.2 (SHA-256 verificado)"
            hasGpForge -> "GP Forge Custom Mod (base $versionPretty · MX42 + Neural/BigSky)"
            hasGoaltoday -> "Goaltoday Custom Firmware Mod (base $versionPretty · MX42/NAM)"
            hasGpSnap -> "GP-Snap · Groove Gurus Mod (base $versionPretty)"
            else -> "Imagen FRMW GP-200 ($versionPretty)"
        }

        return FrmwImage(
            raw = raw,
            filename = File(filename).name.ifEmpty { "firmware.bin" },
            model = "GP-200",
            productRaw = productRaw,
            versionTag = versionTag,
            versionPretty = versionPretty,
            announcement = announcement,
            sha256 = digest,
            checksumByte = sum,
            isStock182 = isStock182,
            isMod = isMod,
            detectedLabel = label,
            sections = sections
        )
    }

    fun inspectAndStageRaw(raw: ByteArray, filename: String): JSONObject {
        val img = inspectFrmwImage(raw, filename)
        stagedImage = img
        return JSONObject().apply {
            put("ok", true)
            put("image", img.toSummaryJson())
            put("usb", detectUsbMode())
            put("battery", getBatteryInfo())
        }
    }

    fun inspectAndStageBase64(b64: String, filename: String): JSONObject {
        val raw = Base64.decode(b64, Base64.DEFAULT)
        return inspectAndStageRaw(raw, filename)
    }

    private fun encodeNibbles(data: ByteArray): ByteArray {
        val out = ByteArray(data.size * 2)
        for (i in data.indices) {
            val v = data[i].toInt() and 0xFF
            out[i * 2] = (v ushr 4).toByte()
            out[i * 2 + 1] = (v and 0x0F).toByte()
        }
        return out
    }

    private fun buildSectionRequest(selector: Int): ByteArray =
        byteArrayOf(0xF0.toByte(), 0x7E, 0x48, 0x7F, selector.toByte(), 0xF7.toByte())

    private fun buildDescriptor(sectionBytes: Int, blockCount: Int): ByteArray {
        val body = ByteBuffer.allocate(8).order(ByteOrder.BIG_ENDIAN).putInt(sectionBytes).putInt(blockCount).array()
        val nibs = encodeNibbles(body)
        val out = ByteArray(4 + nibs.size + 1)
        out[0] = 0xF0.toByte(); out[1] = 0x7E; out[2] = 0x48; out[3] = 0x02
        System.arraycopy(nibs, 0, out, 4, nibs.size)
        out[out.size - 1] = 0xF7.toByte()
        return out
    }

    private fun fillBlockPacketInto(
        out: ByteArray,
        cursor: Int,
        chunkBytes: Int,
        secRaw: ByteArray,
        offset: Int,
        availLen: Int
    ) {
        out[0] = 0xF0.toByte()
        out[1] = 0x7E
        out[2] = 0x48
        out[3] = 0x04
        out[4] = (cursor and 0x7F).toByte()
        var ck = 0
        var dst = 5
        val limit = minOf(chunkBytes, availLen)
        for (i in 0 until limit) {
            val v = secRaw[offset + i].toInt() and 0xFF
            val hi = v ushr 4
            val lo = v and 0x0F
            out[dst++] = hi.toByte()
            out[dst++] = lo.toByte()
            ck += hi + lo
        }
        for (i in limit until chunkBytes) {
            out[dst++] = 0x0F
            out[dst++] = 0x0F
            ck += 30
        }
        ck = ck and 0xFF
        out[dst++] = (ck ushr 4).toByte()
        out[dst++] = (ck and 0x0F).toByte()
        out[dst] = 0xF7.toByte()
    }

    private fun isSafeFrame(raw: ByteArray): Boolean {
        if (raw.contentEquals(PKT_ACK)) return true
        if (raw.size !in 5..4096) return false
        if (raw[0] != PREFIX[0] || raw[1] != PREFIX[1] || raw[2] != PREFIX[2] || raw[raw.size - 1] != 0xF7.toByte()) return false
        for (i in 1 until raw.size - 1) {
            if ((raw[i].toInt() and 0xFF) > 0x7F) return false
        }
        return true
    }

    private data class BootIdentity(val productRaw: ByteArray, val product: String, val version: String, val chunkBytes: Int)

    private fun decodeIdentity(raw: ByteArray): BootIdentity {
        if (raw.size != 39 || raw[0] != 0xF0.toByte() || raw[1] != 0x7E.toByte() || raw[2] != 0x48.toByte() ||
            raw[3] != 0x01.toByte() || raw[38] != 0xF7.toByte()
        ) {
            throw IllegalStateException("Respuesta de identidad del bootloader inválida (${raw.size}B).")
        }
        val hi = raw[36].toInt() and 0xFF
        val lo = raw[37].toInt() and 0xFF
        if (hi > 15 || lo > 15) throw IllegalStateException("Nibbles de chunk inválidos.")
        val chunk = (hi shl 4) or lo
        if (chunk !in 1..255) throw IllegalStateException("Chunk negociado inválido: $chunk")
        val pRaw = raw.copyOfRange(4, 20)
        val prod = String(pRaw, Charsets.US_ASCII).substringBefore('\u0000').trim()
        val ver = String(raw, 20, 16, Charsets.US_ASCII).substringBefore('\u0000').trim()
        return BootIdentity(pRaw, prod, ver, chunk)
    }

    // ---- Android USB-MIDI Bulk Bootloader Transport ----

    private fun requestUsbPermissionSync(dev: UsbDevice): Boolean {
        val mgr = usbManager ?: return false
        if (mgr.hasPermission(dev)) return true
        val appCtx = context.applicationContext
        val latch = CountDownLatch(1)
        val granted = AtomicBoolean(false)
        val rx = object : BroadcastReceiver() {
            override fun onReceive(c: Context?, intent: Intent?) {
                if (intent?.action != ACTION_USB_BOOT_PERM) return
                granted.set(intent.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false) || mgr.hasPermission(dev))
                latch.countDown()
            }
        }
        val filter = IntentFilter(ACTION_USB_BOOT_PERM)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            appCtx.registerReceiver(rx, filter, Context.RECEIVER_EXPORTED)
        } else {
            @Suppress("UnspecifiedRegisterReceiverFlag")
            appCtx.registerReceiver(rx, filter)
        }
        try {
            val piFlags = PendingIntent.FLAG_UPDATE_CURRENT or
                when {
                    // Android 14+ (API 34 / targetSdk 35) throws IllegalArgumentException on FLAG_MUTABLE + implicit Intent!
                    // Using FLAG_IMMUTABLE avoids crash; loop below polls mgr.hasPermission(dev) immediately.
                    Build.VERSION.SDK_INT >= 34 -> PendingIntent.FLAG_IMMUTABLE
                    Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> PendingIntent.FLAG_MUTABLE
                    else -> 0
                }
            val pi = PendingIntent.getBroadcast(
                appCtx, 9482,
                Intent(ACTION_USB_BOOT_PERM).setPackage(appCtx.packageName),
                piFlags
            )
            mgr.requestPermission(dev, pi)
            val deadline = SystemClock.elapsedRealtime() + 30_000L
            while (SystemClock.elapsedRealtime() < deadline) {
                if (cancelRequested.get()) return false
                if (mgr.hasPermission(dev)) return true
                if (latch.await(180L, TimeUnit.MILLISECONDS)) {
                    if (mgr.hasPermission(dev)) return true
                }
            }
        } catch (_: Exception) {
            // Fallback: wait briefly in case Android's USB_DEVICE_ATTACHED dialog already granted permission
            val deadline = SystemClock.elapsedRealtime() + 6_000L
            while (SystemClock.elapsedRealtime() < deadline) {
                if (mgr.hasPermission(dev)) return true
                Thread.sleep(150)
            }
        } finally {
            try { appCtx.unregisterReceiver(rx) } catch (_: Exception) {}
        }
        return granted.get() || mgr.hasPermission(dev)
    }

    private fun findUsbEndpoints(dev: UsbDevice): Triple<UsbInterface, UsbEndpoint, UsbEndpoint>? {
        fun extract(intf: UsbInterface): Pair<UsbEndpoint, UsbEndpoint>? {
            for (pass in 0..1) {
                val wanted = if (pass == 0) UsbConstants.USB_ENDPOINT_XFER_BULK else UsbConstants.USB_ENDPOINT_XFER_INT
                var outEp: UsbEndpoint? = null
                var inEp: UsbEndpoint? = null
                for (e in 0 until intf.endpointCount) {
                    val ep = intf.getEndpoint(e)
                    if (ep.type == wanted) {
                        if (ep.direction == UsbConstants.USB_DIR_OUT && outEp == null) outEp = ep
                        if (ep.direction == UsbConstants.USB_DIR_IN && inEp == null) inEp = ep
                    }
                }
                if (outEp != null && inEp != null) return outEp to inEp
            }
            return null
        }
        for (i in 0 until dev.interfaceCount) {
            val intf = dev.getInterface(i)
            if (intf.interfaceClass == UsbConstants.USB_CLASS_AUDIO && intf.interfaceSubclass == 3) {
                extract(intf)?.let { return Triple(intf, it.first, it.second) }
            }
        }
        for (i in 0 until dev.interfaceCount) {
            val intf = dev.getInterface(i)
            extract(intf)?.let { return Triple(intf, it.first, it.second) }
        }
        return null
    }

    private fun packSysexToUsbMidi(frame: ByteArray): ByteArray {
        val packets = (frame.size + 2) / 3
        val out = ByteArray(packets * 4)
        var src = 0
        var dst = 0
        while (src < frame.size) {
            val rem = frame.size - src
            when {
                rem > 3 -> {
                    out[dst] = 0x04
                    out[dst + 1] = frame[src]
                    out[dst + 2] = frame[src + 1]
                    out[dst + 3] = frame[src + 2]
                    src += 3
                }
                rem == 3 -> {
                    out[dst] = 0x07
                    out[dst + 1] = frame[src]
                    out[dst + 2] = frame[src + 1]
                    out[dst + 3] = frame[src + 2]
                    src += 3
                }
                rem == 2 -> {
                    out[dst] = 0x06
                    out[dst + 1] = frame[src]
                    out[dst + 2] = frame[src + 1]
                    out[dst + 3] = 0
                    src += 2
                }
                else -> {
                    out[dst] = 0x05
                    out[dst + 1] = frame[src]
                    out[dst + 2] = 0
                    out[dst + 3] = 0
                    src += 1
                }
            }
            dst += 4
        }
        return out
    }

    private interface BootloaderSession : AutoCloseable {
        val transportName: String
        fun open()
        fun writeFrame(frame: ByteArray)
        fun readFrame(timeoutMs: Long = ACTION_TIMEOUT_MS): ByteArray?
    }

    /**
     * Engine 1 (Preferred on Android 10–16): Native Android MidiManager transport for 84EF:002B.
     * Avoids Android 14+ USB PendingIntent restrictions and ALSA kernel driver contention.
     */
    @Suppress("DEPRECATION")
    private inner class MidiManagerBootloaderSession(private val info: MidiDeviceInfo) : BootloaderSession {
        override val transportName: String = "Android MidiManager"
        private var openThread: HandlerThread? = null
        private var device: MidiDevice? = null
        private var inPort: MidiInputPort? = null
        private var outPort: MidiOutputPort? = null
        private val rxQueue = LinkedBlockingQueue<ByteArray>()
        private val rxLock = Any()
        private val rxBuf = ByteArrayOutputStream(512)
        private var inSysex = false
        private var txCount = 0

        override fun open() {
            val mm = midiManager ?: throw IllegalStateException("Android MidiManager no disponible.")
            val ht = HandlerThread("GP200-MidiBoot", Process.THREAD_PRIORITY_DISPLAY).apply { start() }
            openThread = ht
            val opened = AtomicReference<MidiDevice?>(null)
            val latch = CountDownLatch(1)
            mm.openDevice(info, { d ->
                opened.set(d)
                latch.countDown()
            }, Handler(ht.looper))
            if (!latch.await(5000L, TimeUnit.MILLISECONDS) || opened.get() == null) {
                try { ht.quitSafely() } catch (_: Exception) {}
                openThread = null
                throw IllegalStateException("Timeout abriendo bootloader en MidiManager.")
            }
            val dev = opened.get()!!
            val inPortNum = info.ports.firstOrNull { it.type == MidiDeviceInfo.PortInfo.TYPE_INPUT }?.portNumber ?: 0
            val outPortNum = info.ports.firstOrNull { it.type == MidiDeviceInfo.PortInfo.TYPE_OUTPUT }?.portNumber ?: 0
            val inp = dev.openInputPort(inPortNum)
            val outp = dev.openOutputPort(outPortNum)
            if (inp == null || outp == null) {
                try { inp?.close() } catch (_: Exception) {}
                try { outp?.close() } catch (_: Exception) {}
                try { dev.close() } catch (_: Exception) {}
                try { ht.quitSafely() } catch (_: Exception) {}
                openThread = null
                throw IllegalStateException("Puertos MIDI ocupados en el bootloader GP-200.")
            }
            outp.connect(object : MidiReceiver() {
                override fun onSend(msg: ByteArray, offset: Int, count: Int, timestamp: Long) {
                    synchronized(rxLock) {
                        var i = offset
                        val end = minOf(msg.size, offset + count)
                        while (i < end) {
                            val bi = msg[i].toInt() and 0xFF
                            if (bi >= 0xF8) { i++; continue }
                            if (bi == 0xF0) {
                                rxBuf.reset()
                                rxBuf.write(bi)
                                inSysex = true
                            } else if (inSysex) {
                                rxBuf.write(bi)
                                if (bi == 0xF7) {
                                    inSysex = false
                                    rxQueue.offer(rxBuf.toByteArray())
                                    rxBuf.reset()
                                } else if (bi >= 0x80 || rxBuf.size() > 4096) {
                                    inSysex = false
                                    rxBuf.reset()
                                }
                            }
                            i++
                        }
                    }
                }
            })
            device = dev
            inPort = inp
            outPort = outp
            txCount = 0
            Thread.sleep(100)
            rxQueue.clear()
        }

        override fun writeFrame(frame: ByteArray) {
            val inp = inPort ?: throw IllegalStateException("Puerto MIDI bootloader cerrado.")
            // Send complete SysEx frames atomically; stop-and-wait ACK already paces USB naturally.
            // Only yield 1ms every 128 blocks (~0.28s total across 36,049 blocks) so Android MidiService breathes.
            inp.send(frame, 0, frame.size)
            txCount++
            if (frame.size > 64 && (txCount and 127) == 0) {
                try { Thread.sleep(1) } catch (_: Exception) {}
            }
        }

        override fun readFrame(timeoutMs: Long): ByteArray? =
            rxQueue.poll(timeoutMs.coerceAtLeast(10L), TimeUnit.MILLISECONDS)

        override fun close() {
            try { outPort?.close() } catch (_: Exception) {}
            try { inPort?.close() } catch (_: Exception) {}
            try { device?.close() } catch (_: Exception) {}
            try { openThread?.quitSafely() } catch (_: Exception) {}
            outPort = null; inPort = null; device = null; openThread = null
            rxQueue.clear()
        }
    }

    @Suppress("DEPRECATION")
    private fun findBootloaderMidiDevice(waitMs: Long = 3500L): MidiDeviceInfo? {
        val mm = midiManager ?: return null
        val deadline = SystemClock.elapsedRealtime() + waitMs
        while (true) {
            val all = try { mm.devices?.toList() ?: emptyList() } catch (_: Exception) { emptyList() }
            val usbMids = all.filter {
                it.type == MidiDeviceInfo.TYPE_USB &&
                    it.inputPortCount > 0 && it.outputPortCount > 0
            }
            // Prefer explicit Update/Bootloader name
            val exact = usbMids.firstOrNull { d ->
                val p = (d.properties.getString(MidiDeviceInfo.PROPERTY_PRODUCT) ?: "") + " " +
                    (d.properties.getString(MidiDeviceInfo.PROPERTY_NAME) ?: "")
                p.contains("Update", true) || p.contains("Boot", true)
            }
            if (exact != null) return exact
            // Otherwise if USB confirms 84EF:002B is attached (and not Normal 002A), match Valeton/GP-200 or sole USB MIDI
            val hasBootUsb = usbManager?.deviceList?.values?.any { it.vendorId == VALETON_VID && it.productId == PID_BOOT } == true
            val hasNormUsb = usbManager?.deviceList?.values?.any { it.vendorId == VALETON_VID && it.productId == PID_NORMAL } == true
            if (hasBootUsb && !hasNormUsb) {
                val valeton = usbMids.firstOrNull { d ->
                    val s = (d.properties.getString(MidiDeviceInfo.PROPERTY_PRODUCT) ?: "") + " " +
                        (d.properties.getString(MidiDeviceInfo.PROPERTY_MANUFACTURER) ?: "") + " " +
                        (d.properties.getString(MidiDeviceInfo.PROPERTY_NAME) ?: "")
                    s.contains("GP-200", true) || s.contains("Valeton", true) || s.contains("Hotone", true)
                }
                if (valeton != null) return valeton
                if (usbMids.size == 1) return usbMids[0]
            }
            if (SystemClock.elapsedRealtime() >= deadline || cancelRequested.get()) return null
            Thread.sleep(150)
        }
    }

    private fun openVerifiedBootloaderSession(bootDev: UsbDevice): Pair<BootloaderSession, BootIdentity> {
        var lastErr: Exception? = null
        // Retry up to 4 times so Android MidiManager / GP-200 bootloader USB enumeration finishes cleanly
        for (attempt in 1..4) {
            if (cancelRequested.get()) throw IllegalStateException("Cancelado antes de iniciar la transferencia.")
            // Engine 1 (Preferred on Android 8–16): Native Android MidiManager (zero extra USB permission popup)
            val midiInfo = findBootloaderMidiDevice(waitMs = if (attempt == 1) 4000L else 2200L)
            if (midiInfo != null) {
                val ms = MidiManagerBootloaderSession(midiInfo)
                try {
                    ms.open()
                    ms.writeFrame(PKT_IDENTITY_QUERY)
                    val reply = ms.readFrame(4500L)
                    if (reply != null && !reply.contentEquals(PKT_GLOBAL_ERROR) && isSafeFrame(reply)) {
                        val ident = decodeIdentity(reply)
                        return ms to ident
                    }
                    lastErr = IllegalStateException("El bootloader no respondió a 0x01 por MidiManager (intento $attempt/4).")
                } catch (e: Exception) {
                    lastErr = e
                }
                try { ms.close() } catch (_: Exception) {}
            }
            // Engine 2 (Fallback): Direct USB-OTG Bulk if permission is already granted or on final attempt
            val hasPerm = usbManager?.hasPermission(bootDev) == true
            if (hasPerm || attempt >= 3) {
                val us = UsbBootloaderSession(bootDev)
                try {
                    us.open()
                    us.writeFrame(PKT_IDENTITY_QUERY)
                    val reply = us.readFrame(4500L)
                    if (reply != null && !reply.contentEquals(PKT_GLOBAL_ERROR) && isSafeFrame(reply)) {
                        val ident = decodeIdentity(reply)
                        return us to ident
                    }
                    lastErr = IllegalStateException("El bootloader no respondió a 0x01 por USB-OTG Bulk (intento $attempt/4).")
                } catch (e: Exception) {
                    lastErr = e
                }
                try { us.close() } catch (_: Exception) {}
            }
            if (attempt < 4) Thread.sleep(650)
        }
        throw lastErr ?: IllegalStateException("No se pudo establecer comunicación con el bootloader GP-200 (84EF:002B).")
    }

    private inner class UsbBootloaderSession(private val dev: UsbDevice) : BootloaderSession {
        override val transportName: String = "USB-OTG Bulk"
        private var conn: UsbDeviceConnection? = null
        private var intf: UsbInterface? = null
        private var epOut: UsbEndpoint? = null
        private var epIn: UsbEndpoint? = null
        private val rxFrames = ArrayDeque<ByteArray>()
        private val rxBuf = ByteArrayOutputStream(512)
        private var inSysex = false

        override fun open() {
            val mgr = usbManager ?: throw IllegalStateException("Android USB Host no disponible.")
            if (!requestUsbPermissionSync(dev)) {
                throw IllegalStateException("Permiso USB denegado para la GP-200 en Modo Update (aceptá el cartel de Android).")
            }
            val triple = findUsbEndpoints(dev) ?: throw IllegalStateException("No se encontraron endpoints USB-MIDI en el dispositivo.")
            val c = mgr.openDevice(dev) ?: throw IllegalStateException("No se pudo abrir la conexión USB OTG con la GP-200.")
            var claimed = c.claimInterface(triple.first, true)
            if (!claimed) {
                Thread.sleep(150)
                claimed = c.claimInterface(triple.first, true)
            }
            if (!claimed) {
                try { c.close() } catch (_: Exception) {}
                throw IllegalStateException("No se pudo reclamar la interfaz USB-MIDI del bootloader.")
            }
            try { c.setInterface(triple.first) } catch (_: Exception) {}
            // Drain stale FIFO bytes
            val drain = ByteArray(maxOf(64, triple.third.maxPacketSize))
            for (k in 0 until 4) {
                if (c.bulkTransfer(triple.third, drain, drain.size, 20) <= 0) break
            }
            conn = c
            intf = triple.first
            epOut = triple.second
            epIn = triple.third
            rxFrames.clear()
            rxBuf.reset()
            inSysex = false
        }

        override fun writeFrame(frame: ByteArray) {
            val c = conn ?: throw IllegalStateException("Sesión USB bootloader cerrada.")
            val ep = epOut ?: throw IllegalStateException("Endpoint OUT no disponible.")
            val usbBuf = packSysexToUsbMidi(frame)
            val maxChunk = if (ep.maxPacketSize in 4..64) (ep.maxPacketSize / 4) * 4 else 64
            var off = 0
            while (off < usbBuf.size) {
                val len = minOf(maxChunk, usbBuf.size - off)
                val slice = if (off == 0 && len == usbBuf.size) usbBuf else usbBuf.copyOfRange(off, off + len)
                val n = c.bulkTransfer(ep, slice, len, 3500)
                if (n <= 0 || (n % 4) != 0) throw IllegalStateException("Error escribiendo paquete USB-MIDI ($n/$len B; ¿se movió el cable OTG?).")
                off += n
            }
        }

        override fun readFrame(timeoutMs: Long): ByteArray? {
            if (rxFrames.isNotEmpty()) return rxFrames.removeFirst()
            val c = conn ?: throw IllegalStateException("Sesión USB bootloader cerrada.")
            val ep = epIn ?: throw IllegalStateException("Endpoint IN no disponible.")
            val pkt = ByteArray(maxOf(64, ep.maxPacketSize))
            val deadline = SystemClock.elapsedRealtime() + timeoutMs
            while (true) {
                val rem = deadline - SystemClock.elapsedRealtime()
                if (rem <= 0) return null
                // Use up to 1500ms per URB so flash sector erases (50..400ms) never unlink an active IN URB
                val wait = minOf(rem, 1500L).toInt().coerceAtLeast(10)
                val n = c.bulkTransfer(ep, pkt, pkt.size, wait)
                if (n <= 0) continue
                var i = 0
                while (i + 4 <= n) {
                    val cin = pkt[i].toInt() and 0x0F
                    val cnt = when (cin) {
                        0x04, 0x07 -> 3
                        0x06 -> 2
                        0x05, 0x0F -> 1
                        else -> 0
                    }
                    for (k in 1..cnt) {
                        val b = pkt[i + k]
                        val bi = b.toInt() and 0xFF
                        if (bi == 0xF0) {
                            rxBuf.reset()
                            rxBuf.write(bi)
                            inSysex = true
                        } else if (inSysex) {
                            rxBuf.write(bi)
                            if (bi == 0xF7) {
                                inSysex = false
                                rxFrames.addLast(rxBuf.toByteArray())
                                rxBuf.reset()
                            } else if (bi >= 0x80) {
                                inSysex = false
                                rxBuf.reset()
                            } else if (rxBuf.size() > 4096) {
                                inSysex = false
                                rxBuf.reset()
                                throw IllegalStateException("Frame SysEx del bootloader excedió 4096B.")
                            }
                        }
                    }
                    i += 4
                }
                if (rxFrames.isNotEmpty()) return rxFrames.removeFirst()
            }
        }

        override fun close() {
            try { intf?.let { conn?.releaseInterface(it) } } catch (_: Exception) {}
            try { conn?.close() } catch (_: Exception) {}
            conn = null; intf = null; epOut = null; epIn = null
        }
    }

    // ---- Read-only Bootloader Probe ----

    private fun probeBootloaderInternal(bootDev: UsbDevice): JSONObject {
        try { usbMidi.disconnect() } catch (_: Exception) {}
        val (sess, ident) = openVerifiedBootloaderSession(bootDev)
        sess.use {
            updateState(forcePush = true) {
                put("transport", it.transportName)
                put("bootloaderProduct", ident.product)
                put("bootloaderVersion", ident.version)
                put("chunkBytes", ident.chunkBytes)
            }
            return JSONObject().apply {
                put("ok", true)
                put("transport", it.transportName)
                put("usb", detectUsbMode())
                put("identity", JSONObject().apply {
                    put("product", ident.product)
                    put("version", ident.version)
                    put("chunkBytes", ident.chunkBytes)
                })
            }
        }
    }

    fun enterBootloaderMode(): JSONObject {
        synchronized(stateLock) {
            if (active) throw IllegalStateException("Hay una actualización de firmware en curso.")
            active = true
            cancelRequested.set(false)
        }
        try {
            var bootDev = usbManager?.deviceList?.values?.firstOrNull { it.vendorId == VALETON_VID && it.productId == PID_BOOT }
            if (bootDev == null) {
                usbManager?.deviceList?.values?.firstOrNull { it.vendorId == VALETON_VID && it.productId == PID_NORMAL }
                    ?: throw IllegalStateException("Conectá tu Valeton GP-200 por cable USB-C OTG primero.")
                triggerBootloaderFromNormal()
                val deadline = SystemClock.elapsedRealtime() + 14_000L
                while (SystemClock.elapsedRealtime() < deadline) {
                    val hit = usbManager?.deviceList?.values?.firstOrNull { it.vendorId == VALETON_VID && it.productId == PID_BOOT }
                    if (hit != null) {
                        Thread.sleep(400)
                        bootDev = hit
                        break
                    }
                    Thread.sleep(160)
                }
                if (bootDev == null) {
                    throw IllegalStateException(
                        "La GP-200 no respondió al reinicio automático. Apagala, mantené los 2 footswitches centrales superiores + PARA y prendela."
                    )
                }
            }
            return probeBootloaderInternal(bootDev)
        } finally {
            synchronized(stateLock) { active = false }
        }
    }

    fun probeBootloader(): JSONObject {
        synchronized(stateLock) {
            if (active) throw IllegalStateException("Hay una actualización de firmware en curso.")
            active = true
            cancelRequested.set(false)
        }
        try {
            val bootDev = usbManager?.deviceList?.values?.firstOrNull { it.vendorId == VALETON_VID && it.productId == PID_BOOT }
                ?: throw IllegalStateException(
                    "No se detectó la GP-200 en Modo Update (84EF:002B). Tocá «Entrar a Modo Update» o encendela manteniendo los 2 footswitches centrales + PARA."
                )
            return probeBootloaderInternal(bootDev)
        } finally {
            synchronized(stateLock) { active = false }
        }
    }

    // ---- Online Downloads (Goaltoday Mod + Valeton Stock V1.8.2) ----

    private fun encodeUrlSpaces(u: String): String =
        u.replace(" ", "%20").replace("\t", "%09")

    private fun httpGetBytes(
        urlStr: String,
        timeoutMs: Int = 45_000,
        onDlProgress: ((Long, Long) -> Unit)? = null
    ): ByteArray {
        var cur = encodeUrlSpaces(urlStr)
        for (hop in 0 until 6) {
            val conn = (URL(cur).openConnection() as HttpURLConnection).apply {
                connectTimeout = 15_000
                readTimeout = timeoutMs
                instanceFollowRedirects = false
                setRequestProperty("User-Agent", "LiveStudio-Android/2.0")
            }
            try {
                val code = conn.responseCode
                if (code in 301..308) {
                    val loc = conn.getHeaderField("Location") ?: throw IllegalStateException("Redirección sin Location.")
                    cur = encodeUrlSpaces(URL(URL(cur), encodeUrlSpaces(loc)).toString())
                    continue
                }
                if (code !in 200..299) throw IllegalStateException("Error HTTP $code descargando firmware.")
                val totalLen = conn.contentLengthLong.coerceAtLeast(0L)
                return conn.inputStream.use { inp ->
                    val bos = ByteArrayOutputStream(if (totalLen in 1L..25_000_000L) totalLen.toInt() else 32768)
                    val buf = ByteArray(32768)
                    var got = 0L
                    var n: Int
                    while (inp.read(buf).also { n = it } > 0) {
                        if (cancelRequested.get()) throw IllegalStateException("Descarga cancelada por el usuario.")
                        bos.write(buf, 0, n)
                        got += n
                        onDlProgress?.invoke(got, totalLen)
                    }
                    bos.toByteArray()
                }
            } finally {
                conn.disconnect()
            }
        }
        throw IllegalStateException("Demasiadas redirecciones descargando firmware.")
    }

    private fun extractBalancedJsonObject(text: String, openBraceIdx: Int): String? {
        if (openBraceIdx < 0 || openBraceIdx >= text.length || text[openBraceIdx] != '{') return null
        var depth = 0
        var inStr = false
        var esc = false
        val limit = minOf(text.length, openBraceIdx + 65536)
        for (i in openBraceIdx until limit) {
            val ch = text[i]
            if (inStr) {
                if (esc) esc = false
                else if (ch == '\\') esc = true
                else if (ch == '"') inStr = false
            } else {
                when (ch) {
                    '"' -> inStr = true
                    '{' -> depth++
                    '}' -> {
                        depth--
                        if (depth == 0) return text.substring(openBraceIdx, i + 1)
                    }
                }
            }
        }
        return null
    }

    private fun parseVersionTuple(name: String): List<Int> {
        val mVer = Regex("[Vv](\\d+(?:\\.\\d+)+)").find(name)
        val m = mVer ?: Regex("(\\d+\\.\\d+(?:\\.\\d+)*)").find(name) ?: return listOf(0)
        return m.groupValues[1].split('.').mapNotNull { it.toIntOrNull() }
    }

    private fun compareVersionTuples(a: List<Int>, b: List<Int>): Int {
        val len = maxOf(a.size, b.size)
        for (i in 0 until len) {
            val va = a.getOrElse(i) { 0 }
            val vb = b.getOrElse(i) { 0 }
            if (va != vb) return va.compareTo(vb)
        }
        return 0
    }

    private fun fetchLatestGoaltodayImage(preserveNams: Boolean, onMsg: (String) -> Unit): Pair<FrmwImage, Int> {
        onMsg("Consultando última versión de Goaltoday Mod en GitHub...")
        val listJson = String(httpGetBytes(GOALTODAY_API_URL, 20_000), Charsets.UTF_8)
        val arr = JSONArray(listJson)
        var bestName: String? = null
        var bestUrl: String? = null
        var bestVer: List<Int> = listOf(0)
        val rx = Regex("^Custom_?[0-9.]+\\.html$", RegexOption.IGNORE_CASE)
        for (i in 0 until arr.length()) {
            val obj = arr.optJSONObject(i) ?: continue
            val nm = obj.optString("name", "")
            val dl = obj.optString("download_url", "")
            if (rx.matches(nm) && dl.startsWith("https://")) {
                val vt = parseVersionTuple(nm)
                if (bestName == null || compareVersionTuples(vt, bestVer) > 0) {
                    bestName = nm
                    bestUrl = dl
                    bestVer = vt
                }
            }
        }
        val htmlName = bestName ?: throw IllegalStateException("No se encontró ninguna versión de Goaltoday Mod en GitHub.")
        val cacheDir = File(context.cacheDir, "fw_cache").apply { mkdirs() }
        val cachedHtml = File(cacheDir, htmlName)
        val cachedBaseBin = File(cacheDir, "$htmlName.base.bin")
        val cachedNamCfg = File(cacheDir, "$htmlName.namcfg.json")

        var raw: ByteArray
        var namCfgJson: String? = null
        if (cachedBaseBin.isFile && cachedBaseBin.length() > 1_000_000L && cachedNamCfg.isFile) {
            updateState { put("phase", "downloading"); put("percent", 13.0); put("message", "Usando $htmlName pre-procesado en caché local...") }
            raw = cachedBaseBin.readBytes()
            namCfgJson = try { cachedNamCfg.readText(Charsets.UTF_8) } catch (_: Exception) { null }
        } else {
            val htmlText = if (cachedHtml.isFile && cachedHtml.length() > 1_000_000L) {
                updateState { put("phase", "downloading"); put("percent", 12.0); put("message", "Usando $htmlName guardado en caché local...") }
                cachedHtml.readText(Charsets.UTF_8)
            } else {
                onMsg("Descargando $htmlName desde GitHub (~8.8 MB)...")
                val bytes = httpGetBytes(bestUrl!!, 90_000) { got, total ->
                    val denom = if (total > 0L) total else 9_000_000L
                    val frac = (got.toDouble() / denom.toDouble()).coerceIn(0.0, 1.0)
                    val pct = kotlin.math.round((2.0 + frac * 11.0) * 10.0) / 10.0
                    val mbGot = "%.1f".format(got / 1_048_576.0)
                    val mbTot = if (total > 0L) " / %.1f MB".format(total / 1_048_576.0) else " MB"
                    updateState { put("phase", "downloading"); put("percent", pct); put("message", "Descargando $htmlName · $mbGot$mbTot") }
                }
                cachedHtml.writeBytes(bytes)
                String(bytes, Charsets.UTF_8)
            }
            updateState { put("phase", "preflight"); put("percent", 13.5); put("message", "Extrayendo imagen FRMW de $htmlName...") }
            val fwMatch = Regex("<script[^>]*id=[\"']firmware-data[\"'][^>]*>([\\s\\S]*?)</script>", RegexOption.IGNORE_CASE)
                .find(htmlText) ?: throw IllegalStateException("$htmlName no contiene 'firmware-data'.")
            raw = Base64.decode(fwMatch.groupValues[1].trim(), Base64.DEFAULT)
            val cIdx = htmlText.indexOf("const C={")
            namCfgJson = if (cIdx >= 0) extractBalancedJsonObject(htmlText, cIdx + "const C=".length) else null
            try {
                cachedBaseBin.writeBytes(raw)
                if (namCfgJson != null) cachedNamCfg.writeText(namCfgJson, Charsets.UTF_8)
            } catch (_: Exception) {}
        }

        // Preserve user's 32 NAM slots if in Normal Mode (auto-connecting editor if needed!)
        var namRecords: List<Pair<Int, ByteArray>> = emptyList()
        if (preserveNams) {
            if (!usbMidi.isConnected && detectUsbMode().optBoolean("normalReady")) {
                updateState { put("phase", "downloading"); put("percent", 14.0); put("message", "Conectando a la GP-200 para respaldar tus NAMs actuales...") }
                try { usbMidi.connect(-1) } catch (_: Exception) {}
            }
            if (usbMidi.isConnected) {
                updateState { put("phase", "downloading"); put("percent", 14.5); put("message", "Leyendo tus NAMs actuales de la GP-200 para conservarlos...") }
                namRecords = usbMidi.readAllNamRecordsForFlash { slot, total ->
                    val frac = (slot + 1).toDouble() / total.coerceAtLeast(1).toDouble()
                    val pct = kotlin.math.round((14.5 + frac * 4.0) * 10.0) / 10.0
                    updateState { put("phase", "downloading"); put("percent", pct); put("message", "Respaldando NAM ${slot + 1}/$total de la GP-200...") }
                }
            }
        }

        updateState { put("phase", "preflight"); put("percent", 19.0); put("message", "Preparando imagen FRMW de $htmlName...") }

        var preserved = 0
        if (namRecords.isNotEmpty()) {
            val jsonObjStr = namCfgJson
            if (jsonObjStr == null) {
                throw IllegalStateException("No se pudo leer el mapa de banco NAM en $htmlName; se abortó para proteger tus ${namRecords.size} capturas NAM.")
            }
            val cfg = JSONObject(jsonObjStr)
            val bankOff = cfg.optInt("bank", 0)
            val recBytes = cfg.optInt("recordBytes", 7552)
            val maxSlots = cfg.optInt("slots", 32)
            if (bankOff <= 48 || recBytes < 7548 || bankOff + maxSlots * recBytes > raw.size) {
                throw IllegalStateException("Offsets de banco NAM fuera de rango en $htmlName; se abortó para proteger tus NAMs.")
            }
            for ((slot, recRaw) in namRecords) {
                if (slot in 0 until maxSlots && (recRaw.size == 7548 || recRaw.size == recBytes)) {
                    val dst = bankOff + slot * recBytes
                    for (k in 0 until recBytes) raw[dst + k] = 0
                    System.arraycopy(recRaw, 0, raw, dst, recRaw.size)
                    preserved++
                }
            }
            if (preserved == 0) {
                throw IllegalStateException("No se pudo inyectar ninguna captura NAM en $htmlName; se abortó para no borrar tus NAMs.")
            }
            var ck = 0
            for (i in 48 until raw.size) ck = (ck + (raw[i].toInt() and 0xFF)) and 0xFF
            raw[14] = ck.toByte()
        }

        val binName = htmlName.replace(Regex("\\.html$", RegexOption.IGNORE_CASE), if (preserved > 0) "_with_NAMs.bin" else ".bin")
        return inspectFrmwImage(raw, binName) to preserved
    }

    private fun fetchLatestStockImage(onMsg: (String) -> Unit): FrmwImage {
        val cacheDir = File(context.cacheDir, "fw_cache").apply { mkdirs() }
        onMsg("Consultando catálogo oficial en valeton.net...")
        val wpfdRaw = String(httpGetBytes(VALETON_WPFD_URL, 25_000), Charsets.UTF_8)
        val wpfd = JSONObject(wpfdRaw)
        val files = wpfd.optJSONArray("files") ?: JSONArray()
        var bestTitle: String? = null
        var bestLink: String? = null
        var bestVer: List<Int> = listOf(0)
        for (i in 0 until files.length()) {
            val f = files.optJSONObject(i) ?: continue
            val title = f.optString("post_title", "")
            val link = f.optString("linkdownload", "")
            if (title.contains("GP-200", true) && title.contains("Firmware", true) &&
                !title.contains("LT", true) && !title.contains("JR", true) && link.startsWith("http")
            ) {
                val vt = parseVersionTuple(title)
                if (bestLink == null || compareVersionTuples(vt, bestVer) > 0) {
                    bestTitle = title
                    bestLink = link
                    bestVer = vt
                }
            }
        }
        val verTag = bestVer.joinToString(".")
        val cachedBin = File(cacheDir, "GP-200_Stock_V$verTag.bin")
        if (bestLink == null) {
            val fallback = cacheDir.listFiles()?.firstOrNull { it.name.startsWith("GP-200_Stock_") && it.name.endsWith(".bin") }
            if (fallback != null && fallback.isFile) {
                onMsg("Usando ${fallback.name} guardado en caché local...")
                return inspectFrmwImage(fallback.readBytes(), fallback.name)
            }
            throw IllegalStateException("No se encontró el firmware Stock GP-200 en valeton.net. Podés cargar el .bin localmente.")
        }
        if (cachedBin.isFile && cachedBin.length() > 1_000_000L) {
            onMsg("Verificando ${cachedBin.name} en caché local...")
            return inspectFrmwImage(cachedBin.readBytes(), cachedBin.name)
        }

        onMsg("Descargando ${bestTitle ?: "Stock oficial"} desde valeton.net...")
        val zipBytes = httpGetBytes(bestLink, 90_000) { got, total ->
            val denom = if (total > 0L) total else 7_000_000L
            val frac = (got.toDouble() / denom.toDouble()).coerceIn(0.0, 1.0)
            val pct = kotlin.math.round((2.0 + frac * 15.0) * 10.0) / 10.0
            val mbGot = "%.1f".format(got / 1_048_576.0)
            val mbTot = if (total > 0L) " / %.1f MB".format(total / 1_048_576.0) else " MB"
            updateState { put("phase", "downloading"); put("percent", pct); put("message", "Descargando Stock Valeton · $mbGot$mbTot") }
        }
        var binBytes: ByteArray? = null
        var binName = cachedBin.name
        if (zipBytes.size >= 4 && zipBytes[0] == 'F'.code.toByte() && zipBytes[1] == 'R'.code.toByte()) {
            binBytes = zipBytes
        } else {
            ZipInputStream(ByteArrayInputStream(zipBytes)).use { zis ->
                while (true) {
                    val e = zis.nextEntry ?: break
                    val nm = File(e.name).name
                    if (!e.isDirectory && nm.endsWith(".bin", true) && !nm.startsWith(".")) {
                        binBytes = zis.readBytes()
                        binName = nm
                        break
                    }
                }
            }
        }
        val finalBin = binBytes ?: throw IllegalStateException("El archivo ZIP de Valeton no contiene un .bin válido.")
        val img = inspectFrmwImage(finalBin, binName)
        cachedBin.writeBytes(finalBin)
        return img
    }

    private fun fetchHostedFirmwareImage(key: String, onMsg: (String) -> Unit): FrmwImage {
        val k = key.trim().lowercase()
        val cacheDir = File(context.cacheDir, "fw_cache").apply { mkdirs() }
        var dlUrl = if (k == "gpforge") GPFORGE_FALLBACK_URL else GPSNAP_FALLBACK_URL
        var fileName = if (k == "gpforge") GPFORGE_FALLBACK_FILE else GPSNAP_FALLBACK_FILE
        var expectedSha = if (k == "gpforge") GPFORGE_FALLBACK_SHA256 else GPSNAP_FALLBACK_SHA256
        var version = if (k == "gpforge") "v38" else "v1.0.0"
        var label = if (k == "gpforge") "GP Forge v38 (8 Escenas · 2° Efecto · Split C/D · 96 efectos)" else "GP-Snap (Groove Gurus)"

        onMsg("Consultando catálogo oficial de $label...")
        try {
            val catRaw = String(httpGetBytes(HOSTED_FW_CATALOG_URL, 15_000), Charsets.UTF_8)
            val cat = JSONObject(catRaw)
            val entry = cat.optJSONObject(k) ?: cat.optJSONObject("firmwares")?.optJSONObject(k)
            if (entry != null) {
                entry.optString("url", "").trim().takeIf { it.startsWith("http") }?.let { dlUrl = it }
                entry.optString("filename", "").trim().takeIf { it.endsWith(".bin", true) }?.let { fileName = it }
                entry.optString("sha256", "").trim().lowercase().takeIf { it.length == 64 }?.let { expectedSha = it }
                entry.optString("version", "").trim().takeIf { it.isNotEmpty() }?.let { version = it }
                entry.optString("label", "").trim().takeIf { it.isNotEmpty() }?.let { label = it }
            }
        } catch (_: Exception) {
            // Si el manifiesto online no responde, usamos los valores verificados embebidos
        }

        val cachedBin = File(cacheDir, fileName)
        if (cachedBin.isFile && cachedBin.length() > 1_000_000L) {
            onMsg("Verificando $fileName en caché local...")
            val cachedBytes = cachedBin.readBytes()
            val actualSha = sha256Hex(cachedBytes)
            if (expectedSha.isEmpty() || actualSha == expectedSha) {
                return inspectFrmwImage(cachedBytes, fileName)
            }
        }

        onMsg("Descargando $label $version (~6.3 MB)...")
        val binBytes = httpGetBytes(dlUrl, 120_000) { got, total ->
            val denom = if (total > 0L) total else 6_600_000L
            val frac = (got.toDouble() / denom.toDouble()).coerceIn(0.0, 1.0)
            val pct = kotlin.math.round((2.0 + frac * 17.0) * 10.0) / 10.0
            val mbGot = "%.1f".format(got / 1_048_576.0)
            val mbTot = if (total > 0L) " / %.1f MB".format(total / 1_048_576.0) else " MB"
            updateState {
                put("phase", "downloading")
                put("percent", pct)
                put("message", "Descargando $label $version · $mbGot$mbTot")
            }
        }
        val actualSha = sha256Hex(binBytes)
        if (expectedSha.isNotEmpty() && actualSha != expectedSha) {
            throw IllegalStateException(
                "Error de integridad SHA-256 al descargar $fileName (recibido ${actualSha.take(12)} != esperado ${expectedSha.take(12)}). Reintentá con mejor conexión."
            )
        }
        updateState { put("phase", "preflight"); put("percent", 19.5); put("message", "Validando cabecera FRMW de $fileName...") }
        val img = inspectFrmwImage(binBytes, fileName)
        try { cachedBin.writeBytes(binBytes) } catch (_: Exception) {}
        return img
    }

    // ---- Public Start Entrypoints ----

    private fun enforcePreflightChecks() {
        val bat = getBatteryInfo()
        if (!bat.optBoolean("safe", true)) {
            val lv = bat.optInt("level", 0)
            throw IllegalStateException("Batería baja ($lv%). Por seguridad, cargá tu teléfono al menos al 25% antes de actualizar la GP-200.")
        }
        val usb = detectUsbMode()
        if (!usb.optBoolean("bootloaderReady") && !usb.optBoolean("normalReady")) {
            throw IllegalStateException("No se detecta ninguna Valeton GP-200 por cable USB-C OTG. Conectala en Modo Normal o Modo Update.")
        }
    }

    fun startFlashStaged(): JSONObject {
        val img = stagedImage ?: throw IllegalStateException("Primero elegí y validá un archivo .bin de GP-200.")
        enforcePreflightChecks()
        synchronized(stateLock) {
            if (active) throw IllegalStateException("Ya hay una actualización de firmware en curso.")
            active = true
            cancelRequested.set(false)
            resetIdleState()
            state.apply {
                put("running", true)
                put("phase", "preflight")
                put("percent", 2.0)
                put("filename", img.filename)
                put("imageSha256", img.sha256)
                put("message", "Preparando ${img.filename}...")
            }
        }
        Thread({ runAutoFlashWorker(img) }, "GP200-Android-Flasher").apply {
            isDaemon = true
            start()
        }
        return getStatus()
    }

    fun startAutoUpdate(target: String, preserveNams: Boolean): JSONObject {
        val t = target.trim().lowercase()
        if (t !in setOf("mod", "gpforge", "gpsnap", "stock")) {
            throw IllegalArgumentException("Destino inválido ('$t'). Usá 'mod', 'gpforge', 'gpsnap', 'stock' o cargá un archivo .bin local.")
        }
        enforcePreflightChecks()
        val initMsg = when (t) {
            "mod" -> "Buscando última versión de Goaltoday Mod..."
            "gpforge" -> "Preparando descarga directa de GP Forge (Neural-style)..."
            "gpsnap" -> "Preparando descarga directa de GP-Snap (Groove Gurus)..."
            else -> "Buscando Stock oficial Valeton..."
        }
        synchronized(stateLock) {
            if (active) throw IllegalStateException("Ya hay una actualización de firmware en curso.")
            active = true
            cancelRequested.set(false)
            resetIdleState()
            state.apply {
                put("running", true)
                put("phase", "downloading")
                put("percent", 2.0)
                put("message", initMsg)
            }
        }
        Thread({
            val wakeLock = acquireSafetyLocks()
            try {
                val onMsg: (String) -> Unit = { m ->
                    if (cancelRequested.get()) throw IllegalStateException("Actualización cancelada por el usuario.")
                    updateState { put("phase", "downloading"); put("message", m) }
                }
                val (img, preserved) = when (t) {
                    "mod" -> fetchLatestGoaltodayImage(preserveNams, onMsg)
                    "gpforge" -> fetchHostedFirmwareImage("gpforge", onMsg) to 0
                    "gpsnap" -> fetchHostedFirmwareImage("gpsnap", onMsg) to 0
                    else -> fetchLatestStockImage(onMsg) to 0
                }
                if (cancelRequested.get()) throw IllegalStateException("Actualización cancelada antes de escribir en la GP-200.")
                updateState {
                    put("filename", img.filename)
                    put("imageSha256", img.sha256)
                    put(
                        "message",
                        "Imagen lista: ${img.filename}" +
                            (if (preserved > 0) " ($preserved NAMs conservados)" else "") +
                            ". Pasando a Modo Update..."
                    )
                }
                runFlashCoreWithGuards(img)
            } catch (e: Exception) {
                failState(e.message ?: "Error preparando firmware.")
            } finally {
                releaseSafetyLocks(wakeLock)
                active = false
            }
        }, "GP200-Android-AutoUpdater").apply {
            isDaemon = true
            start()
        }
        return getStatus()
    }

    private fun acquireSafetyLocks(): PowerManager.WakeLock? {
        onKeepScreenOn(true)
        WifiKeepAliveService.startForFlash(context)
        return try {
            val pm = context.getSystemService(Context.POWER_SERVICE) as? PowerManager
            pm?.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "LiveStudio:Gp200FlashLock")?.apply {
                setReferenceCounted(false)
                acquire(15 * 60 * 1000L)
            }
        } catch (_: Exception) { null }
    }

    private fun releaseSafetyLocks(wl: PowerManager.WakeLock?) {
        try { if (wl?.isHeld == true) wl.release() } catch (_: Exception) {}
        WifiKeepAliveService.stopForFlash(context)
        onKeepScreenOn(false)
    }

    private fun failState(msg: String) {
        updateState {
            put("running", false)
            put("phase", "error")
            put("completed", false)
            put("error", msg)
            put("message", msg)
        }
    }

    private fun runAutoFlashWorker(img: FrmwImage) {
        val wl = acquireSafetyLocks()
        try {
            runFlashCoreWithGuards(img)
        } catch (e: Exception) {
            failState(e.message ?: "Error durante la actualización.")
        } finally {
            releaseSafetyLocks(wl)
            active = false
        }
    }

    @Suppress("DEPRECATION")
    private fun findNormalMidiDevice(): MidiDeviceInfo? {
        val mm = midiManager ?: return null
        val all = try { mm.devices?.toList() ?: emptyList() } catch (_: Exception) { emptyList() }
        val usbMids = all.filter {
            it.type == MidiDeviceInfo.TYPE_USB &&
                it.inputPortCount > 0 && it.outputPortCount > 0
        }
        return usbMids.firstOrNull { d ->
            val s = (d.properties.getString(MidiDeviceInfo.PROPERTY_PRODUCT) ?: "") + " " +
                (d.properties.getString(MidiDeviceInfo.PROPERTY_MANUFACTURER) ?: "") + " " +
                (d.properties.getString(MidiDeviceInfo.PROPERTY_NAME) ?: "")
            (s.contains("GP-200", true) || s.contains("Valeton", true) || s.contains("Hotone", true)) &&
                !s.contains("Update", true) && !s.contains("Boot", true)
        } ?: usbMids.singleOrNull()
    }

    private fun isBootloaderPresent(): Boolean =
        usbManager?.deviceList?.values?.any { it.vendorId == VALETON_VID && it.productId == PID_BOOT } == true

    private fun isNormalPresent(): Boolean =
        usbManager?.deviceList?.values?.any { it.vendorId == VALETON_VID && it.productId == PID_NORMAL } == true

    private fun waitBriefModeSwitch(timeoutMs: Long = 2600L): Boolean {
        val deadline = SystemClock.elapsedRealtime() + timeoutMs
        while (SystemClock.elapsedRealtime() < deadline) {
            if (isBootloaderPresent() || !isNormalPresent()) return true
            Thread.sleep(120)
        }
        return isBootloaderPresent() || !isNormalPresent()
    }

    private fun triggerBootloaderFromNormal() {
        if (isBootloaderPresent()) return

        // 1. If editor MIDI session is already open, send the 2 official Valeton SysEx frames first
        if (usbMidi.isConnected) {
            val sent = try { usbMidi.sendBootloaderTriggerFrames() } catch (_: Exception) { false }
            if (sent) Thread.sleep(280)
            try { usbMidi.disconnect() } catch (_: Exception) {}
            if (sent && waitBriefModeSwitch(2600L)) return
        }

        // 2. Direct Android MidiManager open on 84EF:002A (no full editor handshake needed!)
        val normMidi = findNormalMidiDevice()
        if (normMidi != null) {
            try {
                MidiManagerBootloaderSession(normMidi).use { s ->
                    s.open()
                    s.writeFrame(PKT_ENTER_BOOT_1)
                    Thread.sleep(100)
                    s.writeFrame(PKT_ENTER_BOOT_2)
                    Thread.sleep(320)
                }
                if (waitBriefModeSwitch(2800L)) return
            } catch (_: Exception) {}
        }

        // 3. Final fallback: direct USB Bulk session on 84EF:002A
        val normDev = usbManager?.deviceList?.values?.firstOrNull { it.vendorId == VALETON_VID && it.productId == PID_NORMAL } ?: return
        Thread.sleep(150)
        try {
            UsbBootloaderSession(normDev).use { s ->
                s.open()
                s.writeFrame(PKT_ENTER_BOOT_1)
                Thread.sleep(100)
                s.writeFrame(PKT_ENTER_BOOT_2)
                Thread.sleep(260)
            }
        } catch (_: Exception) {}
    }

    private fun waitForBootloaderDevice(): UsbDevice {
        val autoDeadline = SystemClock.elapsedRealtime() + 12_000L
        while (SystemClock.elapsedRealtime() < autoDeadline) {
            if (cancelRequested.get()) throw IllegalStateException("Cancelado antes de entrar a Modo Update.")
            val hit = usbManager?.deviceList?.values?.firstOrNull { it.vendorId == VALETON_VID && it.productId == PID_BOOT }
            if (hit != null) {
                Thread.sleep(900)
                return hit
            }
            Thread.sleep(160)
        }
        updateState {
            put("phase", "waiting_bootloader")
            put(
                "message",
                "La pedalera no pasó sola a Modo Update. Apagala, mantené los 2 footswitches centrales superiores + PARA y prendela (continuará sola)..."
            )
        }
        val manualDeadline = SystemClock.elapsedRealtime() + 90_000L
        while (SystemClock.elapsedRealtime() < manualDeadline) {
            if (cancelRequested.get()) throw IllegalStateException("Cancelado mientras esperaba el Modo Update.")
            val hit = usbManager?.deviceList?.values?.firstOrNull { it.vendorId == VALETON_VID && it.productId == PID_BOOT }
            if (hit != null) {
                Thread.sleep(450)
                return hit
            }
            Thread.sleep(280)
        }
        throw IllegalStateException("No se detectó la GP-200 en Modo Update (84EF:002B) a tiempo.")
    }

    private fun runFlashCoreWithGuards(image: FrmwImage) {
        var bootDev = usbManager?.deviceList?.values?.firstOrNull { it.vendorId == VALETON_VID && it.productId == PID_BOOT }
        if (bootDev == null) {
            updateState(forcePush = true) {
                put("phase", "entering_bootloader")
                put("percent", 20.0)
                put("message", "Reiniciando GP-200 en Modo Update automáticamente...")
            }
            triggerBootloaderFromNormal()
            bootDev = waitForBootloaderDevice()
        } else {
            try { usbMidi.disconnect() } catch (_: Exception) {}
            Thread.sleep(150)
        }

        fun checkCancel() {
            if (cancelRequested.get()) {
                throw IllegalStateException(
                    "Flasheo cancelado antes del reinicio (0x09). Reiniciá la GP-200 en Modo Update (2 footswitches centrales + PARA) para reintentar."
                )
            }
        }

        updateState(forcePush = true) {
            put("phase", "identity")
            put("percent", 22.0)
            put("message", "Conectando con el bootloader GP-200 (84EF:002B)...")
        }
        val (verifiedSession, ident) = openVerifiedBootloaderSession(bootDev)
        verifiedSession.use { io ->
            fun expectReply(desc: String, timeoutMs: Long = ACTION_TIMEOUT_MS): ByteArray {
                val reply = io.readFrame(timeoutMs)
                    ?: throw IllegalStateException("Timeout esperando respuesta en $desc (${io.transportName}).")
                if (!isSafeFrame(reply)) {
                    throw IllegalStateException("Frame SysEx malformado en $desc (${reply.size}B).")
                }
                if (reply.contentEquals(PKT_GLOBAL_ERROR)) {
                    throw IllegalStateException("La GP-200 devolvió error global (F0 7E 48 06 F7) en $desc.")
                }
                return reply
            }

            // Phase 0: Identity already verified by openVerifiedBootloaderSession
            if (!ident.productRaw.contentEquals(image.productRaw)) {
                throw IllegalStateException("Modelo incompatible: bootloader='${ident.product}', archivo='${image.model}'.")
            }
            val chunk = ident.chunkBytes
            val secCounts = WIRE_SECTIONS.map { (_, slot, _) -> ceil(image.sections[slot].length.toDouble() / chunk).toInt() }
            val totalBlocks = secCounts.sum()
            updateState(forcePush = true) {
                put("phase", "identity")
                put("transport", io.transportName)
                put("bootloaderProduct", ident.product)
                put("bootloaderVersion", ident.version)
                put("chunkBytes", chunk)
                put("totalBlocks", totalBlocks)
                put("blocksSent", 0)
                put("percent", 25.0)
                put("message", "Bootloader listo (${io.transportName} · ${ident.version})...")
            }

            // Phases 1..4: Sequential 4-section transfer
            var sentBlocks = 0
            val tStart = SystemClock.elapsedRealtime()
            for ((secIdx, triple) in WIRE_SECTIONS.withIndex()) {
                checkCancel()
                val (selector, rawSlot, secLabel) = triple
                val sec = image.sections[rawSlot]
                val blockCount = secCounts[secIdx]
                updateState(forcePush = true) {
                    put("phase", "section_setup")
                    put("sectionIndex", secIdx + 1)
                    put("sectionLabel", secLabel)
                    put("message", "Preparando $secLabel ($blockCount bloques)...")
                }

                // Step A: Announcement (0x0B) + silent gap (>= 35ms)
                io.writeFrame(image.announcement)
                val unsolicited = io.readFrame(ANNOUNCEMENT_GAP_MS)
                if (unsolicited != null) {
                    throw IllegalStateException("Tráfico inesperado tras anuncio 0x0B en sección ${secIdx + 1}.")
                }

                // Step B: Section request
                io.writeFrame(buildSectionRequest(selector))
                val reqReply = expectReply("SectionRequest 0x%02X".format(selector))
                if (reqReply.size < 6 || (reqReply[4].toInt() and 0xFF) == 0x7E) {
                    throw IllegalStateException("Sección ${secIdx + 1} rechazada por el bootloader.")
                }

                // Step C: Descriptor
                io.writeFrame(buildDescriptor(sec.length, blockCount))
                val descReply = expectReply("Descriptor sección ${secIdx + 1}")
                if (descReply.size < 6 || (descReply[4].toInt() and 0xFF) != 0x7F) {
                    throw IllegalStateException("Descriptor rechazado en sección ${secIdx + 1}.")
                }

                // Step D: Data blocks with 1-block CPU lookahead pipelining & zero-GC reusable buffers
                updateState(forcePush = true) { put("phase", "flashing"); put("message", "Grabando $secLabel...") }
                try { Process.setThreadPriority(Process.THREAD_PRIORITY_DISPLAY) } catch (_: Exception) {}
                val pktLen = 5 + chunk * 2 + 3
                var curPkt = ByteArray(pktLen)
                var nextPkt = ByteArray(pktLen)
                val secEnd = sec.fileOff + sec.length
                if (blockCount > 0) {
                    fillBlockPacketInto(curPkt, 0, chunk, image.raw, sec.fileOff, minOf(chunk, sec.length))
                }
                for (cursor in 0 until blockCount) {
                    if ((cursor and 63) == 0) checkCancel()
                    io.writeFrame(curPkt)
                    // Build block (cursor + 1) WHILE GP-200 writes Flash & returns ACK for block (cursor)
                    val nxt = cursor + 1
                    if (nxt < blockCount) {
                        val nOff = sec.fileOff + nxt * chunk
                        fillBlockPacketInto(nextPkt, nxt, chunk, image.raw, nOff, minOf(chunk, secEnd - nOff))
                    }
                    val blkReply = expectReply("Bloque ${cursor + 1}/$blockCount (sección ${secIdx + 1})")
                    if (!blkReply.contentEquals(PKT_ACK) && (blkReply.size < 6 || (blkReply[4].toInt() and 0xFF) != 0x7F)) {
                        val stB = if (blkReply.size >= 5) (blkReply[4].toInt() and 0xFF) else -1
                        throw IllegalStateException(
                            "Bloque ${cursor + 1}/$blockCount rechazado (status=0x%02X). Transferencia detenida.".format(stB)
                        )
                    }
                    val tmp = curPkt; curPkt = nextPkt; nextPkt = tmp
                    sentBlocks++
                    if (sentBlocks == totalBlocks || (sentBlocks and 63) == 0) {
                        val elapsedSec = maxOf(0.001, (SystemClock.elapsedRealtime() - tStart) / 1000.0)
                        val rate = sentBlocks / elapsedSec
                        val eta = if (rate > 0.0) ((totalBlocks - sentBlocks) / rate).toInt() else 0
                        val flashPct = (sentBlocks.toDouble() / totalBlocks.coerceAtLeast(1))
                        val pct = kotlin.math.round((25.0 + flashPct * 71.0) * 10.0) / 10.0
                        updateState {
                            put("blocksSent", sentBlocks)
                            put("percent", pct)
                            put("blocksPerSec", kotlin.math.round(rate * 10.0) / 10.0)
                            put("etaSec", eta)
                            put("message", "$secLabel · bloque $sentBlocks/$totalBlocks")
                        }
                    }
                }

                // Step E: Section Terminator (0x05 7B)
                io.writeFrame(PKT_SECTION_TERMINATOR)
                val termReply = expectReply("Terminador sección ${secIdx + 1}")
                if (termReply.size < 6 || (termReply[4].toInt() and 0xFF) != 0x7F) {
                    throw IllegalStateException("Terminador rechazado en sección ${secIdx + 1}.")
                }
            }

            // Phase 5: Terminal Query (0x07)
            updateState(forcePush = true) {
                put("phase", "finalizing")
                put("blocksSent", sentBlocks)
                put("percent", 97.0)
                put("etaSec", 0)
                put("message", "Confirmando integridad en la GP-200...")
            }
            io.writeFrame(PKT_TERMINAL_QUERY)
            val termDeadline = SystemClock.elapsedRealtime() + ACTION_TIMEOUT_MS
            var got07 = false
            while (SystemClock.elapsedRealtime() < termDeadline) {
                val rem = maxOf(50L, termDeadline - SystemClock.elapsedRealtime())
                val frame = expectReply("Consulta final (0x07)", rem)
                val op = frame[3].toInt() and 0xFF
                if (op != 0x03 && op != 0x07) {
                    throw IllegalStateException("Respuesta inesperada tras 0x07 (opcode=0x%02X).".format(op))
                }
                if (op == 0x07) {
                    got07 = true
                    break
                }
            }
            if (!got07) throw IllegalStateException("No llegó confirmación final 0x07 del bootloader.")

            // Phase 6: Finish & Reboot (0x09)
            updateState(forcePush = true) {
                put("phase", "rebooting")
                put("percent", 98.5)
                put("message", "Reiniciando GP-200...")
            }
            io.writeFrame(PKT_FINISH_REBOOT)
        }

        // Wait for Normal Mode (84EF:002A) return
        updateState(forcePush = true) {
            put("phase", "waiting_reboot")
            put("percent", 99.0)
            put("message", "¡Escritura 100% completa! Esperando que la GP-200 reinicie en Modo Normal...")
        }
        var reconnected = false
        val waitEnd = SystemClock.elapsedRealtime() + 25_000L
        while (SystemClock.elapsedRealtime() < waitEnd) {
            if (usbManager?.deviceList?.values?.any { it.vendorId == VALETON_VID && it.productId == PID_NORMAL } == true) {
                reconnected = true
                break
            }
            Thread.sleep(300)
        }

        val finalMsg = if (reconnected) {
            "¡Actualización completada! La GP-200 ya reinició en Modo Normal. Reconectá desde el encabezado."
        } else {
            "¡Actualización enviada al 100%! Si no reinició sola en unos segundos, apagala y prendela normalmente."
        }
        updateState(forcePush = true) {
            put("running", false)
            put("phase", "done")
            put("percent", 100.0)
            put("completed", true)
            put("reconnectedNormal", reconnected)
            put("error", JSONObject.NULL)
            put("message", finalMsg)
        }
    }
}
