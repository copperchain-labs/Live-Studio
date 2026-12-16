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
import android.os.Build
import android.os.Handler
import android.os.Looper
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicInteger

/**
 * Dual-Engine Direct USB-OTG MIDI driver for Valeton GP-200 on Android (no PC required!).
 *
 * Engine 1 (Primary — exact proven v1.7.0 path): Android MidiManager with full-frame SysEx send
 *   and zero-popup kernel snd-usb-audio driver.
 *
 * Engine 2 (Fallback): Direct Android UsbManager USB-MIDI 1.0 Bulk/Int transport (4-byte Event Packets,
 *   64-byte packet reader) for phones whose MidiManager doesn't enumerate composite USB Audio+MIDI devices.
 */
class Gp200UsbMidi(private val context: Context) {

    companion object {
        private val MAGIC = byteArrayOf(0x21, 0x25, 0x7E, 0x47, 0x50, 0x2D, 0x32)
        private const val VALETON_VID = 0x84EF
        private const val GP200_PID_NORMAL = 0x002A
        private const val GP200_PID_BOOT = 0x002B
        private const val USB_ID_OFFSET = 100_000
        private const val ACTION_USB_PERM = "com.gp200.modstudio.USB_PERMISSION"
    }

    private val usbManager: UsbManager? = context.getSystemService(Context.USB_SERVICE) as? UsbManager
    private val midiManager: MidiManager? = context.getSystemService(Context.MIDI_SERVICE) as? MidiManager
    private val mainHandler = Handler(Looper.getMainLooper())
    private val ioLock = java.util.concurrent.locks.ReentrantLock()

    // Engine 1: Android MidiManager state (proven v1.7.0 path)
    @Volatile private var midiDevice: MidiDevice? = null
    @Volatile private var inPort: MidiInputPort? = null
    @Volatile private var outPort: MidiOutputPort? = null

    // Engine 2: Direct UsbManager Bulk fallback state
    @Volatile private var usbConn: UsbDeviceConnection? = null
    @Volatile private var usbIntf: UsbInterface? = null
    @Volatile private var usbEpOut: UsbEndpoint? = null
    @Volatile private var usbEpIn: UsbEndpoint? = null
    private val usbRxRunning = AtomicBoolean(false)
    @Volatile private var usbRxThread: Thread? = null

    @Volatile var connectedName: String = ""
        private set
    @Volatile var connectedEngine: String = ""
        private set

    // Live TX/RX diagnostics counters for instant troubleshooting
    private val txFrameCount = AtomicInteger(0)
    private val rxByteCount = AtomicInteger(0)
    private val rxSysexCount = AtomicInteger(0)
    private val rxValidFrameCount = AtomicInteger(0)
    @Volatile private var lastTraceNote: String = "sin intentos aún"

    // SysEx RX stream & chunk reassembler
    private val rxLock = Object()
    private var inSysex = false
    private val sysexBuf = ByteArrayOutputStream(2048)
    private var asmCmd = -1
    private var asmTotal = 0
    private var asmBuf: ByteArray? = null
    private var asmReceived = 0
    private var lastCompletedCmd = -1
    private var lastCompletedPayload: ByteArray? = null
    private var lastCompletedWasPartial = false

    // Cached active preset mirror for fast writes
    private var activeSlot = 0
    private var activeTempo = 120
    private var activeVol = 50
    private var activeName = "GP-200 USB"
    private var activeChainRaw = ByteArray(16).apply {
        this[2] = 5; this[3] = 7
        for (i in 0 until 11) this[4 + i] = i.toByte()
    }
    private val activeCodes = IntArray(11)
    private val activeEnabled = BooleanArray(11)
    private val activeParams = Array(11) { FloatArray(15) }
    private var usbCapabilities = 0
    private var usbCabMap: IntArray? = null
    private val usbUserIrs = Array(20) { i -> Triple(i, 1, "") }
    private val usbNamSlots = Array(32) { i -> Pair(false, "") }
    private var mxeNonceSeq = 1001

    val isConnected: Boolean
        get() = (inPort != null && outPort != null) || (usbConn != null && usbEpOut != null && usbEpIn != null)

    private fun findUsbMidiEndpoints(dev: UsbDevice): Triple<UsbInterface, UsbEndpoint, UsbEndpoint>? {
        // 1. Standard USB Audio Class (1) + MIDI Streaming Subclass (3), preferring altSetting 0 (MIDI 1.0!)
        for (preferAlt0 in listOf(true, false)) {
            for (i in 0 until dev.interfaceCount) {
                val intf = dev.getInterface(i)
                if (preferAlt0 && intf.alternateSetting != 0) continue
                if (intf.interfaceClass == UsbConstants.USB_CLASS_AUDIO && intf.interfaceSubclass == 3) {
                    val pair = extractBulkPair(intf)
                    if (pair != null) return Triple(intf, pair.first, pair.second)
                }
            }
        }
        // 2. Fallback for Valeton VID: any interface with Bulk/Int OUT + IN pair
        if (dev.vendorId == VALETON_VID && dev.productId == GP200_PID_NORMAL) {
            for (i in 0 until dev.interfaceCount) {
                val intf = dev.getInterface(i)
                val pair = extractBulkPair(intf)
                if (pair != null) return Triple(intf, pair.first, pair.second)
            }
        }
        return null
    }

    private fun extractBulkPair(intf: UsbInterface): Pair<UsbEndpoint, UsbEndpoint>? {
        for (pass in 0..1) {
            var outEp: UsbEndpoint? = null
            var inEp: UsbEndpoint? = null
            val wantedType = if (pass == 0) UsbConstants.USB_ENDPOINT_XFER_BULK else UsbConstants.USB_ENDPOINT_XFER_INT
            for (e in 0 until intf.endpointCount) {
                val ep = intf.getEndpoint(e)
                if (ep.type == wantedType) {
                    if (ep.direction == UsbConstants.USB_DIR_OUT && outEp == null) outEp = ep
                    if (ep.direction == UsbConstants.USB_DIR_IN && inEp == null) inEp = ep
                }
            }
            if (outEp != null && inEp != null) return outEp to inEp
        }
        return null
    }

    private fun listMidiManagerDevices(): List<MidiDeviceInfo> {
        val mgr = midiManager ?: return emptyList()
        val seen = LinkedHashMap<Int, MidiDeviceInfo>()
        // Legacy mgr.devices first (exact v1.7.0 order), then API 33+ BYTE_STREAM
        @Suppress("DEPRECATION")
        try {
            for (info in mgr.devices) {
                if (info.inputPortCount > 0 && info.outputPortCount > 0) seen[info.id] = info
            }
        } catch (_: Exception) {}
        if (Build.VERSION.SDK_INT >= 33) {
            try {
                for (info in mgr.getDevicesForTransport(MidiManager.TRANSPORT_MIDI_BYTE_STREAM)) {
                    if (info.inputPortCount > 0 && info.outputPortCount > 0) seen.putIfAbsent(info.id, info)
                }
            } catch (_: Exception) {}
        }
        return seen.values.toList()
    }

    fun diagnostics(): String {
        val sb = StringBuilder()
        val mDevs = listMidiManagerDevices()
        val uDevs = usbManager?.deviceList?.values?.toList() ?: emptyList()
        sb.append("Android MIDI: ").append(mDevs.size).append(" puerto(s) · USB Host: ").append(uDevs.size).append(" disp.")
        for (m in mDevs) {
            val nm = m.properties.getString(MidiDeviceInfo.PROPERTY_NAME)
                ?: m.properties.getString(MidiDeviceInfo.PROPERTY_PRODUCT)
                ?: "MIDI #${m.id}"
            sb.append("\n• MIDI #%d: %s (in=%d, out=%d)".format(m.id, nm, m.inputPortCount, m.outputPortCount))
        }
        for (d in uDevs) {
            val ifDesc = (0 until d.interfaceCount).joinToString(",") { idx ->
                val inf = d.getInterface(idx)
                "c${inf.interfaceClass}/s${inf.interfaceSubclass}/a${inf.alternateSetting}(ep=${inf.endpointCount})"
            }
            sb.append("\n• USB %04X:%04X %s · perm=%s · [%s]".format(
                d.vendorId, d.productId, (d.productName ?: "").trim(),
                usbManager?.hasPermission(d) == true, ifDesc
            ))
        }
        sb.append("\n• Trace: ").append(lastTraceNote)
            .append(" | tx=").append(txFrameCount.get())
            .append(" rxB=").append(rxByteCount.get())
            .append(" syx=").append(rxSysexCount.get())
            .append(" ok=").append(rxValidFrameCount.get())
        return sb.toString()
    }

    fun listDevices(): JSONArray {
        val arr = JSONArray()

        // 1. Android MidiManager devices FIRST (exact proven v1.7.0 driver, zero popup!)
        for (info in listMidiManagerDevices()) {
            val props = info.properties
            val name = props.getString(MidiDeviceInfo.PROPERTY_NAME)
                ?: props.getString(MidiDeviceInfo.PROPERTY_PRODUCT)
                ?: "USB MIDI #${info.id}"
            val isGp = name.contains("GP-200", true) || name.contains("GP200", true) || name.contains("VALETON", true)
            arr.put(JSONObject().apply {
                put("id", info.id)
                put("name", "$name (MIDI)")
                put("isGp200", isGp)
                put("engine", "midi-mgr")
            })
        }

        // 2. Direct UsbManager devices (shown as secondary option / fallback if MidiManager missed it)
        usbManager?.deviceList?.values?.forEach { dev ->
            val isValeton = dev.vendorId == VALETON_VID
            val isBoot = isValeton && dev.productId == GP200_PID_BOOT
            val hasMidi = findUsbMidiEndpoints(dev) != null
            if (isValeton || hasMidi) {
                val prod = (dev.productName ?: "").trim()
                val mfr = (dev.manufacturerName ?: "").trim()
                val label = when {
                    isBoot -> "Valeton GP-200 (Modo Bootloader — reiniciá normal)"
                    prod.isNotEmpty() -> "$prod (USB Directo)"
                    isValeton -> "Valeton GP-200 (USB Directo)"
                    mfr.isNotEmpty() -> "$mfr USB-MIDI (Directo)"
                    else -> "USB-MIDI %04X:%04X".format(dev.vendorId, dev.productId)
                }
                arr.put(JSONObject().apply {
                    put("id", USB_ID_OFFSET + dev.deviceId)
                    put("name", label)
                    put("isGp200", isValeton && !isBoot)
                    put("isBootloader", isBoot)
                    put("engine", "usb-bulk")
                    put("hasPermission", usbManager.hasPermission(dev))
                })
            }
        }
        return arr
    }

    private fun requestUsbPermissionSync(mgr: UsbManager, dev: UsbDevice): Boolean {
        if (mgr.hasPermission(dev)) return true
        val latch = CountDownLatch(1)
        var granted = false
        val receiver = object : BroadcastReceiver() {
            override fun onReceive(c: Context?, intent: Intent?) {
                if (intent?.action == ACTION_USB_PERM) {
                    granted = intent.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false) || mgr.hasPermission(dev)
                    latch.countDown()
                }
            }
        }
        val filter = IntentFilter(ACTION_USB_PERM)
        try {
            if (Build.VERSION.SDK_INT >= 33) {
                context.registerReceiver(receiver, filter, Context.RECEIVER_EXPORTED)
            } else {
                @Suppress("UnspecifiedRegisterReceiverFlag")
                context.registerReceiver(receiver, filter)
            }
            val permIntent = Intent(ACTION_USB_PERM).setPackage(context.packageName)
            val flags = PendingIntent.FLAG_UPDATE_CURRENT or
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) PendingIntent.FLAG_MUTABLE else 0
            val pi = PendingIntent.getBroadcast(context, 0, permIntent, flags)
            mgr.requestPermission(dev, pi)
            val deadline = System.currentTimeMillis() + 20_000L
            while (System.currentTimeMillis() < deadline) {
                if (mgr.hasPermission(dev)) { granted = true; break }
                if (latch.await(250, TimeUnit.MILLISECONDS)) break
            }
        } catch (_: Exception) {
        } finally {
            try { context.unregisterReceiver(receiver) } catch (_: Exception) {}
        }
        return granted || mgr.hasPermission(dev)
    }

    private fun connectMidiManagerLocked(target: MidiDeviceInfo): Pair<Boolean, String> {
        val mgr = midiManager ?: return false to "Este Android no soporta MIDI por USB."
        val latch = CountDownLatch(1)
        var opened: MidiDevice? = null
        mgr.openDevice(target, { dev ->
            opened = dev
            latch.countDown()
        }, mainHandler)

        if (!latch.await(4, TimeUnit.SECONDS) || opened == null) {
            lastTraceNote = "MidiManager openDevice timeout/null (#${target.id})"
            return false to "No se pudo abrir el puerto USB-MIDI de la GP-200."
        }
        val dev = opened!!
        val inPortNum = target.ports.firstOrNull { it.type == MidiDeviceInfo.PortInfo.TYPE_INPUT }?.portNumber ?: 0
        val outPortNum = target.ports.firstOrNull { it.type == MidiDeviceInfo.PortInfo.TYPE_OUTPUT }?.portNumber ?: 0
        val inp = dev.openInputPort(inPortNum)
        val outp = dev.openOutputPort(outPortNum)
        if (inp == null || outp == null) {
            try { inp?.close() } catch (_: Exception) {}
            try { outp?.close() } catch (_: Exception) {}
            try { dev.close() } catch (_: Exception) {}
            lastTraceNote = "MidiManager port busy (in=$inPortNum out=$outPortNum)"
            return false to "Puerto MIDI ocupado en la GP-200."
        }
        outp.connect(object : MidiReceiver() {
            override fun onSend(msg: ByteArray, offset: Int, count: Int, timestamp: Long) {
                feedMidiBytes(msg, offset, count)
            }
        })
        midiDevice = dev
        inPort = inp
        outPort = outp
        connectedEngine = "midi-mgr"
        connectedName = target.properties.getString(MidiDeviceInfo.PROPERTY_NAME)
            ?: target.properties.getString(MidiDeviceInfo.PROPERTY_PRODUCT)
            ?: "Valeton GP-200 USB"
        lastTraceNote = "MidiManager abierto (#${target.id} in=$inPortNum out=$outPortNum)"
        return true to "Conectado directo por USB a $connectedName"
    }

    private fun connectUsbBulkLocked(dev: UsbDevice): Pair<Boolean, String> {
        val mgr = usbManager ?: return false to "Este teléfono no expone UsbManager."
        if (dev.vendorId == VALETON_VID && dev.productId == GP200_PID_BOOT) {
            lastTraceNote = "GP-200 en Bootloader 84EF:002B"
            return false to "La GP-200 está en Modo Bootloader/Update. Apagala y prendela normal para editar."
        }
        val epTriple = findUsbMidiEndpoints(dev)
            ?: run {
                lastTraceNote = "USB %04X:%04X sin endpoints MIDI".format(dev.vendorId, dev.productId)
                return false to "El dispositivo USB (%04X:%04X) no expuso endpoints MIDI compatibles.".format(dev.vendorId, dev.productId)
            }

        if (!requestUsbPermissionSync(mgr, dev)) {
            lastTraceNote = "Permiso USB denegado"
            return false to "Permiso USB denegado. Tocá 'Conectar' nuevamente y aceptá el diálogo de Android."
        }
        val conn = mgr.openDevice(dev)
            ?: run {
                lastTraceNote = "openDevice() devolvió null"
                return false to "No se pudo abrir la conexión USB OTG con la GP-200."
            }

        val (intf, epOut, epIn) = epTriple
        if (!conn.claimInterface(intf, true)) {
            try { conn.close() } catch (_: Exception) {}
            lastTraceNote = "claimInterface(${intf.id}) falló"
            return false to "No se pudo reclamar la interfaz USB-MIDI (¿otra app la está usando?)."
        }
        try { conn.setInterface(intf) } catch (_: Exception) {}

        usbConn = conn
        usbIntf = intf
        usbEpOut = epOut
        usbEpIn = epIn
        connectedEngine = "usb-bulk"
        connectedName = (dev.productName ?: "").trim().ifEmpty { "Valeton GP-200" }
        lastTraceNote = "USB Bulk abierto (if=${intf.id}/a${intf.alternateSetting} out=${epOut.maxPacketSize} in=${epIn.maxPacketSize})"
        startUsbBulkReaderLocked(conn, epIn)
        return true to "Conectado directo por USB-C a $connectedName"
    }

    private fun startUsbBulkReaderLocked(conn: UsbDeviceConnection, epIn: UsbEndpoint) {
        usbRxRunning.set(true)
        // Use exact endpoint maxPacketSize (typically 64B) so xHCI controllers return immediately per USB-MIDI packet!
        val pktSz = maxOf(64, epIn.maxPacketSize)
        val t = Thread({
            val buf = ByteArray(pktSz)
            while (usbRxRunning.get()) {
                val n = try {
                    conn.bulkTransfer(epIn, buf, buf.size, 150)
                } catch (_: Exception) {
                    -1
                }
                if (n <= 0) continue
                var i = 0
                while (i + 4 <= n) {
                    val cin = buf[i].toInt() and 0x0F
                    when (cin) {
                        0x04, 0x07 -> feedMidiBytes(buf, i + 1, 3)
                        0x06 -> feedMidiBytes(buf, i + 1, 2)
                        0x05, 0x0F -> feedMidiBytes(buf, i + 1, 1)
                    }
                    i += 4
                }
            }
        }, "GP200-USB-RX")
        t.isDaemon = true
        t.priority = Thread.MAX_PRIORITY - 1
        usbRxThread = t
        t.start()
    }

    fun connect(preferredId: Int = -1): Pair<Boolean, String> {
        ioLock.lock()
        try {
            disconnectLocked()
            txFrameCount.set(0)
            rxByteCount.set(0)
            rxSysexCount.set(0)
            rxValidFrameCount.set(0)

            val midiInfos = listMidiManagerDevices()
            val usbDevs = usbManager?.deviceList?.values?.filter {
                it.vendorId == VALETON_VID || findUsbMidiEndpoints(it) != null
            } ?: emptyList()

            // Explicit selection from device list
            if (preferredId >= USB_ID_OFFSET) {
                val targetUsb = usbDevs.firstOrNull { USB_ID_OFFSET + it.deviceId == preferredId }
                if (targetUsb != null) return connectUsbBulkLocked(targetUsb)
            } else if (preferredId >= 0) {
                val targetMm = midiInfos.firstOrNull { it.id == preferredId }
                if (targetMm != null) return connectMidiManagerLocked(targetMm)
            }

            // Auto-detect:
            // 1) Exact proven v1.7.0 path: Android MidiManager FIRST (never detaches kernel driver, zero popup!)
            val autoMm = midiInfos.firstOrNull {
                val n = (it.properties.getString(MidiDeviceInfo.PROPERTY_NAME) ?: "") +
                    (it.properties.getString(MidiDeviceInfo.PROPERTY_PRODUCT) ?: "")
                n.contains("GP-200", true) || n.contains("GP200", true) || n.contains("VALETON", true)
            } ?: midiInfos.firstOrNull()
            if (autoMm != null) {
                val mmRes = connectMidiManagerLocked(autoMm)
                if (mmRes.first) return mmRes
            }

            // 2) Fallback: Direct UsbManager USB-MIDI Bulk if MidiManager didn't expose GP-200
            val autoUsb = usbDevs.firstOrNull { it.vendorId == VALETON_VID && it.productId == GP200_PID_NORMAL }
                ?: usbDevs.firstOrNull { findUsbMidiEndpoints(it) != null }
            if (autoUsb != null) {
                return connectUsbBulkLocked(autoUsb)
            }

            if (usbDevs.any { it.vendorId == VALETON_VID && it.productId == GP200_PID_BOOT }) {
                lastTraceNote = "Bootloader detectado"
                return false to "La GP-200 está en Modo Bootloader/Update. Reiniciala normalmente."
            }

            lastTraceNote = "0 dispositivos USB/MIDI detectados por Android"
            return false to "No se detectó la GP-200 por USB-C OTG (0 MIDI / 0 USB). Conectá el cable USB-C a la pedalera, revisá que OTG esté activo en el teléfono y tocá Buscar USB."
        } finally {
            ioLock.unlock()
        }
    }

    fun disconnect() {
        ioLock.lock()
        try {
            disconnectLocked()
        } finally {
            ioLock.unlock()
        }
    }

    private fun disconnectLocked() {
        usbRxRunning.set(false)
        try { usbRxThread?.join(350) } catch (_: Exception) {}
        usbRxThread = null
        try {
            val c = usbConn
            val i = usbIntf
            if (c != null && i != null) c.releaseInterface(i)
            c?.close()
        } catch (_: Exception) {}
        usbConn = null
        usbIntf = null
        usbEpOut = null
        usbEpIn = null

        try { outPort?.close() } catch (_: Exception) {}
        try { inPort?.close() } catch (_: Exception) {}
        try { midiDevice?.close() } catch (_: Exception) {}
        outPort = null
        inPort = null
        midiDevice = null
        connectedName = ""
        connectedEngine = ""
        usbCapabilities = 0
        usbCabMap = null
        for (i in 0 until 20) usbUserIrs[i] = Triple(i, 1, "")
        for (i in 0 until 32) usbNamSlots[i] = Pair(false, "")
        synchronized(rxLock) {
            inSysex = false
            sysexBuf.reset()
            asmBuf = null
            asmCmd = -1
            asmTotal = 0
            asmReceived = 0
            lastCompletedPayload = null
            lastCompletedWasPartial = false
            rxLock.notifyAll()
        }
    }

    private fun feedMidiBytes(data: ByteArray, offset: Int, count: Int) {
        val end = minOf(data.size, offset + count)
        if (end <= offset) return
        rxByteCount.addAndGet(end - offset)
        for (i in offset until end) {
            val b = data[i].toInt() and 0xFF
            if (b == 0xF0) {
                sysexBuf.reset()
                sysexBuf.write(b)
                inSysex = true
            } else if (inSysex) {
                if (b == 0xF7) {
                    sysexBuf.write(b)
                    inSysex = false
                    rxSysexCount.incrementAndGet()
                    handleSysexFrame(sysexBuf.toByteArray())
                } else if (b < 0x80) {
                    sysexBuf.write(b)
                } else {
                    if (b < 0xF8) inSysex = false
                }
            }
        }
    }

    private fun handleSysexFrame(frame: ByteArray) {
        if (frame.size < 14 || frame[0] != 0xF0.toByte() || frame[frame.size - 1] != 0xF7.toByte()) return
        for (i in MAGIC.indices) {
            if (frame[1 + i] != MAGIC[i]) return
        }
        val cmd = frame[8].toInt() and 0x7F
        val total = (frame[9].toInt() and 0x7F) + 128 * (frame[10].toInt() and 0x7F)
        val off = (frame[11].toInt() and 0x7F) + 128 * (frame[12].toInt() and 0x7F)
        val nibLen = frame.size - 14
        if (nibLen <= 0 || nibLen % 2 != 0 || total <= 0) return
        val byteLen = nibLen / 2
        if (off + byteLen > total) return
        rxValidFrameCount.incrementAndGet()

        val chunk = ByteArray(byteLen)
        for (i in 0 until byteLen) {
            val hi = frame[13 + 2 * i].toInt() and 0x0F
            val lo = frame[14 + 2 * i].toInt() and 0x0F
            chunk[i] = ((hi shl 4) or lo).toByte()
        }

        synchronized(rxLock) {
            if (off == 0 || asmBuf == null || asmCmd != cmd || asmTotal != total) {
                asmCmd = cmd
                asmTotal = total
                asmBuf = ByteArray(total)
                asmReceived = 0
            }
            System.arraycopy(chunk, 0, asmBuf!!, off, byteLen)
            asmReceived += byteLen
            if (off + byteLen >= total) {
                lastCompletedCmd = cmd
                lastCompletedPayload = asmBuf!!.copyOf()
                lastCompletedWasPartial = asmReceived < total
                asmBuf = null
                rxLock.notifyAll()
            }
        }
    }

    private fun encodeFrames(cmd: Int, records: List<Pair<Int, ByteArray>>): List<ByteArray> {
        val payload = ByteArrayOutputStream()
        for ((rtype, v) in records) {
            val hdr = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN)
                .putShort(rtype.toShort()).putShort(v.size.toShort()).array()
            payload.write(hdr)
            payload.write(v)
        }
        val all = payload.toByteArray()
        val total = all.size
        val frames = mutableListOf<ByteArray>()
        var off = 0
        while (off < total) {
            val end = minOf(total, off + 183)
            val chunkLen = end - off
            val out = ByteArray(14 + chunkLen * 2)
            out[0] = 0xF0.toByte()
            System.arraycopy(MAGIC, 0, out, 1, MAGIC.size)
            out[8] = (cmd and 0x7F).toByte()
            out[9] = (total and 0x7F).toByte()
            out[10] = ((total shr 7) and 0x7F).toByte()
            out[11] = (off and 0x7F).toByte()
            out[12] = ((off shr 7) and 0x7F).toByte()
            for (i in 0 until chunkLen) {
                val b = all[off + i].toInt() and 0xFF
                out[13 + 2 * i] = (b shr 4).toByte()
                out[14 + 2 * i] = (b and 0x0F).toByte()
            }
            out[out.size - 1] = 0xF7.toByte()
            frames.add(out)
            off = end
        }
        return frames
    }

    private fun packSysexToUsbMidi(frame: ByteArray): ByteArray {
        val pktCount = (frame.size + 2) / 3
        val out = ByteArray(pktCount * 4)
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

    private fun sendRawSysex(frame: ByteArray) {
        txFrameCount.incrementAndGet()
        val inp = inPort
        if (inp != null) {
            // Exact proven v1.7.0 path: send complete SysEx frame atomically to MidiInputPort!
            inp.send(frame, 0, frame.size)
            return
        }
        val conn = usbConn
        val epOut = usbEpOut
        if (conn != null && epOut != null) {
            val usbBuf = packSysexToUsbMidi(frame)
            var off = 0
            val maxChunk = maxOf(64, epOut.maxPacketSize)
            while (off < usbBuf.size) {
                val len = minOf(maxChunk, usbBuf.size - off)
                val slice = if (off == 0 && len == usbBuf.size) usbBuf else usbBuf.copyOfRange(off, off + len)
                val sent = conn.bulkTransfer(epOut, slice, len, 1200)
                if (sent < 0) throw IllegalStateException("Error enviando SysEx por USB OTG (cable desconectado).")
                off += len
            }
            return
        }
        throw IllegalStateException("GP-200 USB no conectada.")
    }

    private fun sendMidiCcRaw(cc: Int, value: Int, ch0: Int = 0) {
        val status = (0xB0 or (ch0 and 0x0F)).toByte()
        val inp = inPort
        if (inp != null) {
            inp.send(byteArrayOf(status, (cc and 0x7F).toByte(), (value and 0x7F).toByte()), 0, 3)
            return
        }
        val conn = usbConn
        val epOut = usbEpOut
        if (conn != null && epOut != null) {
            val pkt = byteArrayOf(0x0B, status, (cc and 0x7F).toByte(), (value and 0x7F).toByte())
            conn.bulkTransfer(epOut, pkt, 4, 800)
            return
        }
        throw IllegalStateException("GP-200 USB no conectada.")
    }

    private fun sendFrames(frames: List<ByteArray>) {
        for (f in frames) {
            sendRawSysex(f)
            if (frames.size > 1) Thread.sleep(10)
        }
    }

    private fun writeRecords(records: List<Pair<Int, ByteArray>>) {
        sendFrames(encodeFrames(0x12, records))
    }

    private fun buildActivePresetReqFrame(): ByteArray {
        val reqPayload = ByteBuffer.allocate(16).order(ByteOrder.LITTLE_ENDIAN)
            .putShort(0).putShort(4).putShort(0).putShort(0)
            .putShort(1).putShort(4).putShort(0xFFFF.toShort()).putShort(0)
            .array()
        val frame = ByteArray(14 + reqPayload.size * 2)
        frame[0] = 0xF0.toByte()
        System.arraycopy(MAGIC, 0, frame, 1, MAGIC.size)
        frame[8] = 0x11
        frame[9] = reqPayload.size.toByte()
        frame[10] = 0; frame[11] = 0; frame[12] = 0
        for (i in reqPayload.indices) {
            val b = reqPayload[i].toInt() and 0xFF
            frame[13 + 2 * i] = (b shr 4).toByte()
            frame[14 + 2 * i] = (b and 0x0F).toByte()
        }
        frame[frame.size - 1] = 0xF7.toByte()
        return frame
    }

    private fun readActivePresetRaw(): ByteArray {
        val frame = buildActivePresetReqFrame()
        var bestPartial: ByteArray? = null

        for (attempt in 0 until 2) {
            if (attempt == 1) {
                // On retry, poke identity 0x2001 briefly to wake SysEx if silent
                try { sendFrames(encodeFrames(0x11, listOf(0x2001 to ByteArray(0)))); Thread.sleep(60) } catch (_: Exception) {}
            }
            synchronized(rxLock) {
                lastCompletedPayload = null
                lastCompletedCmd = -1
                lastCompletedWasPartial = false
            }
            sendRawSysex(frame)

            val deadline = System.currentTimeMillis() + if (attempt == 0) 2000L else 2200L
            synchronized(rxLock) {
                while (true) {
                    val p = lastCompletedPayload
                    if (p != null && lastCompletedCmd == 0x12 && p.size >= 100) {
                        if (!lastCompletedWasPartial) {
                            lastTraceNote = "Preset leído OK (${p.size}B, $connectedEngine)"
                            return p
                        }
                        // Received a partial snapshot (1 dropped middle chunk): save & retry once quickly!
                        bestPartial = p
                        lastCompletedPayload = null
                        lastCompletedCmd = -1
                        break
                    }
                    if (p != null) {
                        lastCompletedPayload = null
                        lastCompletedCmd = -1
                    }
                    val rem = deadline - System.currentTimeMillis()
                    if (rem <= 0) break
                    rxLock.wait(rem)
                }
            }
        }
        if (bestPartial != null) {
            lastTraceNote = "Preset leído parcial (${bestPartial!!.size}B, $connectedEngine)"
            return bestPartial!!
        }
        lastTraceNote = "Sin respuesta de preset ($connectedEngine)"
        throw IllegalStateException(
            "La GP-200 no respondió al leer el preset por USB ($connectedEngine · tx=${txFrameCount.get()} rx=${rxByteCount.get()}B)."
        )
    }

    private fun parseAndBuildState(raw: ByteArray): JSONObject {
        var at = 0
        while (at + 4 <= raw.size) {
            val bb = ByteBuffer.wrap(raw, at, 4).order(ByteOrder.LITTLE_ENDIAN)
            val rtype = bb.short.toInt() and 0xFFFF
            val sz = bb.short.toInt() and 0xFFFF
            at += 4
            if (at + sz > raw.size) break
            val v = raw.copyOfRange(at, at + sz)
            at += sz

            when (rtype) {
                2 -> if (v.size >= 32) {
                    val b = ByteBuffer.wrap(v).order(ByteOrder.LITTLE_ENDIAN)
                    activeSlot = b.getShort(0).toInt() and 0xFF
                    activeTempo = b.getShort(2).toInt() and 0xFFFF
                    activeVol = b.getShort(4).toInt() and 0xFFFF
                    val nameBytes = v.copyOfRange(16, minOf(32, v.size))
                    val zero = nameBytes.indexOf(0.toByte())
                    val clean = if (zero >= 0) nameBytes.copyOfRange(0, zero) else nameBytes
                    activeName = String(clean, Charsets.US_ASCII).trim().ifEmpty { "Preset ${activeSlot + 1}" }
                }
                8 -> if (v.size >= 16) {
                    activeChainRaw = v.copyOfRange(0, 16)
                }
                20 -> if (v.size >= 68) {
                    val mod = v[0].toInt() and 0xFF
                    if (mod in 0..10) {
                        activeEnabled[mod] = (v[1].toInt() and 0xFF) != 0
                        val b = ByteBuffer.wrap(v).order(ByteOrder.LITTLE_ENDIAN)
                        activeCodes[mod] = b.getInt(4)
                        for (s in 0 until 15) {
                            activeParams[mod][s] = b.getFloat(8 + s * 4)
                        }
                    }
                }
            }
        }
        return currentStateJson()
    }

    private fun parseRecords(raw: ByteArray): List<Pair<Int, ByteArray>> {
        val out = mutableListOf<Pair<Int, ByteArray>>()
        var at = 0
        while (at + 4 <= raw.size) {
            val bb = ByteBuffer.wrap(raw, at, 4).order(ByteOrder.LITTLE_ENDIAN)
            val rtype = bb.short.toInt() and 0xFFFF
            val sz = bb.short.toInt() and 0xFFFF
            at += 4
            if (at + sz > raw.size) break
            out.add(rtype to raw.copyOfRange(at, at + sz))
            at += sz
        }
        return out
    }

    private fun exchangeRecords(
        cmd: Int,
        records: List<Pair<Int, ByteArray>>,
        timeoutMs: Long,
        matcher: (List<Pair<Int, ByteArray>>) -> Boolean
    ): List<Pair<Int, ByteArray>>? {
        synchronized(rxLock) {
            lastCompletedPayload = null
            lastCompletedCmd = -1
        }
        sendFrames(encodeFrames(cmd, records))
        val deadline = System.currentTimeMillis() + timeoutMs
        synchronized(rxLock) {
            while (true) {
                val p = lastCompletedPayload
                if (p != null) {
                    lastCompletedPayload = null
                    lastCompletedCmd = -1
                    val recs = parseRecords(p)
                    if (matcher(recs)) return recs
                }
                val rem = deadline - System.currentTimeMillis()
                if (rem <= 0) return null
                rxLock.wait(rem)
            }
        }
    }

    private fun mxeRequest(service: Int, op: Int, arg0: Int = 0, timeoutMs: Long = 240): Pair<Int, ByteArray>? {
        val nonce = ++mxeNonceSeq
        val hdr = ByteBuffer.allocate(32).order(ByteOrder.LITTLE_ENDIAN)
            .putShort(0x584D.toShort())
            .put(service.toByte())
            .put(op.toByte())
            .putInt(0x3145584D)
            .putInt(nonce)
            .putShort(1)
            .putShort(0)
            .putInt(0)
            .putInt(arg0)
            .putInt(0)
            .putInt(0)
            .array()
        val recs = exchangeRecords(0x11, listOf(0x1009 to hdr), timeoutMs) { list ->
            list.any { (rt, rv) ->
                if (rt != 0x1009 || rv.size < 32) return@any false
                val b = ByteBuffer.wrap(rv).order(ByteOrder.LITTLE_ENDIAN)
                (b.getShort(0).toInt() and 0xFFFF) == 0x584D &&
                    (rv[2].toInt() and 0xFF) == service &&
                    (rv[3].toInt() and 0xFF) == op &&
                    b.getInt(4) == 0x3145584D &&
                    b.getInt(8) == nonce
            }
        } ?: return null
        val rv = recs.firstOrNull { (rt, v) -> rt == 0x1009 && v.size >= 32 }?.second ?: return null
        val b = ByteBuffer.wrap(rv).order(ByteOrder.LITTLE_ENDIAN)
        val status = b.getShort(14).toInt() and 0xFFFF
        val plen = b.getInt(28)
        if (rv.size < 32 + plen) return null
        return status to rv.copyOfRange(32, 32 + plen)
    }

    private fun refreshUserIrsLocked() {
        for (slot in 0 until 20) {
            val q = ByteArray(24)
            ByteBuffer.wrap(q).order(ByteOrder.LITTLE_ENDIAN).putShort(0, slot.toShort())
            q[2] = 1
            val recs = exchangeRecords(0x11, listOf(0x1009 to q), 160) { list ->
                list.any { (rt, rv) ->
                    rt == 0x1009 && rv.size == 24 &&
                        (ByteBuffer.wrap(rv).order(ByteOrder.LITTLE_ENDIAN).getShort(0).toInt() and 0xFFFF) == slot
                }
            } ?: continue
            val rv = recs.firstOrNull { (rt, v) ->
                rt == 0x1009 && v.size == 24 &&
                    (ByteBuffer.wrap(v).order(ByteOrder.LITTLE_ENDIAN).getShort(0).toInt() and 0xFFFF) == slot
            }?.second ?: continue
            val stateVal = ByteBuffer.wrap(rv).order(ByteOrder.LITTLE_ENDIAN).getShort(2).toInt() and 0xFFFF
            val rawNm = rv.copyOfRange(8, 24)
            val z = rawNm.indexOf(0.toByte())
            val nm = String(if (z >= 0) rawNm.copyOfRange(0, z) else rawNm, Charsets.ISO_8859_1).trim()
            usbUserIrs[slot] = Triple(slot, stateVal, nm)
        }
    }

    private fun refreshMxeCatalogLocked() {
        val probe = mxeRequest(0, 0, 0, 150) ?: return
        if (probe.first != 0 || probe.second.size < 32) return
        val pb = ByteBuffer.wrap(probe.second).order(ByteOrder.LITTLE_ENDIAN)
        val ver = pb.getInt(0)
        val flags = pb.getInt(4)
        val layoutId = pb.getInt(28)
        if (ver != 1 || layoutId != 0x3149584D) return
        usbCapabilities = flags

        if ((flags and 2048) != 0) {
            val cm = mxeRequest(3, 1, 0, 400)
            if (cm != null && cm.first == 0 && cm.second.size >= 4 && cm.second.size % 4 == 0) {
                val cnt = cm.second.size / 4
                val cb = ByteBuffer.wrap(cm.second).order(ByteOrder.LITTLE_ENDIAN)
                usbCabMap = IntArray(cnt) { cb.getInt(it * 4) }
            }
        }
        if ((flags and 128) != 0) {
            for (s in 0 until 32) {
                val r = mxeRequest(3, 0, s, 140)
                if (r != null && r.first == 0 && r.second.size == 48) {
                    val used = ByteBuffer.wrap(r.second).order(ByteOrder.LITTLE_ENDIAN).getInt(4) != 0
                    val rawNm = r.second.copyOfRange(16, 48)
                    val z = rawNm.indexOf(0.toByte())
                    val nm = if (used) String(if (z >= 0) rawNm.copyOfRange(0, z) else rawNm, Charsets.US_ASCII).trim() else ""
                    usbNamSlots[s] = Pair(used && nm.isNotEmpty(), nm)
                }
            }
        }
    }

    private fun userIrsJson(): JSONObject {
        val arr = JSONArray()
        for (i in 0 until 20) {
            val (slot, stateVal, nm) = usbUserIrs[i]
            val used = stateVal == 0 && nm.isNotEmpty()
            arr.put(JSONObject().apply {
                put("slot", slot)
                put("label", "IR %02d".format(slot + 1))
                put("name", if (used) nm else "User IR")
                put("used", used)
                put("state", stateVal)
            })
        }
        return JSONObject().put("slots", arr)
    }

    private fun namSlotsJson(): JSONObject {
        val arr = JSONArray()
        for (s in 0 until 32) {
            val (used, nm) = usbNamSlots[s]
            arr.put(JSONObject().apply {
                put("index", s)
                put("slotLabel", "NAM %02d".format(s + 1))
                put("name", nm)
                put("used", used)
                put("canLoad", true)
            })
        }
        return JSONObject().put("slots", arr)
    }

    private fun slotLabel(s: Int): String {
        val bank = (s / 4) + 1
        val letter = ('A'.code + (s % 4)).toChar()
        return "%02d-%c".format(bank, letter)
    }

    fun currentStateJson(): JSONObject {
        val chainArr = JSONArray()
        for (i in 0 until 11) chainArr.put(activeChainRaw[4 + i].toInt() and 0xFF)
        val effectsArr = JSONArray()
        for (m in 0 until 11) {
            val code = activeCodes[m]
            val pArr = JSONArray()
            for (s in 0 until 15) pArr.put(activeParams[m][s].toDouble())
            effectsArr.put(JSONObject().apply {
                put("module", m)
                put("enabled", activeEnabled[m])
                put("code", code.toLong() and 0xFFFFFFFFL)
                put("parameters", pArr)
            })
        }
        val irArr = JSONArray()
        var irCount = 0
        for (i in 0 until 20) {
            val (slot, stateVal, nm) = usbUserIrs[i]
            val used = stateVal == 0 && nm.isNotEmpty()
            if (used) irCount++
            irArr.put(JSONObject().apply {
                put("slot", slot); put("state", stateVal); put("name", nm); put("used", used)
            })
        }
        val namArr = JSONArray()
        var namCount = 0
        for (s in 0 until 32) {
            val (used, nm) = usbNamSlots[s]
            if (used) namCount++
            namArr.put(JSONObject().apply {
                put("index", s); put("name", nm); put("used", used)
            })
        }
        val cabMapArr = JSONArray()
        usbCabMap?.forEach { cabMapArr.put(it.toLong() and 0xFFFFFFFFL) }
        return JSONObject().apply {
            put("connected", isConnected)
            put("usbDirect", true)
            put("usbEngine", connectedEngine)
            put("deviceName", connectedName)
            put("capabilitiesMask", usbCapabilities)
            put("fwProfile", if (usbCapabilities != 0) "goaltoday" else "stock")
            put("namCount", namCount)
            put("irCount", irCount)
            put("usbUserIrs", irArr)
            put("usbNamSlots", namArr)
            if (cabMapArr.length() > 0) put("usbCabMap", cabMapArr)
            put("preset", JSONObject().apply {
                put("index", activeSlot)
                put("position", slotLabel(activeSlot))
                put("name", activeName)
                put("tempo", activeTempo)
                put("volume", activeVol)
                put("chain", chainArr)
                put("effects", effectsArr)
            })
            put("scenes", JSONObject().apply {
                put("enabled", false)
                put("activeScene", "BASE")
            })
        }
    }

    private data class GlobalDef(
        val selector: Int,
        val offset: Int,
        val name: String,
        val group: String,
        val min: Int,
        val max: Int,
        val choices: List<String>?
    )

    private data class EqDef(
        val selector: Int,
        val name: String,
        val min: Float,
        val max: Float,
        val defVal: Float,
        val unit: String
    )

    private val stdActions = listOf(
        "None", "CTRL 1", "CTRL 2", "CTRL 3", "CTRL 4",
        "Looper", "Drum", "Tuner", "TAP",
        "Bank +", "Bank −", "Patch +", "Patch −",
        "Patch A", "Patch B", "Patch C", "Patch D", "Bank",
        "Drum Patch +", "Drum Patch −", "EXP1 A/B", "MIDI", "Bypass",
        "CTRL 5", "CTRL 6", "CTRL 7", "CTRL 8"
    )
    private val midiInCh = listOf("Omni") + (1..16).map { it.toString() }
    private val midiOutCh = listOf("OFF", "Omni") + (1..16).map { it.toString() }
    private val globalDefs = listOf(
        GlobalDef(2, 8, "Modo de Entrada", "io", 0, 2, listOf("A.GT", "E.GT", "Line")),
        GlobalDef(1, 6, "Nivel de Entrada (dB)", "io", -20, 20, null),
        GlobalDef(3, 10, "No CAB L", "io", 0, 1, listOf("OFF", "ON")),
        GlobalDef(4, 12, "No CAB R", "io", 0, 1, listOf("OFF", "ON")),
        GlobalDef(36, 70, "Auto CAB Match", "io", 0, 1, listOf("OFF", "ON")),
        GlobalDef(40, 57, "Pantalla Principal", "io", 0, 2, listOf("Footswitch", "Patch", "Signal Chain")),
        GlobalDef(5, 14, "USB Rec Level (dB)", "usb", -20, 20, null),
        GlobalDef(6, 16, "USB Rec Mode L", "usb", 0, 1, listOf("Dry", "Wet")),
        GlobalDef(7, 18, "USB Rec Mode R", "usb", 0, 1, listOf("Dry", "Wet")),
        GlobalDef(8, 20, "AUX to USB", "usb", 0, 1, listOf("OFF", "ON")),
        GlobalDef(9, 22, "USB Monitor (dB)", "usb", -20, 20, null),
        GlobalDef(12, 45, "Puerto EXP2 / FS Externo", "ext", 0, 2, listOf("Pedal EXP2", "Footswitch Simple", "Footswitch Doble")),
        GlobalDef(31, 60, "EXT FS1 (Tap)", "ext", 0, 26, stdActions),
        GlobalDef(33, 64, "EXT FS2 (Tap)", "ext", 0, 26, stdActions),
        GlobalDef(24, 48, "Plantilla Footswitch", "fs", 0, 2, listOf("Patch Mode", "Stomp Mode", "User Mode")),
        GlobalDef(35, 68, "Modo Footswitch", "fs", 0, 1, listOf("Wait", "Initial")),
        GlobalDef(30, 58, "Global EQ", "eq", 0, 1, listOf("OFF", "ON")),
        GlobalDef(14, 28, "MIDI In Source", "midi", 0, 2, listOf("DIN Only", "USB Only", "Mixed")),
        GlobalDef(15, 30, "Canal Entrada DIN", "midi", 0, 16, midiInCh),
        GlobalDef(16, 32, "Canal Entrada USB", "midi", 0, 16, midiInCh),
        GlobalDef(17, 34, "Canal Salida DIN", "midi", -1, 16, midiOutCh),
        GlobalDef(18, 36, "Canal Salida USB", "midi", -1, 16, midiOutCh),
        GlobalDef(19, 38, "Fuente de Clock MIDI", "midi", 0, 4, listOf("Internal", "DIN Only", "USB Only", "External", "Mixed")),
        GlobalDef(20, 40, "Clock Out DIN", "midi", 0, 1, listOf("OFF", "ON")),
        GlobalDef(21, 42, "Clock Out USB", "midi", 0, 1, listOf("OFF", "ON"))
    )
    private val eqDefs = listOf(
        EqDef(1, "Low Cut", 19f, 20000f, 19f, "Hz"),
        EqDef(8, "Banda 1 · Freq", 20f, 20000f, 100f, "Hz"),
        EqDef(10, "Banda 1 · Gain", -20f, 20f, 0f, "dB"),
        EqDef(9, "Banda 1 · Q", 0.1f, 10f, 0.7f, "Q"),
        EqDef(12, "Banda 2 · Freq", 20f, 20000f, 500f, "Hz"),
        EqDef(14, "Banda 2 · Gain", -20f, 20f, 0f, "dB"),
        EqDef(13, "Banda 2 · Q", 0.1f, 10f, 0.7f, "Q"),
        EqDef(16, "Banda 3 · Freq", 20f, 20000f, 1000f, "Hz"),
        EqDef(18, "Banda 3 · Gain", -20f, 20f, 0f, "dB"),
        EqDef(17, "Banda 3 · Q", 0.1f, 10f, 0.7f, "Q"),
        EqDef(20, "Banda 4 · Freq", 20f, 20000f, 5000f, "Hz"),
        EqDef(22, "Banda 4 · Gain", -20f, 20f, 0f, "dB"),
        EqDef(21, "Banda 4 · Q", 0.1f, 10f, 0.7f, "Q"),
        EqDef(28, "High Cut", 20f, 20001f, 20001f, "Hz"),
        EqDef(30, "Master Volume", 0f, 100f, 100f, "%")
    )
    private val drumPatternsList = listOf(
        "Classic Rock 1","Classic Rock 2","Classic Rock 3","Classic Rock 4","Classic Rock 5","Classic Rock 6",
        "Hard Rock 1","Hard Rock 2","Hard Rock 3","Post Rock 1","Post Rock 2","Post Rock 3",
        "Garage Rock","Prog Rock","Surf Rock","Punk 1","Punk 2","Punk 3","Punk 4","Post Punk 1","Post Punk 2",
        "Heavy Metal 1","Heavy Metal 2","Nu-Metal 1","Nu-Metal 2","Hardcore","EMO","Grunge","New Wave","Rock 5/4",
        "Funk 1","Funk 2","Funk 3","Funk 4","Jazz Funk 1","Jazz Funk 2","Jazz Funk 3",
        "Blues 1","Blues 2","Blues 3","Blues 4","Swing","Shuffle","Shuffle 3/4","Bluegrass","Country","Country Folk",
        "Pop 1","Pop 2","Pop 3","Hip Hop 1","Hip Hop 2","Hip Hop 3","Hip Hop Rock","Pub",
        "Jazz 1","Jazz 2","Jazz 3","Jazz 4","Bossanova 1","Bossanova 2","Fusion",
        "Electro 1","Electro 2","Techno","TripHop","Electronic Pop","Break Beat","Drum&Bass",
        "Latin 1","Latin 2","Latin 3","Latin Pop 1","Latin Pop 2","Samba","Tango","Beguine",
        "Ska","Polka","Waltz","Reggae 1","Reggae 2","Mazuke","Musette","March 1","March 2","March 3",
        "New Age 1","New Age 2","World","1/4","2/4","3/4","4/4","5/4","6/4","7/4","6/8","7/8","9/8"
    )
    private val usbMidiCcTable = listOf(
        Triple(7, "0-100", "Patch Volume"), Triple(11, "0-100", "EXP 1"), Triple(13, "0-127", "EXP1 A/B"),
        Triple(22, "0-127", "Bank −"), Triple(23, "0-127", "Bank +"), Triple(24, "0-127", "Patch −"), Triple(25, "0-127", "Patch +"),
        Triple(48, "0-127", "PRE ON/OFF"), Triple(49, "0-127", "DST ON/OFF"), Triple(50, "0-127", "AMP ON/OFF"),
        Triple(51, "0-127", "NR ON/OFF"), Triple(52, "0-127", "CAB ON/OFF"), Triple(53, "0-127", "EQ ON/OFF"),
        Triple(54, "0-127", "MOD ON/OFF"), Triple(55, "0-127", "DLY ON/OFF"), Triple(56, "0-127", "RVB ON/OFF"),
        Triple(57, "0-127", "WAH ON/OFF"), Triple(58, "0-127", "Tuner ON/OFF"), Triple(59, "0-127", "Looper ON/OFF"),
        Triple(60, "0-127", "Looper Rec"), Triple(61, "0-127", "Looper Auto-Rec"), Triple(62, "0-127", "Looper Play/Stop"),
        Triple(63, "0-127", "Looper Half/Full Speed"), Triple(64, "0-127", "Looper Reverse"), Triple(65, "0-127", "Looper Delete"),
        Triple(66, "0-100", "Looper Rec Vol"), Triple(67, "0-100", "Looper Play Vol"), Triple(68, "0-127", "Looper Pre/Post"),
        Triple(69, "0-127", "CTRL 1"), Triple(70, "0-127", "CTRL 2"), Triple(71, "0-127", "CTRL 3"), Triple(72, "0-127", "CTRL 4"),
        Triple(75, "0-127", "Tap Tempo"), Triple(76, "0-127", "CTRL 5"), Triple(77, "0-127", "CTRL 6"),
        Triple(78, "0-127", "CTRL 7"), Triple(79, "0-127", "CTRL 8"),
        Triple(92, "0-100", "Drum Menu ON/OFF"), Triple(93, "0-127", "Drum Play/Stop"), Triple(94, "0-99", "Drum Pattern"), Triple(95, "0-100", "Drum Volume")
    )

    private fun readSettingsLocked(): JSONObject {
        val recs = exchangeRecords(0x11, listOf(0x1006 to ByteArray(0)), 2200) { list ->
            list.any { it.first == 0x1007 && it.second.size == 72 } &&
                list.any { it.first == 0x1004 && it.second.size == 124 }
        } ?: throw IllegalStateException("La GP-200 no respondió al leer la configuración global por USB.")

        val g72 = recs.first { it.first == 0x1007 && it.second.size == 72 }.second
        val eq124 = recs.first { it.first == 0x1004 && it.second.size == 124 }.second
        val gbb = ByteBuffer.wrap(g72).order(ByteOrder.LITTLE_ENDIAN)
        val ebb = ByteBuffer.wrap(eq124).order(ByteOrder.LITTLE_ENDIAN)

        val globalsArr = JSONArray()
        val globalsMap = JSONObject()
        for (gd in globalDefs) {
            val v = if (gd.selector == 12 || gd.selector == 40) (g72[gd.offset].toInt() and 0xFF) else gbb.getShort(gd.offset).toInt()
            globalsMap.put(gd.selector.toString(), v)
            globalsArr.put(JSONObject().apply {
                put("selector", gd.selector)
                put("name", gd.name)
                put("group", gd.group)
                put("min", gd.min)
                put("max", gd.max)
                if (gd.choices != null) put("choices", JSONArray(gd.choices)) else put("choices", JSONObject.NULL)
                put("value", v)
            })
        }

        val eqArr = JSONArray()
        val eqMap = JSONObject()
        for (ed in eqDefs) {
            val fv = Math.round(ebb.getFloat(ed.selector * 4).toDouble() * 1000.0) / 1000.0
            eqMap.put(ed.selector.toString(), fv)
            eqArr.put(JSONObject().apply {
                put("selector", ed.selector)
                put("name", ed.name)
                put("min", ed.min.toDouble())
                put("max", ed.max.toDouble())
                put("default", ed.defVal.toDouble())
                put("unit", ed.unit)
                put("value", fv)
            })
        }

        val fsRecs = recs.filter { it.first == 0x100E && it.second.size >= 40 }
        val tplArr = JSONArray()
        for (idx in 0 until minOf(3, fsRecs.size)) {
            val a = JSONArray()
            for (k in 20 until 40) a.put(fsRecs[idx].second[k].toInt() and 0xFF)
            tplArr.put(a)
        }

        val drumRec = recs.firstOrNull { it.first == 0x1002 && it.second.size >= 6 }?.second
        val playRec = recs.firstOrNull { it.first == 0x1000 && it.second.size >= 2 }?.second
        val drumObj = JSONObject().apply {
            if (drumRec != null) {
                val dbb = ByteBuffer.wrap(drumRec).order(ByteOrder.LITTLE_ENDIAN)
                put("pattern", dbb.getShort(0).toInt() and 0xFFFF)
                put("tempo", dbb.getShort(2).toInt() and 0xFFFF)
                put("volume", dbb.getShort(4).toInt() and 0xFFFF)
            } else {
                put("pattern", 0); put("tempo", 120); put("volume", 50)
            }
            put("playing", playRec != null && (playRec[0].toInt() and 0xFF) != 0)
        }

        val ccArr = JSONArray()
        for ((c, r, m) in usbMidiCcTable) {
            ccArr.put(JSONObject().put("Controller", c).put("Range", r).put("Meaning", m))
        }

        return JSONObject().apply {
            put("globals", globalsArr)
            put("globalsMap", globalsMap)
            put("eq", eqArr)
            put("eqMap", eqMap)
            put("footswitchTemplates", tplArr)
            put("activeFootswitchMode", globalsMap.optInt("24", 0).coerceIn(0, 2))
            put("standardActions", JSONArray(stdActions))
            put("sceneActions", JSONArray(stdActions + listOf("Scene A", "Scene B", "Scene C", "Scene D", "Capture")))
            put("comboNames", JSONArray(listOf("FS1 + FS5", "FS5 + FS6", "FS6 + FS7", "FS7 + FS8")))
            put("drum", drumObj)
            put("drumPatterns", JSONArray(drumPatternsList))
            put("scenesSupported", false)
            put("midiCcList", ccArr)
            put("system", JSONObject().apply {
                put("devPath", "USB-C OTG ($connectedEngine)")
                put("fwProfile", if (usbCapabilities != 0) "goaltoday" else "stock")
                put("firmwareMode", if (usbCapabilities != 0) "Mod Goaltoday (MX42)" else "Valeton GP-200 USB")
                put("capsMask", usbCapabilities)
                put("capabilities", JSONArray())
                put("autoCabMatch", globalsMap.optInt("36", 0) != 0)
            })
        }
    }

    fun handleApi(path: String, body: JSONObject): JSONObject {
        ioLock.lock()
        try {
            if (!isConnected) throw IllegalStateException("GP-200 USB no conectada.")
            return when (path) {
                "/api/state" -> parseAndBuildState(readActivePresetRaw())
                "/api/settings" -> readSettingsLocked()
                "/api/usb/meta" -> {
                    try { refreshUserIrsLocked() } catch (_: Exception) {}
                    try { refreshMxeCatalogLocked() } catch (_: Exception) {}
                    currentStateJson()
                }
                "/api/ir/slots" -> {
                    refreshUserIrsLocked()
                    userIrsJson()
                }
                "/api/nam/slots" -> {
                    refreshMxeCatalogLocked()
                    namSlotsJson()
                }
                "/api/preset/select" -> {
                    val slot = body.getInt("slot").coerceIn(0, 255)
                    val v = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(0).putShort(slot.toShort()).array()
                    writeRecords(listOf(0x1008 to v))
                    Thread.sleep(160)
                    parseAndBuildState(readActivePresetRaw())
                }
                "/api/effect/bypass" -> {
                    val mod = body.getInt("module").coerceIn(0, 10)
                    val en = body.getBoolean("enabled")
                    val v = byteArrayOf(mod.toByte(), if (en) 1 else 0, 0, 0)
                    writeRecords(listOf(0 to ByteArray(4), 0x15 to v))
                    activeEnabled[mod] = en
                    currentStateJson()
                }
                "/api/effect/param" -> {
                    val mod = body.getInt("module").coerceIn(0, 10)
                    val slot = body.getInt("slot").coerceIn(0, 14)
                    val value = body.getDouble("value").toFloat()
                    val code = if (body.has("code")) body.getLong("code").toInt() else activeCodes[mod]
                    val v = ByteBuffer.allocate(12).order(ByteOrder.LITTLE_ENDIAN)
                        .put(mod.toByte()).put(slot.toByte()).putShort(0).putInt(code).putFloat(value).array()
                    writeRecords(listOf(0 to ByteArray(4), 5 to v))
                    activeParams[mod][slot] = value
                    JSONObject().put("ok", true)
                }
                "/api/effect/algorithm" -> {
                    val mod = body.getInt("module").coerceIn(0, 10)
                    val code = body.getLong("code").toInt()
                    val v = ByteBuffer.allocate(8).order(ByteOrder.LITTLE_ENDIAN)
                        .put(mod.toByte()).put(0).putShort(0).putInt(code).array()
                    writeRecords(listOf(0 to ByteArray(4), 0x16 to v))
                    Thread.sleep(120)
                    parseAndBuildState(readActivePresetRaw())
                }
                "/api/chain/order" -> {
                    val arr = body.getJSONArray("order")
                    if (arr.length() == 11) {
                        val rec = activeChainRaw.copyOf()
                        for (i in 0 until 11) rec[4 + i] = arr.getInt(i).toByte()
                        writeRecords(listOf(0 to ByteArray(4), 8 to rec))
                        activeChainRaw = rec
                    }
                    currentStateJson()
                }
                "/api/preset/general" -> {
                    if (body.has("name")) {
                        val nm = body.getString("name").trim().take(16)
                        val v = ByteArray(20)
                        ByteBuffer.wrap(v).order(ByteOrder.LITTLE_ENDIAN).putShort(0, activeSlot.toShort())
                        val nb = nm.toByteArray(Charsets.US_ASCII)
                        System.arraycopy(nb, 0, v, 4, minOf(16, nb.size))
                        writeRecords(listOf(0 to ByteArray(4), 7 to v))
                        activeName = nm
                    }
                    if (body.has("volume")) {
                        val vol = body.getInt("volume").coerceIn(0, 100)
                        val v = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(0).putShort(vol.toShort()).array()
                        writeRecords(listOf(0 to ByteArray(4), 6 to v))
                        activeVol = vol
                    }
                    if (body.has("tempo")) {
                        val bpm = body.getInt("tempo").coerceIn(40, 250)
                        val v = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(1).putShort(bpm.toShort()).array()
                        writeRecords(listOf(0 to ByteArray(4), 6 to v))
                        activeTempo = bpm
                    }
                    currentStateJson()
                }
                "/api/preset/save" -> {
                    val slot = body.optInt("slot", activeSlot).coerceIn(0, 255)
                    val nm = body.optString("name", activeName).trim().take(16).ifEmpty { "Preset" }
                    val v = ByteArray(20)
                    ByteBuffer.wrap(v).order(ByteOrder.LITTLE_ENDIAN).putShort(0, slot.toShort())
                    val nb = nm.toByteArray(Charsets.US_ASCII)
                    System.arraycopy(nb, 0, v, 4, minOf(16, nb.size))
                    writeRecords(listOf(0x2003 to v))
                    Thread.sleep(220)
                    parseAndBuildState(readActivePresetRaw())
                }
                "/api/settings/global" -> {
                    val sel = body.getInt("selector")
                    if (sel == 37 || sel == 38) throw IllegalArgumentException("Operación de sistema bloqueada.")
                    val value = body.getInt("value")
                    val v = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(sel.toShort()).putShort(value.toShort()).array()
                    writeRecords(listOf(0x1008 to v))
                    Thread.sleep(60)
                    readSettingsLocked()
                }
                "/api/settings/auto-cab" -> {
                    val en = if (body.getBoolean("enabled")) 1 else 0
                    val v = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(36).putShort(en.toShort()).array()
                    writeRecords(listOf(0x1008 to v))
                    Thread.sleep(60)
                    readSettingsLocked()
                }
                "/api/settings/eq" -> {
                    val recs = mutableListOf<Pair<Int, ByteArray>>()
                    if (body.has("items")) {
                        val arr = body.getJSONArray("items")
                        for (i in 0 until arr.length()) {
                            val it = arr.getJSONObject(i)
                            val v = ByteBuffer.allocate(8).order(ByteOrder.LITTLE_ENDIAN)
                                .putShort(it.getInt("selector").toShort()).putShort(0).putFloat(it.getDouble("value").toFloat()).array()
                            recs.add(0x1005 to v)
                        }
                    } else {
                        val v = ByteBuffer.allocate(8).order(ByteOrder.LITTLE_ENDIAN)
                            .putShort(body.getInt("selector").toShort()).putShort(0).putFloat(body.getDouble("value").toFloat()).array()
                        recs.add(0x1005 to v)
                    }
                    if (recs.isNotEmpty()) {
                        writeRecords(recs)
                        Thread.sleep(60)
                    }
                    readSettingsLocked()
                }
                "/api/settings/eq-reset" -> {
                    val flat = eqDefs.filter { it.selector != 30 }.map { ed ->
                        val v = ByteBuffer.allocate(8).order(ByteOrder.LITTLE_ENDIAN)
                            .putShort(ed.selector.toShort()).putShort(0).putFloat(ed.defVal).array()
                        0x1005 to v
                    }
                    writeRecords(flat)
                    Thread.sleep(80)
                    readSettingsLocked()
                }
                "/api/settings/footswitch-mode" -> {
                    val mode = body.getInt("mode").coerceIn(0, 2)
                    val v = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(24).putShort(mode.toShort()).array()
                    writeRecords(listOf(0x1008 to v))
                    Thread.sleep(80)
                    readSettingsLocked()
                }
                "/api/settings/footswitch" -> {
                    val tpl = body.getInt("template").coerceIn(0, 2)
                    val slot = body.getInt("slot").coerceIn(0, 19)
                    val act = body.getInt("action").coerceIn(0, 26)
                    val v = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(tpl.toShort()).put(slot.toByte()).put(act.toByte()).array()
                    writeRecords(listOf(0x100F to v))
                    Thread.sleep(60)
                    readSettingsLocked()
                }
                "/api/settings/footswitch-reset" -> {
                    val tpl = body.getInt("template").coerceIn(0, 2)
                    val v = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(39).put(tpl.toByte()).put(0).array()
                    writeRecords(listOf(0x1008 to v))
                    Thread.sleep(120)
                    readSettingsLocked()
                }
                "/api/settings/drum" -> {
                    if (body.has("pattern") && !body.isNull("pattern")) {
                        val p = body.getInt("pattern").coerceIn(0, 99)
                        writeRecords(listOf(0x1001 to ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(0).putShort(p.toShort()).array()))
                    }
                    if (body.has("volume") && !body.isNull("volume")) {
                        val vol = body.getInt("volume").coerceIn(0, 100)
                        writeRecords(listOf(0x1001 to ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(1).putShort(vol.toShort()).array()))
                    }
                    if (body.has("tempo") && !body.isNull("tempo")) {
                        val bpm = body.getInt("tempo").coerceIn(40, 250)
                        writeRecords(listOf(0x1001 to ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putShort(2).putShort(bpm.toShort()).array()))
                    }
                    if (body.has("playing") && !body.isNull("playing")) {
                        val pl = if (body.getBoolean("playing")) 1 else 0
                        writeRecords(listOf(0x1011 to byteArrayOf(0, 0, pl.toByte(), 0)))
                    }
                    Thread.sleep(60)
                    readSettingsLocked()
                }
                "/api/midi/cc" -> {
                    sendMidiCcRaw(body.getInt("cc"), body.getInt("value"), body.optInt("channel", 1) - 1)
                    JSONObject().put("ok", true)
                }
                else -> throw UnsupportedOperationException("Función disponible solo conectado al PC ($path)")
            }
        } finally {
            ioLock.unlock()
        }
    }
}
