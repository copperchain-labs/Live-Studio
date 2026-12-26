package com.gp200.modstudio

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.app.PendingIntent
import android.bluetooth.BluetoothAdapter
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothSocket
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.ActivityInfo
import android.content.pm.PackageInstaller
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Outline
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbManager
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.media.midi.MidiDeviceInfo
import android.media.midi.MidiManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.provider.OpenableColumns
import android.provider.Settings
import android.text.TextUtils
import android.util.Base64
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.ViewOutlineProvider
import android.view.WindowManager
import android.webkit.CookieManager
import android.webkit.JavascriptInterface
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.File
import java.io.FileOutputStream
import java.io.InputStreamReader
import java.io.OutputStream
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.HttpURLConnection
import java.net.InetAddress
import java.net.URL
import java.net.URLEncoder
import java.util.Locale
import java.util.UUID
import java.util.concurrent.Executors
import kotlin.math.abs
import kotlin.math.sqrt

class MainActivity : Activity() {
    companion object {
        val vaultMetaLock = Any()
    }

    private lateinit var webView: WebView
    private lateinit var rootContainer: FrameLayout
    private var splashOverlay: FrameLayout? = null
    private var splashShownAtMs: Long = 0L
    private var splashDismissed: Boolean = false
    @Volatile private var webPageReady: Boolean = false
    @Volatile private var activityDestroyed: Boolean = false
    @Volatile private var pendingIncomingFile: Triple<String, String, String>? = null
    @Volatile private var pendingApkInstallAfterPerm: Boolean = false
    private var pkgInstallReceiver: BroadcastReceiver? = null
    private val ACTION_PKG_INSTALL_RESULT = "com.gp200.modstudio.PACKAGE_INSTALL_RESULT"
    private var browserPanel: LinearLayout? = null
    private var browserWebView: WebView? = null
    private var browserTitleView: TextView? = null
    private var browserSubView: TextView? = null
    private var browserProgress: ProgressBar? = null
    private val mainHandler = Handler(Looper.getMainLooper())
    private var lastAutoImportedUrl: String = ""
    private var autoImportEnabled: Boolean = true
    private var pendingExtractRunnable: Runnable? = null
    private lateinit var usbMidi: Gp200UsbMidi
    private lateinit var fwFlasher: Gp200FirmwareFlasher
    private lateinit var gdriveSync: GDriveSync
    private var usbAttachReceiver: BroadcastReceiver? = null
    private var midiDeviceCallback: MidiManager.DeviceCallback? = null
    private var pendingUsbAttachCb: Runnable? = null
    private var pendingUsbDetachCb: Runnable? = null
    @Volatile private var pendingUsbAttach: Boolean = false
    @Volatile private var launchedByUsb: Boolean = false
    private val ioPool = Executors.newCachedThreadPool()
    private val usbApiExec = Executors.newSingleThreadExecutor()
    private val tunerExec = Executors.newSingleThreadExecutor()
    private val btConnectGen = java.util.concurrent.atomic.AtomicLong(0L)
    private val sppUuid: UUID = UUID.fromString("00001101-0000-1000-8000-00805F9B34FB")

    @Volatile private var btSocket: BluetoothSocket? = null
    @Volatile private var btOut: OutputStream? = null
    private val btWriteLock = Any()
    private var fileChooserCallback: ValueCallback<Array<Uri>>? = null
    private val FILE_CHOOSER_REQ = 202
    private val MIC_PERM_REQ = 203
    @Volatile private var tunerRunning: Boolean = false
    @Volatile private var tunerRecord: AudioRecord? = null
    private val tunerSessionId = java.util.concurrent.atomic.AtomicLong(0L)

    private fun openExternalBrowser(urlStr: String) {
        try {
            val uri = Uri.parse(urlStr)
            val intent = Intent(Intent.ACTION_VIEW, uri).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            startActivity(intent)
        } catch (_: Exception) {}
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // Keep screen awake on stage
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        usbMidi = Gp200UsbMidi(this)
        gdriveSync = GDriveSync(this)
        fwFlasher = Gp200FirmwareFlasher(
            this,
            usbMidi,
            onKeepScreenOn = { keep ->
                runOnUiThread {
                    try {
                        if (keep) window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                    } catch (_: Exception) {}
                }
            },
            onStatePush = { snap ->
                evalJs("window.__onFwFlashProg && window.__onFwFlashProg(${JSONObject.quote(snap.toString())});")
            }
        )
        usbMidi.onConnectionLost = { reason ->
            scheduleUsbDetached(reason)
        }
        if (intent?.action == UsbManager.ACTION_USB_DEVICE_ATTACHED) {
            val attDev = extractUsbDevice(intent)
            val isBootloader = attDev != null && attDev.vendorId == 0x84EF && attDev.productId == 0x002B
            if (isBootloader) {
                mainHandler.postDelayed({
                    evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                }, 260L)
            } else {
                launchedByUsb = true
                pendingUsbAttach = true
                usbMidi.onSystemUsbAttached(attDev)
            }
        }
        registerUsbHotplugMonitors()

        requestBtPermissionsIfNeeded()

        webView = WebView(this)
        webView.setBackgroundColor(0xFF000000.toInt())
        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                val url = request?.url?.toString() ?: return false
                // Never let external websites (CifraClub, Ultimate Guitar, TONE3000) hijack our app WebView!
                if (url.startsWith("http://") || url.startsWith("https://")) {
                    openExternalBrowser(url)
                    return true
                }
                return false
            }

            @Deprecated("Deprecated in Java")
            override fun shouldOverrideUrlLoading(view: WebView?, url: String?): Boolean {
                if (url != null && (url.startsWith("http://") || url.startsWith("https://"))) {
                    openExternalBrowser(url)
                    return true
                }
                return false
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                webPageReady = true
                dismissSplashSmoothly()
                if (pendingUsbAttach) {
                    pendingUsbAttach = false
                    mainHandler.postDelayed({
                        evalJs("window.__onUsbAttached && window.__onUsbAttached();")
                    }, 220L)
                }
                mainHandler.postDelayed({ deliverPendingIncomingFile() }, 420L)
            }
        }
        webView.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(
                webView: WebView?,
                filePathCallback: ValueCallback<Array<Uri>>?,
                fileChooserParams: FileChooserParams?
            ): Boolean {
                fileChooserCallback?.onReceiveValue(null)
                fileChooserCallback = filePathCallback
                return try {
                    val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                        addCategory(Intent.CATEGORY_OPENABLE)
                        type = "*/*"
                    }
                    @Suppress("DEPRECATION")
                    startActivityForResult(Intent.createChooser(intent, "Elegir archivo"), FILE_CHOOSER_REQ)
                    true
                } catch (_: Exception) {
                    fileChooserCallback = null
                    false
                }
            }
        }

        val ws: WebSettings = webView.settings
        ws.javaScriptEnabled = true
        ws.domStorageEnabled = true
        ws.allowFileAccess = true
        @Suppress("DEPRECATION")
        ws.allowUniversalAccessFromFileURLs = true
        @Suppress("DEPRECATION")
        ws.allowFileAccessFromFileURLs = true
        ws.mixedContentMode = WebSettings.MIXED_CONTENT_ALWAYS_ALLOW
        ws.cacheMode = WebSettings.LOAD_DEFAULT

        webView.addJavascriptInterface(GP200Bridge(), "GP200Android")
        rootContainer = FrameLayout(this)
        rootContainer.setBackgroundColor(0xFF090A0E.toInt())
        rootContainer.addView(
            webView,
            FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
        )
        splashOverlay = buildSplashOverlay().also { overlay ->
            rootContainer.addView(
                overlay,
                FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
            )
        }
        splashShownAtMs = SystemClock.elapsedRealtime()
        setContentView(rootContainer)
        handleIncomingFileIntent(intent)
        loadAppEntry()
        // Failsafe: never leave splash stuck even if WebView fails to fire onPageFinished
        mainHandler.postDelayed({ dismissSplashSmoothly() }, 2600L)
    }

    private fun buildSplashOverlay(): FrameLayout {
        val overlay = FrameLayout(this).apply {
            setBackgroundColor(0xFF090A0E.toInt())
            isClickable = true
            isFocusable = true
        }

        // Subtle warm copper ambient glow behind the icon
        val glow = View(this).apply {
            background = GradientDrawable().apply {
                shape = GradientDrawable.OVAL
                gradientType = GradientDrawable.RADIAL_GRADIENT
                gradientRadius = dp(170).toFloat()
                colors = intArrayOf(0x30D99748, 0x10B46924, 0x00090A0E)
            }
        }
        overlay.addView(
            glow,
            FrameLayout.LayoutParams(dp(340), dp(340), Gravity.CENTER).apply {
                bottomMargin = dp(48)
            }
        )

        // Center column: Squircle icon + "Live Studio"
        val centerCol = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            translationY = -dp(22).toFloat()
        }

        val iconSize = dp(104)
        val iconRadius = dp(26).toFloat()
        val iconBox = FrameLayout(this).apply {
            elevation = dp(12).toFloat()
            outlineProvider = object : ViewOutlineProvider() {
                override fun getOutline(view: View, outline: Outline) {
                    outline.setRoundRect(0, 0, view.width, view.height, iconRadius)
                }
            }
            clipToOutline = true
        }
        val iconImg = ImageView(this).apply {
            setImageResource(R.drawable.ic_launcher)
            scaleType = ImageView.ScaleType.FIT_CENTER
        }
        val iconBorder = View(this).apply {
            background = GradientDrawable().apply {
                shape = GradientDrawable.RECTANGLE
                cornerRadius = iconRadius
                setColor(Color.TRANSPARENT)
                setStroke(dp(1), 0x33FFFFFF)
            }
        }
        iconBox.addView(iconImg, FrameLayout.LayoutParams(iconSize, iconSize))
        iconBox.addView(iconBorder, FrameLayout.LayoutParams(iconSize, iconSize))
        centerCol.addView(iconBox, LinearLayout.LayoutParams(iconSize, iconSize))

        val titleView = TextView(this).apply {
            text = "Live Studio"
            setTextColor(0xFFF5F7FA.toInt())
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 26f)
            typeface = Typeface.create("sans-serif-medium", Typeface.BOLD)
            letterSpacing = 0.02f
            gravity = Gravity.CENTER
        }
        centerCol.addView(
            titleView,
            LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(18) }
        )

        overlay.addView(
            centerCol,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.CENTER
            )
        )

        // Bottom-center brand credit in the icon's signature warm copper (#D99748)
        val footerView = TextView(this).apply {
            text = "by CopperChain Labs"
            setTextColor(0xFFD99748.toInt())
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 13.5f)
            typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
            letterSpacing = 0.06f
            gravity = Gravity.CENTER
        }
        overlay.addView(
            footerView,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL
            ).apply { bottomMargin = dp(44) }
        )

        return overlay
    }

    private fun dismissSplashSmoothly() {
        if (splashDismissed) return
        val overlay = splashOverlay ?: return
        splashDismissed = true
        val elapsed = SystemClock.elapsedRealtime() - splashShownAtMs
        val waitMs = (900L - elapsed).coerceAtLeast(0L)
        mainHandler.postDelayed({
            overlay.animate()
                .alpha(0f)
                .setDuration(320L)
                .withEndAction {
                    (overlay.parent as? ViewGroup)?.removeView(overlay)
                    splashOverlay = null
                }
                .start()
        }, waitMs)
    }

    private fun dp(v: Int): Int = TypedValue.applyDimension(
        TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics
    ).toInt()

    private fun isSearchResultsUrl(url: String): Boolean {
        val u = url.lowercase()
        if (u.isBlank() || u == "about:blank") return true
        if (u.contains("google.") && (u.contains("/search") || u.contains("/sorry") || u.endsWith("google.com/") || u.endsWith("google.com.ar/"))) return true
        if (u.contains("duckduckgo.com/") || u.contains("bing.com/search")) return true
        if (u.contains("cifraclub.com/?q=") || u.contains("cifraclub.com.br/?q=") || u.contains("ultimate-guitar.com/search")) return true
        return false
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun ensureSongBrowserPanel() {
        if (browserPanel != null) return

        val panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.parseColor("#0B0D12"))
            visibility = View.GONE
            isClickable = true
            isFocusable = true
        }

        // Top native bar (respects Android status bar / cutout insets)
        val topBar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setBackgroundColor(Color.parseColor("#131722"))
            setPadding(dp(8), dp(8), dp(8), dp(8))
        }
        topBar.setOnApplyWindowInsetsListener { v, insets ->
            val topInset = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                insets.getInsets(android.view.WindowInsets.Type.statusBars()).top
            } else {
                @Suppress("DEPRECATION") insets.systemWindowInsetTop
            }
            v.setPadding(dp(8), topInset + dp(8), dp(8), dp(8))
            insets
        }

        fun makeTopBtn(label: String, bgHex: String, fgHex: String): Button {
            return Button(this).apply {
                text = label
                isAllCaps = false
                setTextColor(Color.parseColor(fgHex))
                setTextSize(TypedValue.COMPLEX_UNIT_SP, 13f)
                setPadding(dp(11), dp(4), dp(11), dp(4))
                minWidth = dp(38)
                minimumWidth = dp(38)
                minHeight = dp(36)
                minimumHeight = dp(36)
                background = GradientDrawable().apply {
                    setColor(Color.parseColor(bgHex))
                    cornerRadius = dp(18).toFloat()
                }
            }
        }

        val closeBtn = makeTopBtn("✕", "#1E2433", "#F3F4F6").apply {
            setOnClickListener { closeSongWebBrowser() }
        }
        val backBtn = makeTopBtn("◀", "#1E2433", "#F3F4F6").apply {
            setOnClickListener {
                val bv = browserWebView
                if (bv != null && bv.canGoBack()) bv.goBack()
                else closeSongWebBrowser()
            }
        }

        val titleCol = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(8), 0, dp(8), 0)
        }
        val titleTv = TextView(this).apply {
            text = "Buscador de canciones"
            setTextColor(Color.WHITE)
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f)
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            maxLines = 1
            ellipsize = TextUtils.TruncateAt.END
        }
        val subTv = TextView(this).apply {
            text = "Entrá a una página con acordes para importarlos"
            setTextColor(Color.parseColor("#9CA3AF"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f)
            maxLines = 1
            ellipsize = TextUtils.TruncateAt.END
        }
        titleCol.addView(titleTv)
        titleCol.addView(subTv)

        val importBtn = makeTopBtn("⬇ Importar", "#16A34A", "#FFFFFF").apply {
            setOnClickListener { extractChordsFromBrowser(manual = true) }
        }

        topBar.addView(closeBtn, LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply {
            rightMargin = dp(5)
        })
        topBar.addView(backBtn, LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT))
        topBar.addView(titleCol, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        topBar.addView(importBtn, LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT))

        val prog = ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal).apply {
            max = 100
            progress = 0
            visibility = View.GONE
        }

        val bv = WebView(this).apply {
            setBackgroundColor(Color.parseColor("#0B0D12"))
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.useWideViewPort = true
            settings.loadWithOverviewMode = true
            settings.setSupportZoom(true)
            settings.builtInZoomControls = true
            settings.displayZoomControls = false
            settings.mixedContentMode = WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE
            CookieManager.getInstance().setAcceptCookie(true)
            CookieManager.getInstance().setAcceptThirdPartyCookies(this, true)
            webChromeClient = object : WebChromeClient() {
                override fun onProgressChanged(view: WebView?, newProgress: Int) {
                    prog.progress = newProgress
                    prog.visibility = if (newProgress in 1..99) View.VISIBLE else View.GONE
                }
                override fun onReceivedTitle(view: WebView?, title: String?) {
                    if (!title.isNullOrBlank()) titleTv.text = title
                }
            }
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                    val u = request?.url?.toString() ?: return false
                    if (u.startsWith("http://") || u.startsWith("https://")) return false
                    return true
                }
                override fun onPageFinished(view: WebView?, url: String?) {
                    super.onPageFinished(view, url)
                    val curUrl = url ?: return
                    if (isSearchResultsUrl(curUrl)) {
                        subTv.text = "Elegí una página de acordes (CifraClub, LaCuerda, UG...)"
                        return
                    }
                    subTv.text = "Buscando acordes en esta página..."
                    if (autoImportEnabled && curUrl != lastAutoImportedUrl) {
                        scheduleAutoExtract(curUrl, 950L, allowRetry = true)
                    }
                }
            }
        }

        panel.addView(topBar, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
        panel.addView(prog, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(3)))
        panel.addView(bv, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))

        rootContainer.addView(
            panel,
            FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
        )
        browserPanel = panel
        browserWebView = bv
        browserTitleView = titleTv
        browserSubView = subTv
        browserProgress = prog
    }

    private fun scheduleAutoExtract(expectedUrl: String, delayMs: Long, allowRetry: Boolean) {
        pendingExtractRunnable?.let { mainHandler.removeCallbacks(it) }
        val r = Runnable {
            val panel = browserPanel
            val bv = browserWebView
            if (panel == null || bv == null || panel.visibility != View.VISIBLE) return@Runnable
            if (bv.url != expectedUrl || expectedUrl == lastAutoImportedUrl) return@Runnable
            extractChordsFromBrowser(manual = false) { found ->
                if (!found && allowRetry && browserPanel?.visibility == View.VISIBLE && browserWebView?.url == expectedUrl) {
                    scheduleAutoExtract(expectedUrl, 1600L, allowRetry = false)
                }
            }
        }
        pendingExtractRunnable = r
        mainHandler.postDelayed(r, delayMs)
    }

    private fun openSongWebBrowser(query: String, autoImport: Boolean) {
        runOnUiThread {
            ensureSongBrowserPanel()
            autoImportEnabled = autoImport
            lastAutoImportedUrl = ""
            pendingExtractRunnable?.let { mainHandler.removeCallbacks(it) }
            val trimmed = query.trim()
            val url = if (trimmed.startsWith("http://") || trimmed.startsWith("https://")) {
                trimmed
            } else {
                val q = if (trimmed.isNotEmpty()) "$trimmed acordes letra" else "acordes guitarra cifraclub"
                "https://www.google.com/search?q=${URLEncoder.encode(q, "UTF-8")}"
            }
            browserTitleView?.text = if (trimmed.isNotEmpty()) "Buscar: $trimmed" else "Buscar canciones"
            browserSubView?.text = "Cargando resultados de Google..."
            browserPanel?.visibility = View.VISIBLE
            browserWebView?.onResume()
            browserWebView?.clearHistory()
            browserWebView?.loadUrl(url)
        }
    }

    private fun closeSongWebBrowser() {
        runOnUiThread {
            pendingExtractRunnable?.let { mainHandler.removeCallbacks(it) }
            browserPanel?.visibility = View.GONE
            browserWebView?.let { bv ->
                bv.stopLoading()
                bv.loadUrl("about:blank")
                bv.onPause()
            }
        }
    }

    private fun extractChordsFromBrowser(manual: Boolean, onDone: ((Boolean) -> Unit)? = null) {
        val bv = browserWebView ?: run { onDone?.invoke(false); return }
        val curUrl = bv.url ?: ""
        val js = """
            (() => {
              try {
                const chordTok = /^[A-G][#b]?(?:maj|min|m|M|dim|aug|sus|add|º|ø|\+|-)?[0-9]{0,2}(?:(?:sus|add|maj|min|dim|aug|no|b|#)[0-9]{0,2})*(?:\/[A-G][#b]?)?$/;
                const latinTok = /^(?:Do|Re|Mi|Fa|Sol|La|Si)[#b]?(?:m|maj|min|dim|aug|sus|add)?[0-9]{0,2}$/i;
                const scoreText = (txt) => {
                  const lines = String(txt || '').split(/\r?\n/);
                  let chordLines = 0, lyricLines = 0;
                  for (const ln of lines) {
                    const t = ln.trim();
                    if (!t) continue;
                    const toks = t.split(/[\s|()\[\]]+/).filter(Boolean);
                    if (!toks.length) continue;
                    let ch = 0, nn = 0;
                    for (const tk of toks) {
                      if (/^([xX][0-9]+|[0-9]+[xX]|[-–—\/\\.,:;*•·]+)$/.test(tk)) continue;
                      nn++;
                      if (chordTok.test(tk) || latinTok.test(tk)) ch++;
                    }
                    if (nn > 0 && ch / nn >= 0.65 && !(nn === 1 && (toks[0] === 'A' || toks[0] === 'E'))) chordLines++;
                    else if (t.length > 6) lyricLines++;
                  }
                  return { chordLines, lyricLines, len: txt.length };
                };

                const cands = [];
                const pushEl = (el, bonus) => {
                  if (!el) return;
                  const txt = (el.innerText || el.textContent || '').replace(/\u00a0/g, ' ').trim();
                  if (txt.length < 40 || txt.length > 45000) return;
                  const sc = scoreText(txt);
                  cands.push({ txt, chordLines: sc.chordLines, lyricLines: sc.lyricLines, score: sc.chordLines * 14 + Math.min(sc.lyricLines, 60) * 2 + bonus });
                };

                // Priority selectors: CifraClub, Ultimate Guitar, LaCuerda, AcordesWeb, E-Chords, generic <pre>
                document.querySelectorAll('.cifra_cnt pre, #t_body pre, [data-name="tab"] pre, code pre, .js-tab-content pre, pre').forEach(el => pushEl(el, 35));
                document.querySelectorAll('.cifra_cnt, #t_body, .js-tab-content, [class*="chord"], [class*="cifra"], article').forEach(el => pushEl(el, 0));

                cands.sort((a, b) => b.score - a.score);
                const best = cands[0];
                if (!best) return JSON.stringify({ ok: false });

                const getText = (sel) => {
                  const el = document.querySelector(sel);
                  return el ? (el.innerText || el.textContent || '').trim() : '';
                };

                let title = getText('h1.t1') || getText('#t_H1') || getText('h1') || document.title || '';
                let artist = getText('h2.t3 a') || getText('h2.t3') || getText('.t3 a') || getText('header a[href*="/artist/"]') || getText('h2 a') || '';
                let key = getText('#cifra_tom a') || getText('.cifra_tom a') || '';

                // Clean common site suffixes from title
                title = title
                  .replace(/\s*[-|–]\s*(Cifra\s*Club|Ultimate\s*Guitar|LaCuerda(\.net)?|AcordesWeb|E-Chords|Cifras\.com\.br).*$/i, '')
                  .replace(/\s*(Chords|Acordes|Cifra|Tab)\s*(by\s+.*)?$/i, '')
                  .trim();
                if (!artist && title.includes(' - ')) {
                  const parts = title.split(' - ');
                  if (parts.length >= 2) { artist = parts[0].trim(); title = parts.slice(1).join(' - ').trim(); }
                }

                // Clean stray UI lines inside extracted block
                const body = best.txt
                  .split(/\r?\n/)
                  .filter(l => !/^(imprimir|auto-?scroll|cifra club|ver acordes|afinaci[oó]n|transponer|tom:|capotraste)/i.test(l.trim()))
                  .join('\n')
                  .replace(/\n{4,}/g, '\n\n')
                  .trim();

                return JSON.stringify({
                  ok: true,
                  title: title || 'Canción importada',
                  artist,
                  key: key.replace(/^tom:\s*/i, '').trim(),
                  body,
                  chordLines: best.chordLines,
                  url: location.href
                });
              } catch (err) {
                return JSON.stringify({ ok: false, error: String(err) });
              }
            })()
        """.trimIndent()

        bv.evaluateJavascript(js) { raw ->
            try {
                // evaluateJavascript returns a JSON-encoded string literal
                val unwrapped = JSONObject("{\"v\":$raw}").optString("v", "")
                if (unwrapped.isBlank()) {
                    onDone?.invoke(false)
                    return@evaluateJavascript
                }
                val obj = JSONObject(unwrapped)
                val ok = obj.optBoolean("ok", false)
                val chordLines = obj.optInt("chordLines", 0)
                val body = obj.optString("body", "")
                val validAuto = ok && chordLines >= 3 && body.length >= 80
                val validManual = ok && body.length >= 30

                if ((!manual && validAuto) || (manual && validManual)) {
                    lastAutoImportedUrl = curUrl
                    browserSubView?.text = "✓ Acordes importados: ${obj.optString("title")}"
                    val payload = JSONObject.quote(obj.toString())
                    evalJs("window.__onWebSongImported && window.__onWebSongImported(JSON.parse($payload));")
                    closeSongWebBrowser()
                    onDone?.invoke(true)
                } else {
                    if (manual) {
                        browserSubView?.text = "No se encontraron acordes acá. Entrá a la página de la canción."
                    } else {
                        browserSubView?.text = "Navegá hasta los acordes o tocá ⬇ Importar"
                    }
                    onDone?.invoke(false)
                }
            } catch (_: Exception) {
                onDone?.invoke(false)
            }
        }
    }

    private fun currentVersionCode(): Long {
        return try {
            val pi = packageManager.getPackageInfo(packageName, 0)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) pi.longVersionCode else @Suppress("DEPRECATION") pi.versionCode.toLong()
        } catch (_: Exception) { 1L }
    }

    private fun currentVersionName(): String {
        return try {
            packageManager.getPackageInfo(packageName, 0).versionName ?: "1.1.0"
        } catch (_: Exception) { "1.1.0" }
    }

    private fun loadAppEntry() {
        val prefs = getSharedPreferences("gp200_ota", Context.MODE_PRIVATE)
        val vc = currentVersionCode()
        val otaForVc = prefs.getLong("ota_for_vc", -1L)
        val otaHtml = File(filesDir, "www/mobile.html")
        // Use OTA UI only if it was downloaded for the currently installed APK version
        if (otaHtml.exists() && otaForVc == vc) {
            webView.loadUrl("file://${otaHtml.absolutePath}")
        } else {
            webView.loadUrl("file:///android_asset/www/mobile.html")
        }
    }

    private fun requestBtPermissionsIfNeeded() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            if (checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED) {
                requestPermissions(
                    arrayOf(Manifest.permission.BLUETOOTH_CONNECT, Manifest.permission.BLUETOOTH_SCAN),
                    101
                )
            }
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode == FILE_CHOOSER_REQ) {
            val cb = fileChooserCallback
            fileChooserCallback = null
            if (cb != null) {
                val res = if (resultCode == RESULT_OK && data?.data != null) arrayOf(data.data!!) else null
                cb.onReceiveValue(res)
            }
            return
        }
        if (requestCode == GDriveSync.REQ_SIGN_IN) {
            ioPool.execute {
                val res = gdriveSync.handleNativeSignInResult(this@MainActivity, resultCode, data)
                if (!res.optBoolean("pendingConsent", false)) {
                    evalJs("window.__onGDriveAuth && window.__onGDriveAuth(${JSONObject.quote(res.toString())});")
                }
            }
            return
        }
        if (requestCode == GDriveSync.REQ_CONSENT) {
            ioPool.execute {
                val res = gdriveSync.handleConsentResult(resultCode)
                evalJs("window.__onGDriveAuth && window.__onGDriveAuth(${JSONObject.quote(res.toString())});")
            }
            return
        }
        @Suppress("DEPRECATION")
        super.onActivityResult(requestCode, resultCode, data)
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        val panel = browserPanel
        val bv = browserWebView
        if (panel != null && panel.visibility == View.VISIBLE) {
            if (bv != null && bv.canGoBack()) {
                bv.goBack()
            } else {
                closeSongWebBrowser()
            }
            return
        }
        if (activityDestroyed || isDestroyed || isFinishing) return
        webView.evaluateJavascript("window.__onAndroidBack ? window.__onAndroidBack() : false") { res ->
            if (res != "true" && !activityDestroyed && !isDestroyed && !isFinishing) {
                runOnUiThread {
                    if (activityDestroyed || isDestroyed || isFinishing) return@runOnUiThread
                    if (webView.canGoBack()) {
                        webView.goBack()
                    } else {
                        @Suppress("DEPRECATION")
                        super.onBackPressed()
                    }
                }
            }
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        if (requestCode == MIC_PERM_REQ) {
            if (grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                startNativeTunerInternal()
            } else {
                evalJs("window.__onNativeTunerStatus && window.__onNativeTunerStatus('error', 'Permiso de micrófono denegado');")
            }
            return
        }
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
    }

    private fun scheduleUsbAttached() {
        pendingUsbAttachCb?.let { mainHandler.removeCallbacks(it) }
        val r = Runnable {
            pendingUsbAttachCb = null
            evalJs("window.__onUsbAttached && window.__onUsbAttached();")
        }
        pendingUsbAttachCb = r
        mainHandler.postDelayed(r, 240L)
    }

    private fun scheduleUsbDetached(reason: String) {
        pendingUsbDetachCb?.let { mainHandler.removeCallbacks(it) }
        val r = Runnable {
            pendingUsbDetachCb = null
            ioPool.execute { usbMidi.disconnect() }
            evalJs("window.__onUsbDetached && window.__onUsbDetached(${JSONObject.quote(reason)});")
        }
        pendingUsbDetachCb = r
        mainHandler.postDelayed(r, 120L)
    }

    private fun registerUsbHotplugMonitors() {
        val receiver = object : BroadcastReceiver() {
            override fun onReceive(c: Context?, intent: Intent?) {
                when (intent?.action) {
                    UsbManager.ACTION_USB_DEVICE_ATTACHED -> {
                        val attDev = extractUsbDevice(intent)
                        val isBootloader = attDev != null && attDev.vendorId == 0x84EF && attDev.productId == 0x002B
                        if (isBootloader || (::fwFlasher.isInitialized && fwFlasher.isActive())) {
                            evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                        } else {
                            usbMidi.onSystemUsbAttached(attDev)
                            scheduleUsbAttached()
                            evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                        }
                    }
                    UsbManager.ACTION_USB_DEVICE_DETACHED -> {
                        val detDev = extractUsbDevice(intent)
                        val isBootloader = detDev != null && detDev.vendorId == 0x84EF && detDev.productId == 0x002B
                        val isValeton = detDev == null || detDev.vendorId == 0x84EF
                        if (!isBootloader && !(::fwFlasher.isInitialized && fwFlasher.isActive()) &&
                            usbMidi.isConnected && (isValeton || !usbMidi.hasGp200Connected())
                        ) {
                            scheduleUsbDetached("GP-200 USB desconectada")
                        } else {
                            evalJs("window.__onUsbDevicesChanged && window.__onUsbDevicesChanged();")
                        }
                        evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                    }
                }
            }
        }
        val filter = IntentFilter().apply {
            addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED)
            addAction(UsbManager.ACTION_USB_DEVICE_DETACHED)
        }
        try {
            if (Build.VERSION.SDK_INT >= 33) {
                registerReceiver(receiver, filter, Context.RECEIVER_EXPORTED)
            } else {
                @Suppress("UnspecifiedRegisterReceiverFlag")
                registerReceiver(receiver, filter)
            }
            usbAttachReceiver = receiver
        } catch (_: Exception) {}

        val mm = getSystemService(Context.MIDI_SERVICE) as? MidiManager
        if (mm != null) {
            val cb = object : MidiManager.DeviceCallback() {
                override fun onDeviceAdded(device: MidiDeviceInfo?) {
                    val bootPresent = try {
                        val um = getSystemService(Context.USB_SERVICE) as? UsbManager
                        um?.deviceList?.values?.any { it.vendorId == 0x84EF && it.productId == 0x002B } == true
                    } catch (_: Exception) { false }
                    if (bootPresent || (::fwFlasher.isInitialized && fwFlasher.isActive())) {
                        evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                        return
                    }
                    val prod = device?.properties?.getString(MidiDeviceInfo.PROPERTY_PRODUCT) ?: ""
                    val name = device?.properties?.getString(MidiDeviceInfo.PROPERTY_NAME) ?: ""
                    if (prod.contains("Update", true) || name.contains("Update", true) || prod.contains("Boot", true)) {
                        evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                        return
                    }
                    scheduleUsbAttached()
                }

                override fun onDeviceRemoved(device: MidiDeviceInfo?) {
                    if (::fwFlasher.isInitialized && fwFlasher.isActive()) {
                        evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                        return
                    }
                    if (usbMidi.isConnected && (usbMidi.connectedEngine == "midi-mgr" || !usbMidi.hasGp200Connected())) {
                        scheduleUsbDetached("GP-200 USB desconectada")
                    } else {
                        evalJs("window.__onUsbDevicesChanged && window.__onUsbDevicesChanged();")
                    }
                    evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                }
            }
            try {
                mm.registerDeviceCallback(cb, mainHandler)
                midiDeviceCallback = cb
            } catch (_: Exception) {}
        }
    }

    private fun unregisterUsbHotplugMonitors() {
        usbAttachReceiver?.let {
            try { unregisterReceiver(it) } catch (_: Exception) {}
        }
        usbAttachReceiver = null
        midiDeviceCallback?.let { cb ->
            try {
                val mm = getSystemService(Context.MIDI_SERVICE) as? MidiManager
                mm?.unregisterDeviceCallback(cb)
            } catch (_: Exception) {}
        }
        midiDeviceCallback = null
    }

    private fun extractUsbDevice(intent: Intent?): UsbDevice? {
        if (intent == null) return null
        return try {
            if (Build.VERSION.SDK_INT >= 33) {
                intent.getParcelableExtra(UsbManager.EXTRA_DEVICE, UsbDevice::class.java)
            } else {
                @Suppress("DEPRECATION")
                intent.getParcelableExtra(UsbManager.EXTRA_DEVICE)
            }
        } catch (_: Exception) {
            null
        }
    }

    private fun usbAutoLaunchComponent(): ComponentName =
        ComponentName(this, "$packageName.UsbAutoLaunchActivity")

    private fun isUsbAutoLaunchEnabled(): Boolean {
        return try {
            val st = packageManager.getComponentEnabledSetting(usbAutoLaunchComponent())
            st != PackageManager.COMPONENT_ENABLED_STATE_DISABLED
        } catch (_: Exception) {
            true
        }
    }

    private fun setUsbAutoLaunchEnabled(enabled: Boolean): Boolean {
        return try {
            val next = if (enabled) {
                PackageManager.COMPONENT_ENABLED_STATE_ENABLED
            } else {
                PackageManager.COMPONENT_ENABLED_STATE_DISABLED
            }
            packageManager.setComponentEnabledSetting(
                usbAutoLaunchComponent(),
                next,
                PackageManager.DONT_KILL_APP
            )
            true
        } catch (_: Exception) {
            false
        }
    }

    override fun onNewIntent(intent: Intent?) {
        super.onNewIntent(intent)
        if (intent?.action == UsbManager.ACTION_USB_DEVICE_ATTACHED) {
            val attDev = extractUsbDevice(intent)
            val isBootloader = attDev != null && attDev.vendorId == 0x84EF && attDev.productId == 0x002B
            if (isBootloader || (::fwFlasher.isInitialized && fwFlasher.isActive())) {
                mainHandler.postDelayed({
                    evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                }, 220L)
            } else {
                launchedByUsb = true
                usbMidi.onSystemUsbAttached(attDev)
                mainHandler.postDelayed({
                    evalJs("window.__onUsbAttached && window.__onUsbAttached();")
                    evalJs("window.__onFwUsbChanged && window.__onFwUsbChanged();")
                }, 220L)
            }
        } else if (intent?.data?.scheme == "com.gp200.modstudio") {
            val redirUri = intent.data!!
            ioPool.execute {
                val res = try {
                    gdriveSync.handleRedirectUri(redirUri)
                } catch (e: Exception) {
                    JSONObject().put("ok", false).put("error", e.message ?: "Error OAuth Google Drive")
                }
                evalJs("window.__onGDriveAuth && window.__onGDriveAuth(${JSONObject.quote(res.toString())});")
            }
        } else {
            handleIncomingFileIntent(intent)
        }
    }

    @Suppress("DEPRECATION")
    private fun handleIncomingFileIntent(inIntent: Intent?) {
        val act = inIntent?.action ?: return
        val uri: Uri? = when (act) {
            Intent.ACTION_VIEW -> inIntent.data
            Intent.ACTION_SEND -> if (Build.VERSION.SDK_INT >= 33) {
                inIntent.getParcelableExtra(Intent.EXTRA_STREAM, Uri::class.java)
            } else {
                inIntent.getParcelableExtra(Intent.EXTRA_STREAM)
            }
            else -> null
        }
        if (uri == null) return
        ioPool.execute {
            try {
                var displayName = ""
                try {
                    contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { c ->
                        if (c.moveToFirst()) {
                            val n = c.getString(0)
                            if (!n.isNullOrBlank()) displayName = n
                        }
                    }
                } catch (_: Exception) {}
                if (displayName.isBlank()) {
                    displayName = uri.lastPathSegment?.substringAfterLast('/') ?: "archivo"
                }
                val raw = contentResolver.openInputStream(uri)?.use { ins ->
                    val buf = java.io.ByteArrayOutputStream()
                    val tmp = ByteArray(16384)
                    var total = 0
                    val lowerHint = displayName.lowercase(Locale.ROOT)
                    val maxBytes = if (lowerHint.endsWith(".bin")) 24 * 1024 * 1024 else 8 * 1024 * 1024
                    while (true) {
                        val r = ins.read(tmp)
                        if (r <= 0) break
                        total += r
                        if (total > maxBytes) return@execute
                        buf.write(tmp, 0, r)
                    }
                    buf.toByteArray()
                } ?: return@execute
                if (raw.size < 32) return@execute

                val lower = displayName.lowercase(Locale.ROOT)
                val headAscii = String(raw, 0, minOf(512, raw.size), Charsets.ISO_8859_1)
                if (raw.size >= 92 && headAscii.startsWith("FRMW")) {
                    try {
                        val staged = fwFlasher.inspectAndStageRaw(raw, displayName)
                        mainHandler.post {
                            evalJs("window.__onIncomingFirmwareBin && window.__onIncomingFirmwareBin(${JSONObject.quote(staged.toString())});")
                        }
                    } catch (e: Exception) {
                        val errMsg = e.message ?: "Archivo .bin de firmware inválido"
                        mainHandler.post {
                            evalJs("window.toast && window.toast(${JSONObject.quote(errMsg)}, true);")
                        }
                    }
                    return@execute
                }
                if (raw.size > 6 * 1024 * 1024) return@execute
                val isPrst = raw.size <= 131072 && (lower.endsWith(".prst") || headAscii.contains("TSRP"))
                val isWav = lower.endsWith(".wav") || lower.endsWith(".ir") ||
                    (raw.size >= 12 && headAscii.startsWith("RIFF") && headAscii.substring(8, 12) == "WAVE")
                val isGpScene = lower.endsWith(".gpscene") || headAscii.contains("sceneSnapshotBase64")
                val isSnaptone = lower.endsWith(".clo") || lower.endsWith(".snt") || lower.endsWith(".snaptone")
                val isNam = lower.endsWith(".nam") || (
                    (lower.endsWith(".json") || headAscii.trimStart().startsWith("{")) &&
                        (headAscii.contains("\"architecture\"") || headAscii.contains("\"weights\"") || headAscii.contains("\"metadata\""))
                )

                val kind = when {
                    isPrst -> "prst"
                    isWav -> "wav"
                    isGpScene -> "gpscene"
                    isSnaptone -> "snaptone"
                    isNam -> "nam"
                    else -> return@execute
                }

                // Ensure clean extension even when WhatsApp strips it (e.g. DOC-20261217-WA0001)
                val expectedExt = when (kind) {
                    "prst" -> ".prst"
                    "wav" -> ".wav"
                    "gpscene" -> ".gpscene"
                    "snaptone" -> ".clo"
                    else -> ".nam"
                }
                val cleanName = if (
                    lower.endsWith(expectedExt) ||
                    (kind == "wav" && lower.endsWith(".ir")) ||
                    (kind == "snaptone" && (lower.endsWith(".snt") || lower.endsWith(".snaptone")))
                ) {
                    displayName
                } else {
                    "${displayName.substringBeforeLast('.')}$expectedExt"
                }

                val b64 = Base64.encodeToString(raw, Base64.NO_WRAP)
                pendingIncomingFile = Triple(kind, cleanName, b64)
                if (webPageReady) {
                    mainHandler.post { deliverPendingIncomingFile() }
                }
            } catch (_: Exception) {}
        }
    }

    private fun deliverPendingIncomingFile() {
        if (!webPageReady) return
        val item = pendingIncomingFile ?: return
        val kindJson = JSONObject.quote(item.first)
        val nameJson = JSONObject.quote(item.second)
        val b64Json = JSONObject.quote(item.third)
        evalJs(
            "if(typeof window.__onAndroidIncomingFile==='function'){window.__onAndroidIncomingFile($kindJson,$nameJson,$b64Json);}" +
            "else if($kindJson==='prst'&&typeof window.__onAndroidIncomingPrst==='function'){window.__onAndroidIncomingPrst($nameJson,$b64Json);}"
        )
        pendingIncomingFile = null
    }

    override fun onResume() {
        super.onResume()
        evalJs("window.__onAppResume && window.__onAppResume();")
        if (pendingIncomingFile != null && webPageReady) {
            mainHandler.postDelayed({ deliverPendingIncomingFile() }, 250L)
        }
        if (pendingApkInstallAfterPerm && (Build.VERSION.SDK_INT < Build.VERSION_CODES.O || packageManager.canRequestPackageInstalls())) {
            pendingApkInstallAfterPerm = false
            val cachedApk = File(cacheDir, "update.apk")
            if (cachedApk.exists() && cachedApk.length() >= 100_000L) {
                mainHandler.postDelayed({ launchPackageInstallerSession(cachedApk) }, 280L)
            }
        }
    }

    private fun ensurePkgInstallReceiver() {
        if (pkgInstallReceiver != null) return
        val rcv = object : BroadcastReceiver() {
            override fun onReceive(context: Context?, intent: Intent?) {
                if (intent == null) return
                val status = intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE)
                val msg = intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE) ?: ""
                when (status) {
                    PackageInstaller.STATUS_PENDING_USER_ACTION -> {
                        @Suppress("DEPRECATION")
                        val confirmIntent: Intent? = if (Build.VERSION.SDK_INT >= 33) {
                            intent.getParcelableExtra(Intent.EXTRA_INTENT, Intent::class.java)
                        } else {
                            intent.getParcelableExtra(Intent.EXTRA_INTENT)
                        }
                        if (confirmIntent != null) {
                            try {
                                confirmIntent.addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP)
                                startActivity(confirmIntent)
                                evalJs("window.__onOtaStatus && window.__onOtaStatus('apk_ready', 'Instalador del sistema abierto · Tocá Actualizar.');")
                            } catch (e: Exception) {
                                // Fallback to classic ACTION_VIEW if confirmIntent fails
                                fallbackViewInstallApk()
                            }
                        } else {
                            fallbackViewInstallApk()
                        }
                    }
                    PackageInstaller.STATUS_SUCCESS -> {
                        evalJs("window.__onOtaStatus && window.__onOtaStatus('ui_done', '¡Live Studio actualizado!');")
                    }
                    PackageInstaller.STATUS_FAILURE_ABORTED -> {
                        evalJs("window.__onOtaStatus && window.__onOtaStatus('apk_ready', 'Instalación cancelada · Tocá Instalar APK cuando quieras.');")
                    }
                    PackageInstaller.STATUS_FAILURE_CONFLICT -> {
                        evalJs("window.__onOtaStatus && window.__onOtaStatus('error', 'Firma distinta a la instalada. Desinstalá la versión anterior o instalá el APK manualmente.');")
                    }
                    else -> {
                        val detail = if (msg.isNotBlank()) " ($msg)" else ""
                        evalJs("window.__onOtaStatus && window.__onOtaStatus('error', ${JSONObject.quote("Android no pudo instalar el APK$detail")});")
                    }
                }
            }
        }
        pkgInstallReceiver = rcv
        val filter = IntentFilter(ACTION_PKG_INSTALL_RESULT)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            registerReceiver(rcv, filter, Context.RECEIVER_NOT_EXPORTED)
        } else {
            @Suppress("UnspecifiedRegisterReceiverFlag")
            registerReceiver(rcv, filter)
        }
    }

    private fun fallbackViewInstallApk() {
        try {
            val installIntent = Intent(Intent.ACTION_VIEW).apply {
                setDataAndType(ApkFileProvider.UPDATE_URI, "application/vnd.android.package-archive")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(installIntent)
            evalJs("window.__onOtaStatus && window.__onOtaStatus('apk_ready', 'Instalador abierto. Tocá Actualizar.');")
        } catch (e: Exception) {
            evalJs("window.__onOtaStatus && window.__onOtaStatus('error', ${JSONObject.quote("No se pudo abrir el instalador: ${e.message}")});")
        }
    }

    private fun launchPackageInstallerSession(apkFile: File) {
        if (!apkFile.exists() || apkFile.length() < 100_000L) {
            evalJs("window.__onOtaStatus && window.__onOtaStatus('error', 'El APK descargado está incompleto. Reintentá.');")
            return
        }
        val magic = ByteArray(2)
        try {
            apkFile.inputStream().use { it.read(magic) }
        } catch (_: Exception) {}
        if (magic[0] != 0x50.toByte() || magic[1] != 0x4B.toByte()) {
            evalJs("window.__onOtaStatus && window.__onOtaStatus('error', 'El archivo descargado no es un APK válido. Reintentá en un momento.');")
            return
        }

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && !packageManager.canRequestPackageInstalls()) {
            pendingApkInstallAfterPerm = true
            evalJs("window.__onOtaStatus && window.__onOtaStatus('perm_needed', 'Activá \"Instalar apps desconocidas\" para Live Studio; al volver se abrirá el instalador.');")
            try {
                startActivity(
                    Intent(
                        android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:$packageName")
                    )
                )
            } catch (e: Exception) {
                evalJs("window.__onOtaStatus && window.__onOtaStatus('error', 'Activá el permiso de fuentes desconocidas en Ajustes de Android.');")
            }
            return
        }

        ensurePkgInstallReceiver()
        ioPool.execute {
            var session: PackageInstaller.Session? = null
            try {
                val pi = packageManager.packageInstaller
                val params = PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL)
                params.setAppPackageName(packageName)
                val sessionId = pi.createSession(params)
                session = pi.openSession(sessionId)
                apkFile.inputStream().use { inp ->
                    session.openWrite("live_studio_update.apk", 0, apkFile.length()).use { out ->
                        val buf = ByteArray(32768)
                        while (true) {
                            val r = inp.read(buf)
                            if (r <= 0) break
                            out.write(buf, 0, r)
                        }
                        session.fsync(out)
                    }
                }
                val callbackIntent = Intent(ACTION_PKG_INSTALL_RESULT).apply {
                    setPackage(packageName)
                }
                val piFlags = PendingIntent.FLAG_UPDATE_CURRENT or
                    (if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) PendingIntent.FLAG_MUTABLE else 0)
                val pending = PendingIntent.getBroadcast(this@MainActivity, sessionId, callbackIntent, piFlags)
                session.commit(pending.intentSender)
                session.close()
                session = null
            } catch (e: Exception) {
                try { session?.abandon() } catch (_: Exception) {}
                try { session?.close() } catch (_: Exception) {}
                runOnUiThread { fallbackViewInstallApk() }
            }
        }
    }

    override fun onPause() {
        val wasRunning = tunerRunning
        stopNativeTunerInternal()
        if (wasRunning) {
            evalJs("window.__onNativeTunerStatus && window.__onNativeTunerStatus('paused', '');")
        }
        super.onPause()
    }

    override fun onDestroy() {
        activityDestroyed = true
        mainHandler.removeCallbacksAndMessages(null)
        pkgInstallReceiver?.let { try { unregisterReceiver(it) } catch (_: Exception) {} }
        pkgInstallReceiver = null
        if (!(::fwFlasher.isInitialized && fwFlasher.isActive())) {
            WifiKeepAliveService.stop(this)
        }
        unregisterUsbHotplugMonitors()
        fileChooserCallback?.onReceiveValue(null)
        fileChooserCallback = null
        stopNativeTunerInternal()
        closeBluetooth()
        ioPool.shutdownNow()
        usbApiExec.shutdownNow()
        tunerExec.shutdownNow()
        usbMidi.disconnectNow()
        try { webView.destroy() } catch (_: Exception) {}
        try { browserWebView?.destroy() } catch (_: Exception) {}
        super.onDestroy()
    }

    private fun stopNativeTunerInternal() {
        tunerSessionId.incrementAndGet()
        tunerRunning = false
        val rec = tunerRecord
        if (rec != null) {
            // Only signal stop() here; worker thread's finally block releases AudioRecord safely after read() exits!
            try { rec.stop() } catch (_: Exception) {}
        }
    }

    @SuppressLint("MissingPermission")
    private fun startNativeTunerInternal() {
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            runOnUiThread {
                requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), MIC_PERM_REQ)
            }
            return
        }
        stopNativeTunerInternal()
        val sid = tunerSessionId.incrementAndGet()
        tunerRunning = true

        tunerExec.execute {
            val sr = 44100
            val winSize = 4096
            val hopSize = 1024
            val minBuf = AudioRecord.getMinBufferSize(sr, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
            val bufBytes = maxOf(minBuf * 2, winSize * 2)

            // Prefer UNPROCESSED raw mic (no Android voice high-pass filter cutting low E2 / Drop D!)
            val sources = intArrayOf(
                MediaRecorder.AudioSource.UNPROCESSED,
                MediaRecorder.AudioSource.VOICE_RECOGNITION,
                MediaRecorder.AudioSource.MIC
            )
            var rec: AudioRecord? = null
            for (src in sources) {
                try {
                    val cand = AudioRecord(src, sr, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, bufBytes)
                    if (cand.state == AudioRecord.STATE_INITIALIZED) {
                        rec = cand
                        break
                    } else {
                        cand.release()
                    }
                } catch (_: Exception) {}
            }
            if (rec == null || tunerSessionId.get() != sid) {
                if (rec != null) try { rec.release() } catch (_: Exception) {}
                if (tunerSessionId.get() == sid) {
                    tunerRunning = false
                    evalJs("window.__onNativeTunerStatus && window.__onNativeTunerStatus('error', 'No se pudo iniciar el micrófono');")
                }
                return@execute
            }

            tunerRecord = rec
            if (!tunerRunning || tunerSessionId.get() != sid) {
                try { rec.release() } catch (_: Exception) {}
                if (tunerRecord === rec) tunerRecord = null
                return@execute
            }
            try {
                rec.startRecording()
                if (tunerRunning && tunerSessionId.get() == sid) {
                    evalJs("window.__onNativeTunerStatus && window.__onNativeTunerStatus('started', '');")
                }

                val ring = FloatArray(winSize)
                val centered = FloatArray(winSize)
                val pcm = ShortArray(hopSize)
                val half = winSize / 2
                val minTau = 24   // ~1837 Hz (Violin, Mandolin, Charango, Walaycho)
                val maxTau = 1660 // ~26.5 Hz (5/6-string Bass B0 & Drop A!)
                val diff = FloatArray(maxTau + 2)
                val cmndf = FloatArray(maxTau + 2)
                var filled = 0
                var silentHops = 0
                var lastPitchEmitMs = 0L

                while (tunerRunning && tunerSessionId.get() == sid) {
                    val read = rec.read(pcm, 0, hopSize)
                    if (read < 0) break
                    if (read == 0) continue

                    // Shift ring buffer and append normalized PCM samples
                    System.arraycopy(ring, read, ring, 0, winSize - read)
                    for (i in 0 until read) {
                        ring[winSize - read + i] = pcm[i] / 32768f
                    }
                    if (filled < winSize) {
                        filled += read
                        if (filled < winSize) continue
                    }
                    var mean = 0f
                    for (i in 0 until winSize) mean += ring[i]
                    mean /= winSize

                    var energy = 0.0
                    for (i in 0 until winSize) {
                        val v = ring[i] - mean
                        centered[i] = v
                        energy += (v * v).toDouble()
                    }
                    val rms = sqrt(energy / winSize).toFloat()
                    if (rms < 0.007f) {
                        // Throttle silence updates to ~6 Hz to save CPU/battery on mobile
                        if (silentHops++ % 7 == 0) {
                            evalJs(String.format(Locale.US, "window.__onNativeTunerPitch && window.__onNativeTunerPitch(0, 0, %.5f);", rms))
                        }
                        continue
                    }
                    silentHops = 0

                    // YIN difference function
                    for (tau in 1..maxTau) {
                        var sum = 0f
                        var i = 0
                        while (i < half) {
                            val d = centered[i] - centered[i + tau]
                            sum += d * d
                            i++
                        }
                        diff[tau] = sum
                    }

                    // Cumulative Mean Normalized Difference (CMNDF)
                    cmndf[0] = 1f
                    var running = 0f
                    for (tau in 1..maxTau) {
                        running += diff[tau]
                        cmndf[tau] = if (running > 0f) (diff[tau] * tau) / running else 1f
                    }

                    var tauEst = -1
                    var t = minTau
                    while (t <= maxTau) {
                        if (cmndf[t] < 0.14f) {
                            while (t + 1 <= maxTau && cmndf[t + 1] < cmndf[t]) t++
                            tauEst = t
                            break
                        }
                        t++
                    }
                    if (tauEst < 0) {
                        var minV = 1f
                        for (k in minTau..maxTau) {
                            if (cmndf[k] < minV) { minV = cmndf[k]; tauEst = k }
                        }
                        if (minV > 0.24f) {
                            evalJs(String.format(Locale.US, "window.__onNativeTunerPitch && window.__onNativeTunerPitch(0, %.3f, %.5f);", 1f - minV, rms))
                            continue
                        }
                    }

                    // Parabolic interpolation around tauEst for sub-sample precision (<0.3 cents)
                    var betterTau = tauEst.toDouble()
                    if (tauEst > 1 && tauEst < maxTau) {
                        val s0 = cmndf[tauEst - 1].toDouble()
                        val s1 = cmndf[tauEst].toDouble()
                        val s2 = cmndf[tauEst + 1].toDouble()
                        val denom = 2.0 * (2.0 * s1 - s2 - s0)
                        if (abs(denom) > 1e-9) {
                            val shift = (s2 - s0) / denom
                            if (abs(shift) < 1.0) betterTau = tauEst + shift
                        }
                    }

                    val freq = sr.toDouble() / betterTau
                    val clarity = (1f - cmndf[tauEst]).coerceIn(0f, 1f)
                    val nowEmit = android.os.SystemClock.elapsedRealtime()
                    if (nowEmit - lastPitchEmitMs >= 50L) {
                        lastPitchEmitMs = nowEmit
                        evalJs(String.format(Locale.US, "window.__onNativeTunerPitch && window.__onNativeTunerPitch(%.3f, %.3f, %.5f);", freq, clarity, rms))
                    }
                }
            } catch (e: Exception) {
                if (tunerRunning && tunerSessionId.get() == sid) {
                    val msg = e.message ?: "Error de micrófono"
                    evalJs("window.__onNativeTunerStatus && window.__onNativeTunerStatus('error', ${JSONObject.quote(msg)});")
                }
            } finally {
                try { rec.stop() } catch (_: Exception) {}
                try { rec.release() } catch (_: Exception) {}
                if (tunerRecord === rec) tunerRecord = null
                if (tunerSessionId.get() == sid) tunerRunning = false
            }
        }
    }

    private fun evalJs(script: String) {
        if (activityDestroyed || isDestroyed || isFinishing) return
        runOnUiThread {
            if (activityDestroyed || isDestroyed || isFinishing) return@runOnUiThread
            try {
                webView.evaluateJavascript(script, null)
            } catch (_: Exception) {}
        }
    }

    private fun closeBluetooth() {
        try { btOut?.close() } catch (_: Exception) {}
        try { btSocket?.close() } catch (_: Exception) {}
        btOut = null
        btSocket = null
    }

    @SuppressLint("MissingPermission")
    private fun openRfcommWithFallback(adapter: BluetoothAdapter, device: BluetoothDevice): BluetoothSocket {
        try { adapter.cancelDiscovery() } catch (_: Exception) {}
        val errors = mutableListOf<String>()

        // 1. Standard secure SPP
        try {
            val s = device.createRfcommSocketToServiceRecord(sppUuid)
            s.connect()
            return s
        } catch (e: Exception) {
            errors.add("SPP: ${e.message}")
        }

        // 2. Insecure SPP (fixes Samsung/BlueZ strict bonding mismatch)
        try {
            val s = device.createInsecureRfcommSocketToServiceRecord(sppUuid)
            s.connect()
            return s
        } catch (e: Exception) {
            errors.add("SPP-insecure: ${e.message}")
        }

        // 3. Direct RFCOMM channel 14 (matches Linux bt_bridge.py even if SDP cache is stale)
        try {
            val m = device.javaClass.getMethod("createRfcommSocket", Int::class.javaPrimitiveType)
            val s = m.invoke(device, 14) as BluetoothSocket
            s.connect()
            return s
        } catch (e: Exception) {
            errors.add("Ch14: ${e.message}")
        }

        throw IllegalStateException("No se pudo abrir enlace RFCOMM (${errors.lastOrNull() ?: "sin respuesta"}). Verificá que tu PC esté emparejada en Ajustes → Bluetooth.")
    }

    inner class GP200Bridge {

        @JavascriptInterface
        fun setWifiKeepAlive(active: Boolean, baseUrl: String, pin: String): Boolean {
            return try {
                if (active && baseUrl.isNotBlank()) {
                    WifiKeepAliveService.start(this@MainActivity, baseUrl, pin)
                } else {
                    WifiKeepAliveService.stop(this@MainActivity)
                }
                true
            } catch (_: Exception) {
                false
            }
        }

        private fun assetFolder(kind: String): String = when (kind.lowercase(Locale.ROOT)) {
            "wav", "ir" -> "ir-library"
            "snaptone", "clo", "snt" -> "snaptone-library"
            "gpscene", "scenes" -> "scenes"
            "prst", "presets" -> "offline-presets"
            else -> "nam-library"
        }

        @JavascriptInterface
        fun saveImportedAsset(kind: String, filename: String, base64Content: String): String {
            return try {
                val folder = assetFolder(kind)
                val safeName = filename.replace(Regex("[^a-zA-Z0-9._\\- ]"), "_").trim().ifEmpty { "archivo.bin" }
                val dir = File(filesDir, "library/$folder").apply { mkdirs() }
                val out = File(dir, safeName)
                val raw = Base64.decode(base64Content, Base64.DEFAULT)
                FileOutputStream(out).use { it.write(raw) }
                JSONObject().put("ok", true).put("folder", folder).put("filename", safeName).put("size", raw.size).toString()
            } catch (e: Exception) {
                JSONObject().put("ok", false).put("error", e.message ?: "Error guardando archivo").toString()
            }
        }

        @JavascriptInterface
        fun listImportedAssets(kind: String): String {
            return try {
                val folder = assetFolder(kind)
                val dir = File(filesDir, "library/$folder")
                val arr = JSONArray()
                dir.listFiles()?.sortedByDescending { it.lastModified() }?.forEach { f ->
                    if (f.isFile) {
                        arr.put(JSONObject().put("filename", f.name).put("size", f.length()).put("folder", folder))
                    }
                }
                arr.toString()
            } catch (_: Exception) {
                "[]"
            }
        }

        @JavascriptInterface
        fun readImportedAssetBase64(kind: String, filename: String): String {
            return try {
                val folder = assetFolder(kind)
                val safeName = File(filename).name
                val f = File(File(filesDir, "library/$folder"), safeName)
                if (!f.isFile) return ""
                Base64.encodeToString(f.readBytes(), Base64.NO_WRAP)
            } catch (_: Exception) {
                ""
            }
        }

        @JavascriptInterface
        fun deleteImportedAsset(kind: String, filename: String): String {
            return try {
                val folder = assetFolder(kind)
                val safeName = File(filename).name
                val f = File(File(filesDir, "library/$folder"), safeName)
                val deleted = if (f.isFile) f.delete() else false
                JSONObject().put("ok", deleted).put("filename", safeName).toString()
            } catch (e: Exception) {
                JSONObject().put("ok", false).put("error", e.message ?: "Error eliminando archivo").toString()
            }
        }

        @JavascriptInterface
        fun haptic() {
            try {
                val vib = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    val vm = getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as VibratorManager
                    vm.defaultVibrator
                } else {
                    @Suppress("DEPRECATION")
                    getSystemService(Context.VIBRATOR_SERVICE) as Vibrator
                }
                vib.vibrate(VibrationEffect.createOneShot(16, VibrationEffect.DEFAULT_AMPLITUDE))
            } catch (_: Exception) {}
        }

        @JavascriptInterface
        fun setOrientation(mode: String) {
            runOnUiThread {
                try {
                    requestedOrientation = when (mode.lowercase(Locale.ROOT)) {
                        "landscape" -> ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                        "portrait" -> ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
                        else -> ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
                    }
                } catch (_: Exception) {}
            }
        }

        @JavascriptInterface
        fun openExternalUrl(url: String) {
            try {
                val u = url.trim()
                if (!u.startsWith("https://", ignoreCase = true) && !u.startsWith("http://", ignoreCase = true)) return
                val i = Intent(Intent.ACTION_VIEW, Uri.parse(u))
                startActivity(i)
            } catch (_: Exception) {}
        }

        @JavascriptInterface
        fun openBluetoothSettings() {
            try {
                startActivity(Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS))
            } catch (_: Exception) {}
        }

        @JavascriptInterface
        fun discoverPc() {
            ioPool.execute {
                val found = JSONArray()
                val seen = HashSet<String>()
                var sock: DatagramSocket? = null
                var mLock: android.net.wifi.WifiManager.MulticastLock? = null
                val localPrefixes = LinkedHashSet<String>()
                try {
                    val wm = applicationContext.getSystemService(Context.WIFI_SERVICE) as? android.net.wifi.WifiManager
                    mLock = wm?.createMulticastLock("gp200_discover")?.apply {
                        setReferenceCounted(false)
                        acquire()
                    }
                } catch (_: Exception) {}
                try {
                    sock = DatagramSocket()
                    sock.broadcast = true
                    sock.soTimeout = 1100
                    val msg = "GP200_DISCOVER".toByteArray(Charsets.UTF_8)
                    val targets = LinkedHashSet<InetAddress>()
                    try { targets.add(InetAddress.getByName("255.255.255.255")) } catch (_: Exception) {}
                    try {
                        val ifaces = java.net.NetworkInterface.getNetworkInterfaces()
                        while (ifaces != null && ifaces.hasMoreElements()) {
                            val nif = ifaces.nextElement()
                            if (!nif.isUp || nif.isLoopback) continue
                            val nName = (nif.name ?: "").lowercase(Locale.US)
                            val isVpnOrCell = nName.startsWith("tun") || nName.startsWith("ppp") || nName.startsWith("rmnet") || nName.startsWith("ccmni")
                            for (ia in nif.interfaceAddresses) {
                                val bcast = ia.broadcast
                                if (bcast != null && !isVpnOrCell) targets.add(bcast)
                                val addr = ia.address?.hostAddress ?: ""
                                if (!isVpnOrCell && addr.count { it == '.' } == 3 && !addr.startsWith("127.")) {
                                    val parts = addr.split(".")
                                    val p0 = parts[0].toIntOrNull() ?: 0
                                    val p1 = parts[1].toIntOrNull() ?: 0
                                    val isLan = p0 == 192 && p1 == 168 || p0 == 10 || (p0 == 172 && p1 in 16..31)
                                    if (isLan) localPrefixes.add("${parts[0]}.${parts[1]}.${parts[2]}")
                                }
                            }
                        }
                    } catch (_: Exception) {}
                    for (t in targets) {
                        try { sock.send(DatagramPacket(msg, msg.size, t, 18421)) } catch (_: Exception) {}
                    }

                    val buf = ByteArray(1024)
                    val endAt = System.currentTimeMillis() + 1200
                    while (System.currentTimeMillis() < endAt) {
                        try {
                            val resp = DatagramPacket(buf, buf.size)
                            sock.receive(resp)
                            val str = String(resp.data, 0, resp.length, Charsets.UTF_8)
                            val obj = JSONObject(str)
                            val ip = resp.address.hostAddress ?: continue
                            if (obj.optString("app") == "gp200-mod-studio" && seen.add(ip)) {
                                obj.put("ip", ip)
                                found.put(obj)
                            }
                        } catch (_: Exception) {
                            break
                        }
                    }
                } catch (_: Exception) {
                } finally {
                    try { sock?.close() } catch (_: Exception) {}
                    try { if (mLock?.isHeld == true) mLock.release() } catch (_: Exception) {}
                }

                // Fallback: fast parallel TCP/HTTP subnet sweep on port 18420 if UDP broadcast was blocked by router/firewall/hotspot
                if (found.length() == 0 && localPrefixes.isNotEmpty()) {
                    val scanPool = Executors.newFixedThreadPool(32)
                    val latch = java.util.concurrent.CountDownLatch(localPrefixes.size * 254)
                    for (prefix in localPrefixes) {
                        for (host in 1..254) {
                            val ip = "$prefix.$host"
                            scanPool.execute {
                                var s: java.net.Socket? = null
                                var conn: HttpURLConnection? = null
                                try {
                                    s = java.net.Socket()
                                    s.connect(java.net.InetSocketAddress(ip, 18420), 220)
                                    s.close()
                                    s = null
                                    conn = URL("http://$ip:18420/api/mobile/version").openConnection() as HttpURLConnection
                                    conn.connectTimeout = 500
                                    conn.readTimeout = 600
                                    if (conn.responseCode == 200) {
                                        val body = conn.inputStream.bufferedReader().use { it.readText() }
                                        if (body.contains("uiHash") || body.contains("version")) {
                                            synchronized(seen) {
                                                if (seen.add(ip)) {
                                                    val obj = JSONObject()
                                                    obj.put("app", "gp200-mod-studio")
                                                    obj.put("name", "Live Studio PC")
                                                    obj.put("ip", ip)
                                                    obj.put("port", 18420)
                                                    found.put(obj)
                                                }
                                            }
                                        }
                                    }
                                } catch (_: Exception) {
                                } finally {
                                    try { s?.close() } catch (_: Exception) {}
                                    try { conn?.disconnect() } catch (_: Exception) {}
                                    latch.countDown()
                                }
                            }
                        }
                    }
                    try { latch.await(3200, java.util.concurrent.TimeUnit.MILLISECONDS) } catch (_: Exception) {}
                    try { scanPool.shutdownNow() } catch (_: Exception) {}
                }

                val quoted = synchronized(seen) { JSONObject.quote(found.toString()) }
                evalJs("window.__onPcDiscovered && window.__onPcDiscovered($quoted);")
            }
        }

        @SuppressLint("MissingPermission")
        @JavascriptInterface
        fun btListPaired(): String {
            val res = JSONObject()
            val arr = JSONArray()
            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
                    checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED
                ) {
                    requestBtPermissionsIfNeeded()
                    res.put("error", "Falta permiso 'Dispositivos cercanos' en Android. Aceptalo y tocá ↻.")
                    res.put("devices", arr)
                    return res.toString()
                }
                val bm = getSystemService(Context.BLUETOOTH_SERVICE) as BluetoothManager
                val adapter = bm.adapter
                if (adapter == null || !adapter.isEnabled) {
                    res.put("error", "Bluetooth apagado en tu teléfono.")
                    res.put("devices", arr)
                    return res.toString()
                }
                for (dev in adapter.bondedDevices) {
                    arr.put(JSONObject().apply {
                        put("name", dev.name ?: dev.address)
                        put("mac", dev.address)
                    })
                }
                res.put("devices", arr)
            } catch (e: Exception) {
                res.put("error", e.message ?: "Error leyendo Bluetooth")
                res.put("devices", arr)
            }
            return res.toString()
        }

        @SuppressLint("MissingPermission")
        @JavascriptInterface
        fun btConnectAsync(mac: String, name: String) {
            val gen = btConnectGen.incrementAndGet()
            ioPool.execute {
                closeBluetooth()
                try {
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
                        checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED
                    ) {
                        throw SecurityException("Falta permiso de Bluetooth (BLUETOOTH_CONNECT). Concedelo en Ajustes.")
                    }
                    val bm = getSystemService(Context.BLUETOOTH_SERVICE) as BluetoothManager
                    val adapter = bm.adapter ?: throw IllegalStateException("Sin adaptador Bluetooth.")
                    if (!adapter.isEnabled) throw IllegalStateException("Activá el Bluetooth del teléfono.")
                    val device = adapter.getRemoteDevice(mac.trim().uppercase())
                    val socket = openRfcommWithFallback(adapter, device)
                    if (btConnectGen.get() != gen) {
                        try { socket.close() } catch (_: Exception) {}
                        return@execute
                    }
                    btSocket = socket
                    btOut = socket.outputStream

                    ioPool.execute {
                        try {
                            val reader = BufferedReader(InputStreamReader(socket.inputStream, Charsets.UTF_8))
                            while (true) {
                                val line = reader.readLine() ?: break
                                if (line.isBlank()) continue
                                val resp = JSONObject(line)
                                val reqId = resp.optInt("id", 0)
                                val status = resp.optInt("status", 200)
                                val data = resp.opt("data")?.toString() ?: "{}"
                                evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, $status, ${JSONObject.quote(data)});")
                            }
                        } catch (_: Exception) {
                        } finally {
                            if (btSocket === socket) {
                                closeBluetooth()
                                evalJs("window.__onBtState && window.__onBtState(false, 'Bluetooth desconectado');")
                            } else {
                                try { socket.close() } catch (_: Exception) {}
                            }
                        }
                    }

                    evalJs("window.__onBtConnectResult && window.__onBtConnectResult(true, ${JSONObject.quote(name)});")
                } catch (e: Exception) {
                    closeBluetooth()
                    val msg = e.message ?: "Error al conectar Bluetooth"
                    evalJs("window.__onBtConnectResult && window.__onBtConnectResult(false, ${JSONObject.quote(msg)});")
                }
            }
        }

        @JavascriptInterface
        fun btDisconnect() {
            closeBluetooth()
        }

        @JavascriptInterface
        fun btRequest(reqId: Int, method: String, path: String, pin: String, bodyJson: String) {
            ioPool.execute {
                try {
                    val out = btOut ?: throw IllegalStateException("Bluetooth no conectado")
                    val obj = JSONObject().apply {
                        put("id", reqId)
                        put("method", method)
                        put("path", path)
                        put("pin", pin)
                        if (bodyJson.isNotBlank()) put("body", JSONObject(bodyJson))
                    }
                    val bytes = (obj.toString() + "\n").toByteArray(Charsets.UTF_8)
                    synchronized(btWriteLock) {
                        out.write(bytes)
                        out.flush()
                    }
                } catch (e: Exception) {
                    val err = JSONObject().put("error", e.message ?: "Error Bluetooth").toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 503, ${JSONObject.quote(err)});")
                }
            }
        }

        /* ---------- DIRECT USB-OTG GP-200 BRIDGE ---------- */
        @JavascriptInterface
        fun usbList(): String = usbMidi.listDevices().toString()

        @JavascriptInterface
        fun usbHasDevice(): Boolean = usbMidi.hasGp200Connected()

        @JavascriptInterface
        fun usbDefaultStatus(): String {
            val st = usbMidi.usbPermissionStatus()
            st.put("autoLaunchEnabled", isUsbAutoLaunchEnabled())
            st.put("launchedByUsb", launchedByUsb)
            return st.toString()
        }

        @JavascriptInterface
        fun usbSetAutoLaunch(enabled: Boolean): Boolean = setUsbAutoLaunchEnabled(enabled)

        @JavascriptInterface
        fun usbRequestDefaultPermission() {
            ioPool.execute {
                val (ok, msg) = usbMidi.requestDefaultPermissionSync()
                evalJs("window.__onUsbDefaultPermissionResult && window.__onUsbDefaultPermissionResult($ok, ${JSONObject.quote(msg)});")
            }
        }

        @JavascriptInterface
        fun openAppDefaultSettings() {
            runOnUiThread {
                try {
                    val intent = Intent(
                        Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        Uri.parse("package:$packageName")
                    ).apply {
                        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    }
                    startActivity(intent)
                } catch (_: Exception) {}
            }
        }

        @JavascriptInterface
        fun usbDiag(): String = usbMidi.diagnostics()

        @JavascriptInterface
        fun usbConnectAsync(devId: Int) {
            ioPool.execute {
                val (ok, msg) = usbMidi.connect(devId)
                evalJs("window.__onUsbConnectResult && window.__onUsbConnectResult($ok, ${JSONObject.quote(msg)});")
            }
        }

        @JavascriptInterface
        fun usbDisconnect() {
            ioPool.execute { usbMidi.disconnect() }
        }

        @JavascriptInterface
        fun usbRequest(reqId: Int, path: String, bodyJson: String) {
            if (::fwFlasher.isInitialized && fwFlasher.isActive()) {
                val res = if (path == "/api/poll") {
                    JSONObject().put("changed", false).put("flashing", true)
                } else {
                    JSONObject().put("error", "Actualización de firmware en curso.")
                }
                val code = if (path == "/api/poll") 200 else 503
                evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, $code, ${JSONObject.quote(res.toString())});")
                return
            }
            val preSeq = if (path == "/api/preset/select") usbMidi.markPresetSelectQueued() else -1
            val exec = if (path == "/api/midi/cc" || path == "/api/poll" || path == "/api/usb/meta" || path.startsWith("/api/backups/restore")) ioPool else usbApiExec
            exec.execute {
                try {
                    val body = if (bodyJson.isNotBlank()) JSONObject(bodyJson) else JSONObject()
                    val res = usbMidi.handleApi(path, body, preSeq)
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 200, ${JSONObject.quote(res.toString())});")
                } catch (e: Exception) {
                    val err = JSONObject().put("error", e.message ?: "Error USB-MIDI GP-200").toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 500, ${JSONObject.quote(err)});")
                }
            }
        }

        @JavascriptInterface
        fun gdriveRequest(reqId: Int, action: String, bodyJson: String) {
            ioPool.execute {
                try {
                    val body = if (bodyJson.isNotBlank()) JSONObject(bodyJson) else JSONObject()
                    val res: JSONObject = when (action) {
                        "status" -> gdriveSync.status()
                        "config" -> gdriveSync.saveConfig(body.optString("clientId", ""), body.optString("clientSecret", ""))
                        "start_auth" -> {
                            val st = gdriveSync.status()
                            if (st.optBoolean("hasCustomClient", false)) {
                                val authUrl = gdriveSync.buildAuthUrl()
                                mainHandler.post {
                                    try { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(authUrl))) } catch (_: Exception) {}
                                }
                                JSONObject().put("ok", true).put("authUrl", authUrl)
                            } else {
                                mainHandler.post {
                                    try {
                                        gdriveSync.launchNativeSignIn(this@MainActivity)
                                    } catch (e: Exception) {
                                        val errObj = JSONObject().put("ok", false).put("error", e.message ?: "Error Google Sign-In")
                                        evalJs("window.__onGDriveAuth && window.__onGDriveAuth(${JSONObject.quote(errObj.toString())});")
                                    }
                                }
                                JSONObject().put("ok", true).put("nativePicker", true)
                            }
                        }
                        "refresh" -> gdriveSync.refreshRemote()
                        "push" -> {
                            val emitProg = { pct: Int, stage: String ->
                                evalJs("window.__onGDriveProg && window.__onGDriveProg($pct, ${JSONObject.quote(stage)});")
                            }
                            emitProg(5, "Empaquetando Rig Completo...")
                            val reqFwTag = body.optString("firmwareTag", "").trim().uppercase(java.util.Locale.US)
                            val reqFwMode = body.optString("firmwareMode", "").trim()
                            if (reqFwTag.isNotEmpty() || reqFwMode.isNotEmpty()) {
                                vaultSetFirmwareMeta(reqFwTag, reqFwMode)
                            }
                            val exp = JSONObject(vaultExportRigZipInternal(reqFwTag, reqFwMode))
                            if (!exp.optBoolean("ok", false)) throw IllegalStateException(exp.optString("error", "Error exportando Rig"))
                            val bytes = Base64.decode(exp.getString("base64"), Base64.DEFAULT)
                            val out = gdriveSync.pushRig(
                                bytes,
                                exp.optJSONObject("counts") ?: JSONObject(),
                                exp.optString("firmwareTag", reqFwTag),
                                exp.optString("firmwareMode", reqFwMode),
                                emitProg
                            )
                            vaultSaveLocalBackupMeta(
                                bytes,
                                exp.optJSONObject("counts") ?: JSONObject(),
                                exp.optString("firmwareTag", reqFwTag),
                                exp.optString("firmwareMode", reqFwMode),
                                pendingCloud = false
                            )
                            out
                        }
                        "save_local" -> {
                            val reqFwTag = body.optString("firmwareTag", "").trim().uppercase(java.util.Locale.US)
                            val reqFwMode = body.optString("firmwareMode", "").trim()
                            if (reqFwTag.isNotEmpty() || reqFwMode.isNotEmpty()) {
                                vaultSetFirmwareMeta(reqFwTag, reqFwMode)
                            }
                            val exp = JSONObject(vaultExportRigZipInternal(reqFwTag, reqFwMode))
                            if (!exp.optBoolean("ok", false)) throw IllegalStateException(exp.optString("error", "Error guardando respaldo local"))
                            val bytes = Base64.decode(exp.getString("base64"), Base64.DEFAULT)
                            val countsObj = exp.optJSONObject("counts") ?: JSONObject()
                            val fwT = exp.optString("firmwareTag", reqFwTag)
                            val fwM = exp.optString("firmwareMode", reqFwMode)
                            vaultSaveLocalBackupMeta(bytes, countsObj, fwT, fwM, pendingCloud = true)
                            JSONObject().apply {
                                put("ok", true)
                                put("savedLocally", true)
                                put("uploadedToCloud", false)
                                put("size", bytes.size)
                                put("counts", countsObj)
                                put("firmwareTag", fwT)
                                put("firmwareMode", fwM)
                            }
                        }
                        "smart_sync" -> {
                            val emitProg = { pct: Int, stage: String ->
                                evalJs("window.__onGDriveProg && window.__onGDriveProg($pct, ${JSONObject.quote(stage)});")
                            }
                            emitProg(8, "Verificando respaldos en tu Google Drive...")
                            val ref = gdriveSync.refreshRemote()
                            val backups = ref.optJSONArray("backups") ?: JSONArray()
                            val hasCloud = backups.length() > 0
                            val hasLocal = hasLocalVaultData()
                            if (!hasCloud && !hasLocal) {
                                emitProg(100, "✓ Cuenta vinculada · lista para tu primer respaldo")
                                JSONObject().put("ok", true).put("mode", "empty").put("deduped", 0).put("added", 0).put("status", gdriveSync.status())
                            } else if (!hasCloud && hasLocal) {
                                emitProg(22, "Subiendo tu respaldo local a Google Drive...")
                                val exp = JSONObject(vaultExportRigZipInternal("", ""))
                                if (!exp.optBoolean("ok", false)) throw IllegalStateException(exp.optString("error", "Error empaquetando respaldo local"))
                                val bytes = Base64.decode(exp.getString("base64"), Base64.DEFAULT)
                                val countsObj = exp.optJSONObject("counts") ?: JSONObject()
                                val fwT = exp.optString("firmwareTag", "")
                                val fwM = exp.optString("firmwareMode", "")
                                val out = gdriveSync.pushRig(bytes, countsObj, fwT, fwM, emitProg)
                                vaultSaveLocalBackupMeta(bytes, countsObj, fwT, fwM, pendingCloud = false)
                                out.put("mode", "uploaded_local").put("deduped", 0).put("added", 1)
                            } else {
                                val latest = backups.getJSONObject(0)
                                val latestId = latest.optString("id", "").ifBlank { null }
                                emitProg(20, "Descargando tu respaldo de Google Drive...")
                                val rawZip = gdriveSync.pullRigBytes(latestId) { p, s ->
                                    emitProg(20 + ((p * 35) / 100), s)
                                }
                                if (!hasLocal) {
                                    emitProg(68, "Restaurando tu respaldo de Google Drive...")
                                    val b64 = Base64.encodeToString(rawZip, Base64.NO_WRAP)
                                    val imp = JSONObject(vaultImportRigZip(b64))
                                    if (!imp.optBoolean("ok", false)) throw IllegalStateException(imp.optString("error", "Error importando respaldo"))
                                    vaultSaveLocalBackupMeta(rawZip, latest.optJSONObject("counts") ?: JSONObject(), latest.optString("firmwareTag", ""), latest.optString("firmwareMode", ""), pendingCloud = false)
                                    emitProg(100, "✓ Respaldo restaurado desde Google Drive")
                                    JSONObject().apply {
                                        put("ok", true)
                                        put("mode", "restored_cloud")
                                        put("deduped", 0)
                                        put("added", 0)
                                        put("imported", imp.optJSONObject("imported") ?: JSONObject())
                                        put("status", gdriveSync.status())
                                    }
                                } else {
                                    emitProg(62, "Analizando archivos locales y eliminando duplicados (prioridad Nube)...")
                                    val merged = vaultSmartMergeCloudZip(rawZip)
                                    val deduped = merged.optInt("deduped", 0)
                                    val added = merged.optInt("added", 0)
                                    if (added > 0) {
                                        emitProg(74, "Subiendo $added archivo(s) nuevo(s) al respaldo en la nube...")
                                        val exp = JSONObject(vaultExportRigZipInternal("", ""))
                                        if (!exp.optBoolean("ok", false)) throw IllegalStateException(exp.optString("error", "Error empaquetando respaldo fusionado"))
                                        val mergedBytes = Base64.decode(exp.getString("base64"), Base64.DEFAULT)
                                        val countsObj = exp.optJSONObject("counts") ?: JSONObject()
                                        val fwT = exp.optString("firmwareTag", "")
                                        val fwM = exp.optString("firmwareMode", "")
                                        val out = gdriveSync.pushRig(mergedBytes, countsObj, fwT, fwM) { p, s ->
                                            emitProg(76 + ((p * 22) / 100), s)
                                        }
                                        vaultSaveLocalBackupMeta(mergedBytes, countsObj, fwT, fwM, pendingCloud = false)
                                        out.put("mode", "merged_uploaded").put("deduped", deduped).put("added", added).put("imported", merged.optJSONObject("imported") ?: JSONObject())
                                    } else {
                                        vaultSaveLocalBackupMeta(rawZip, latest.optJSONObject("counts") ?: JSONObject(), latest.optString("firmwareTag", ""), latest.optString("firmwareMode", ""), pendingCloud = false)
                                        emitProg(100, "✓ Sincronizado con tu respaldo en Google Drive")
                                        JSONObject().apply {
                                            put("ok", true)
                                            put("mode", "merged_clean")
                                            put("deduped", deduped)
                                            put("added", 0)
                                            put("imported", merged.optJSONObject("imported") ?: JSONObject())
                                            put("status", gdriveSync.status())
                                        }
                                    }
                                }
                            }
                        }
                        "pull" -> {
                            val emitProg = { pct: Int, stage: String ->
                                evalJs("window.__onGDriveProg && window.__onGDriveProg($pct, ${JSONObject.quote(stage)});")
                            }
                            val fileId = body.optString("fileId", "").ifBlank { null }
                            val rawZip = gdriveSync.pullRigBytes(fileId, emitProg)
                            val b64 = Base64.encodeToString(rawZip, Base64.NO_WRAP)
                            val imp = JSONObject(vaultImportRigZip(b64))
                            if (!imp.optBoolean("ok", false)) throw IllegalStateException(imp.optString("error", "Error importando Rig"))
                            emitProg(100, "✓ Backup descargado")
                            JSONObject().put("ok", true).put("size", rawZip.size).put("imported", imp.optJSONObject("imported") ?: JSONObject()).put("status", gdriveSync.status())
                        }
                        "delete" -> gdriveSync.deleteBackup(body.optString("fileId", ""))
                        "disconnect" -> gdriveSync.disconnect()
                        else -> JSONObject().put("error", "Acción Google Drive desconocida: $action")
                    }
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 200, ${JSONObject.quote(res.toString())});")
                } catch (e: Exception) {
                    val err = JSONObject().put("error", e.message ?: "Error Google Drive").toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 500, ${JSONObject.quote(err)});")
                }
            }
        }

        @JavascriptInterface
        fun fwFlasherRequest(reqId: Int, action: String, bodyJson: String) {
            ioPool.execute {
                try {
                    val body = if (bodyJson.isNotBlank()) JSONObject(bodyJson) else JSONObject()
                    val res = when (action) {
                        "status" -> fwFlasher.getStatus()
                        "enter_bootloader" -> fwFlasher.enterBootloaderMode()
                        "probe" -> fwFlasher.probeBootloader()
                        "inspect" -> fwFlasher.inspectAndStageBase64(
                            body.optString("base64", ""),
                            body.optString("filename", "firmware.bin")
                        )
                        "start_local" -> fwFlasher.startFlashStaged()
                        "start_auto" -> fwFlasher.startAutoUpdate(
                            body.optString("target", "mod"),
                            body.optBoolean("preserveNams", true)
                        )
                        "cancel" -> fwFlasher.cancel()
                        else -> throw IllegalArgumentException("Acción de flasher desconocida: $action")
                    }
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 200, ${JSONObject.quote(res.toString())});")
                } catch (e: Exception) {
                    val err = JSONObject().put("error", e.message ?: "Error en flasheador GP-200").toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 500, ${JSONObject.quote(err)});")
                }
            }
        }

        /* ---------- IN-APP OTA UPDATES (INSTANT UI + SELF-UPDATING APK) ---------- */
        @JavascriptInterface
        fun getAppVersionInfo(): String {
            val prefs = getSharedPreferences("gp200_ota", Context.MODE_PRIVATE)
            val vc = currentVersionCode()
            val otaForVc = prefs.getLong("ota_for_vc", -1L)
            val effectiveUiHash = if (otaForVc == vc) (prefs.getString("ui_hash", "") ?: "") else ""
            val cachedApk = File(cacheDir, "update.apk")
            val prefHash = if (cachedApk.exists() && cachedApk.length() > 100_000L) {
                prefs.getString("prefetched_apk_hash", "") ?: ""
            } else ""
            return JSONObject().apply {
                put("versionCode", vc)
                put("versionName", currentVersionName())
                put("uiHash", effectiveUiHash)
                put("apkHash", prefs.getString("apk_hash", "") ?: "")
                put("prefetchedApkHash", prefHash)
            }.toString()
        }

        private fun downloadBytes(urlStr: String, pin: String): ByteArray {
            val conn = (URL(urlStr).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 6000
                readTimeout = 20000
                if (pin.isNotBlank()) setRequestProperty("X-GP200-Pin", pin)
            }
            try {
                if (conn.responseCode !in 200..299) {
                    throw IllegalStateException("HTTP ${conn.responseCode} descargando $urlStr")
                }
                return conn.inputStream.use { it.readBytes() }
            } finally {
                conn.disconnect()
            }
        }

        @JavascriptInterface
        fun otaUpdateUi(baseUrl: String, pin: String, newUiHash: String) {
            ioPool.execute {
                try {
                    val base = baseUrl.trim().trimEnd('/')
                    evalJs("window.__onOtaStatus && window.__onOtaStatus('progress', 'Descargando nueva interfaz desde tu PC...');")
                    val htmlBytes = downloadBytes("$base/mobile", pin)
                    val pedalBytes = downloadBytes("$base/pedal-art.js", pin)
                    val gearBytes = try { downloadBytes("$base/gear-info.js", pin) } catch (_: Exception) { ByteArray(0) }
                    val i18nBytes = try { downloadBytes("$base/i18n.js", pin) } catch (_: Exception) { assets.open("www/i18n.js").use { it.readBytes() } }
                    val songbookBytes = try { downloadBytes("$base/songbook.js", pin) } catch (_: Exception) { ByteArray(0) }
                    val cloudBytes = try { downloadBytes("$base/cloud-sync.js", pin) } catch (_: Exception) { ByteArray(0) }
                    val namConvBytes = try { downloadBytes("$base/nam-converter.js", pin) } catch (_: Exception) { try { assets.open("www/nam-converter.js").use { it.readBytes() } } catch (_: Exception) { ByteArray(0) } }
                    val iconBytes = downloadBytes("$base/icon.svg", pin)
                    val catBytes = downloadBytes("$base/api/mobile/catalog.js", pin)

                    val htmlFixed = String(htmlBytes, Charsets.UTF_8)
                        .replace("src=\"/icon.svg\"", "src=\"icon.svg\"")
                        .replace("href=\"/icon.svg\"", "href=\"icon.svg\"")
                        .replace(Regex("src=\"/?(pedal-art|gear-info|i18n|nam-converter|songbook|cloud-sync)\\.js(?:\\?[^\"]*)?\""), "src=\"$1.js\"")
                        .toByteArray(Charsets.UTF_8)

                    val newDir = File(filesDir, "www_tmp_$newUiHash")
                    if (!newDir.exists()) newDir.mkdirs()
                    fun writeToDir(name: String, bytes: ByteArray) {
                        File(newDir, name).writeBytes(bytes)
                    }
                    if (iconBytes.isNotEmpty()) writeToDir("icon.svg", iconBytes)
                    writeToDir("pedal-art.js", pedalBytes)
                    if (gearBytes.isNotEmpty()) writeToDir("gear-info.js", gearBytes)
                    if (i18nBytes.isNotEmpty()) writeToDir("i18n.js", i18nBytes)
                    if (songbookBytes.isNotEmpty()) writeToDir("songbook.js", songbookBytes)
                    if (cloudBytes.isNotEmpty()) writeToDir("cloud-sync.js", cloudBytes)
                    if (namConvBytes.isNotEmpty()) writeToDir("nam-converter.js", namConvBytes)
                    writeToDir("catalog.js", catBytes)
                    writeToDir("mobile.html", htmlFixed)

                    val finalDir = File(filesDir, "www")
                    val oldDir = File(filesDir, "www_old")
                    if (oldDir.exists()) oldDir.deleteRecursively()
                    val movedOld = if (finalDir.exists()) finalDir.renameTo(oldDir) else false
                    if (!newDir.renameTo(finalDir)) {
                        if (movedOld && oldDir.exists()) oldDir.renameTo(finalDir)
                        throw IllegalStateException("No se pudo activar el directorio OTA.")
                    }
                    if (oldDir.exists()) oldDir.deleteRecursively()

                    getSharedPreferences("gp200_ota", Context.MODE_PRIVATE).edit()
                        .putString("ui_hash", newUiHash)
                        .putLong("ota_for_vc", currentVersionCode())
                        .apply()

                    evalJs("window.__onOtaStatus && window.__onOtaStatus('ui_done', '¡Interfaz actualizada! Recargando...');")
                    Thread.sleep(350)
                    runOnUiThread { loadAppEntry() }
                } catch (e: Exception) {
                    val msg = e.message ?: "Error actualizando interfaz"
                    evalJs("window.__onOtaStatus && window.__onOtaStatus('error', ${JSONObject.quote(msg)});")
                }
            }
        }

        private fun downloadApkToCache(baseUrl: String, pin: String, newApkHash: String) {
            var conn: HttpURLConnection? = null
            try {
                val base = baseUrl.trim().trimEnd('/')
                conn = (URL("$base/api/mobile/apk").openConnection() as HttpURLConnection).apply {
                    requestMethod = "GET"
                    connectTimeout = 6000
                    readTimeout = 30000
                    if (pin.isNotBlank()) setRequestProperty("X-GP200-Pin", pin)
                }
                if (conn.responseCode !in 200..299) {
                    throw IllegalStateException("No se pudo bajar el APK (HTTP ${conn.responseCode})")
                }
                val tmpFile = File(cacheDir, "update.apk.tmp")
                val outFile = File(cacheDir, "update.apk")
                conn.inputStream.use { inp ->
                    FileOutputStream(tmpFile).use { out ->
                        val buf = ByteArray(16384)
                        while (true) {
                            val r = inp.read(buf)
                            if (r <= 0) break
                            out.write(buf, 0, r)
                        }
                    }
                }
                if (outFile.exists()) outFile.delete()
                tmpFile.renameTo(outFile)
                getSharedPreferences("gp200_ota", Context.MODE_PRIVATE).edit()
                    .putString("prefetched_apk_hash", newApkHash)
                    .apply()
            } finally {
                conn?.disconnect()
            }
        }

        @JavascriptInterface
        fun otaPrefetchApk(baseUrl: String, pin: String, newApkHash: String) {
            ioPool.execute {
                try {
                    val prefs = getSharedPreferences("gp200_ota", Context.MODE_PRIVATE)
                    val outFile = File(cacheDir, "update.apk")
                    val already = outFile.exists() && outFile.length() > 100_000L &&
                        newApkHash.isNotBlank() && prefs.getString("prefetched_apk_hash", "") == newApkHash
                    if (!already) {
                        downloadApkToCache(baseUrl, pin, newApkHash)
                    }
                    evalJs("window.__onOtaStatus && window.__onOtaStatus('apk_prefetched', 'APK descargado en segundo plano · Listo para instalar');")
                } catch (_: Exception) {
                    // Silent background prefetch failure: manual tap will retry cleanly
                }
            }
        }

        @JavascriptInterface
        fun otaInstallApk(baseUrl: String, pin: String, newApkHash: String) {
            ioPool.execute {
                try {
                    val prefs = getSharedPreferences("gp200_ota", Context.MODE_PRIVATE)
                    val outFile = File(cacheDir, "update.apk")
                    val cached = outFile.exists() && outFile.length() > 100_000L &&
                        newApkHash.isNotBlank() && prefs.getString("prefetched_apk_hash", "") == newApkHash
                    if (!cached) {
                        evalJs("window.__onOtaStatus && window.__onOtaStatus('progress', 'Descargando GP200-Mod-Studio.apk desde tu PC...');")
                        downloadApkToCache(baseUrl, pin, newApkHash)
                    }

                    prefs.edit().putString("apk_hash", newApkHash).apply()

                    runOnUiThread {
                        launchPackageInstallerSession(outFile)
                    }
                } catch (e: Exception) {
                    val msg = e.message ?: "Error descargando APK"
                    evalJs("window.__onOtaStatus && window.__onOtaStatus('error', ${JSONObject.quote(msg)});")
                }
            }
        }

        @JavascriptInterface
        fun otaUpdateUiFromCloud(rawBaseUrl: String, newUiHash: String) {
            ioPool.execute {
                try {
                    val base = rawBaseUrl.trim().trimEnd('/')
                    if (!isTrustedCloudOtaUrl(base)) {
                        throw SecurityException("Origen OTA no autorizado.")
                    }
                    evalJs("window.__onOtaStatus && window.__onOtaStatus('progress', 'Descargando interfaz desde la nube (sin PC)...');")
                    val htmlBytes = downloadBytes("$base/web/mobile.html", "")
                    val pedalBytes = downloadBytes("$base/web/pedal-art.js", "")
                    val gearBytes = try { downloadBytes("$base/web/gear-info.js", "") } catch (_: Exception) { ByteArray(0) }
                    val i18nBytes = try { downloadBytes("$base/web/i18n.js", "") } catch (_: Exception) { assets.open("www/i18n.js").use { it.readBytes() } }
                    val songbookBytes = try { downloadBytes("$base/web/songbook.js", "") } catch (_: Exception) { ByteArray(0) }
                    val cloudBytes = try { downloadBytes("$base/web/cloud-sync.js", "") } catch (_: Exception) { ByteArray(0) }
                    val namConvBytes = try { downloadBytes("$base/web/nam-converter.js", "") } catch (_: Exception) { try { assets.open("www/nam-converter.js").use { it.readBytes() } } catch (_: Exception) { ByteArray(0) } }
                    val iconBytes = try { downloadBytes("$base/web/icon.svg", "") } catch (_: Exception) { ByteArray(0) }
                    val catBytes = try {
                        downloadBytes("$base/android-app/app/src/main/assets/www/catalog.js", "")
                    } catch (_: Exception) {
                        assets.open("www/catalog.js").use { it.readBytes() }
                    }

                    val htmlFixed = String(htmlBytes, Charsets.UTF_8)
                        .replace("src=\"/icon.svg\"", "src=\"icon.svg\"")
                        .replace("href=\"/icon.svg\"", "href=\"icon.svg\"")
                        .replace(Regex("src=\"/?(pedal-art|gear-info|i18n|nam-converter|songbook|cloud-sync)\\.js(?:\\?[^\"]*)?\""), "src=\"$1.js\"")
                        .toByteArray(Charsets.UTF_8)

                    val newDir = File(filesDir, "www_tmp_$newUiHash")
                    if (!newDir.exists()) newDir.mkdirs()
                    fun writeToDir(name: String, bytes: ByteArray) {
                        File(newDir, name).writeBytes(bytes)
                    }
                    if (iconBytes.isNotEmpty()) writeToDir("icon.svg", iconBytes)
                    writeToDir("pedal-art.js", pedalBytes)
                    if (gearBytes.isNotEmpty()) writeToDir("gear-info.js", gearBytes)
                    if (i18nBytes.isNotEmpty()) writeToDir("i18n.js", i18nBytes)
                    if (songbookBytes.isNotEmpty()) writeToDir("songbook.js", songbookBytes)
                    if (cloudBytes.isNotEmpty()) writeToDir("cloud-sync.js", cloudBytes)
                    if (namConvBytes.isNotEmpty()) writeToDir("nam-converter.js", namConvBytes)
                    writeToDir("catalog.js", catBytes)
                    writeToDir("mobile.html", htmlFixed)

                    val finalDir = File(filesDir, "www")
                    val oldDir = File(filesDir, "www_old")
                    if (oldDir.exists()) oldDir.deleteRecursively()
                    val movedOld = if (finalDir.exists()) finalDir.renameTo(oldDir) else false
                    if (!newDir.renameTo(finalDir)) {
                        if (movedOld && oldDir.exists()) oldDir.renameTo(finalDir)
                        throw IllegalStateException("No se pudo activar el directorio OTA.")
                    }
                    if (oldDir.exists()) oldDir.deleteRecursively()

                    getSharedPreferences("gp200_ota", Context.MODE_PRIVATE).edit()
                        .putString("ui_hash", newUiHash)
                        .putLong("ota_for_vc", currentVersionCode())
                        .apply()

                    evalJs("window.__onOtaStatus && window.__onOtaStatus('ui_done', '¡Interfaz actualizada desde la nube! Recargando...');")
                    Thread.sleep(350)
                    runOnUiThread { loadAppEntry() }
                } catch (e: Exception) {
                    val msg = e.message ?: "Error actualizando desde la nube"
                    evalJs("window.__onOtaStatus && window.__onOtaStatus('error', ${JSONObject.quote(msg)});")
                }
            }
        }

        private fun isTrustedCloudOtaUrl(rawUrl: String): Boolean {
            return try {
                val u = URL(rawUrl.trim())
                if (!u.protocol.equals("https", ignoreCase = true)) return false
                val h = u.host.lowercase(Locale.ROOT)
                val p = u.path.lowercase(Locale.ROOT)
                h == "copperchain-labs.github.io" ||
                    h == "livestage-labs.github.io" ||
                    ((h == "raw.githubusercontent.com" || h == "github.com") &&
                        (p.startsWith("/copperchain-labs/") || p.startsWith("/livestage-labs/")))
            } catch (_: Exception) {
                false
            }
        }

        @JavascriptInterface
        fun otaInstallApkFromUrl(apkUrl: String, newApkHash: String) {
            ioPool.execute {
                var conn: HttpURLConnection? = null
                try {
                    if (!isTrustedCloudOtaUrl(apkUrl)) {
                        throw SecurityException("Origen OTA no autorizado.")
                    }
                    evalJs("window.__onOtaStatus && window.__onOtaStatus('progress', 'Descargando APK desde la nube...');")
                    conn = (URL(apkUrl.trim()).openConnection() as HttpURLConnection).apply {
                        requestMethod = "GET"
                        instanceFollowRedirects = true
                        useCaches = false
                        setRequestProperty("Cache-Control", "no-cache, no-store, must-revalidate")
                        setRequestProperty("Pragma", "no-cache")
                        connectTimeout = 8000
                        readTimeout = 45000
                    }
                    if (conn.responseCode !in 200..299) {
                        throw IllegalStateException("No se pudo bajar el APK de la nube (HTTP ${conn.responseCode})")
                    }
                    val tmpFile = File(cacheDir, "update.apk.tmp")
                    val outFile = File(cacheDir, "update.apk")
                    if (tmpFile.exists()) tmpFile.delete()
                    if (outFile.exists()) outFile.delete()
                    val sha = java.security.MessageDigest.getInstance("SHA-256")
                    conn.inputStream.use { inp ->
                        FileOutputStream(tmpFile).use { out ->
                            val buf = ByteArray(16384)
                            while (true) {
                                val r = inp.read(buf)
                                if (r <= 0) break
                                sha.update(buf, 0, r)
                                out.write(buf, 0, r)
                            }
                        }
                    }
                    val actualSha = sha.digest().joinToString("") { "%02x".format(it) }
                    val expectedSha = newApkHash.trim().lowercase(Locale.ROOT)
                    if (expectedSha.length == 64 && expectedSha.all { it in '0'..'9' || it in 'a'..'f' } && actualSha != expectedSha) {
                        tmpFile.delete()
                        throw SecurityException("SHA-256 del APK descargado no coincide. Descarga descartada por seguridad.")
                    }
                    if (outFile.exists()) outFile.delete()
                    tmpFile.renameTo(outFile)
                    val prefs = getSharedPreferences("gp200_ota", Context.MODE_PRIVATE)
                    prefs.edit()
                        .putString("prefetched_apk_hash", newApkHash)
                        .putString("apk_hash", newApkHash)
                        .apply()
                    runOnUiThread {
                        launchPackageInstallerSession(outFile)
                    }
                } catch (e: Exception) {
                    val msg = e.message ?: "Error descargando APK desde la nube"
                    evalJs("window.__onOtaStatus && window.__onOtaStatus('error', ${JSONObject.quote(msg)});")
                } finally {
                    conn?.disconnect()
                }
            }
        }

        @JavascriptInterface
        fun otaLaunchCachedApk() {
            runOnUiThread {
                val outFile = File(cacheDir, "update.apk")
                launchPackageInstallerSession(outFile)
            }
        }

        @JavascriptInterface
        fun openSongWebBrowser(query: String, autoImport: Boolean) {
            this@MainActivity.openSongWebBrowser(query, autoImport)
        }

        @JavascriptInterface
        fun startNativeTuner() {
            this@MainActivity.startNativeTunerInternal()
        }

        @JavascriptInterface
        fun stopNativeTuner() {
            this@MainActivity.stopNativeTunerInternal()
        }

        @JavascriptInterface
        fun shareTextFile(filename: String, mime: String, content: String): Boolean {
            return try {
                val safe = filename.replace(Regex("[^A-Za-z0-9._\\- ]"), "_").trim().ifEmpty { "export.txt" }
                val dir = File(cacheDir, "exports")
                if (!dir.exists()) dir.mkdirs()
                val outFile = File(dir, safe)
                outFile.writeText(content, Charsets.UTF_8)
                val uri = ApkFileProvider.exportUri(safe)
                val sendIntent = Intent(Intent.ACTION_SEND).apply {
                    type = if (mime.isNotBlank()) mime else "text/plain"
                    putExtra(Intent.EXTRA_STREAM, uri)
                    putExtra(Intent.EXTRA_SUBJECT, safe)
                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                }
                runOnUiThread {
                    startActivity(Intent.createChooser(sendIntent, "Guardar / Compartir $safe"))
                }
                true
            } catch (_: Exception) {
                false
            }
        }

        @JavascriptInterface
        fun shareBinaryFile(filename: String, mime: String, base64Content: String): Boolean {
            return try {
                val safe = filename.replace(Regex("[^A-Za-z0-9._\\- ]"), "_").trim().ifEmpty { "preset.prst" }
                val bytes = Base64.decode(base64Content, Base64.DEFAULT)
                if (bytes.isEmpty() || bytes.size > 16 * 1024 * 1024) return false
                val dir = File(cacheDir, "exports")
                if (!dir.exists()) dir.mkdirs()
                val outFile = File(dir, safe)
                outFile.writeBytes(bytes)
                val uri = ApkFileProvider.exportUri(safe)
                val sendIntent = Intent(Intent.ACTION_SEND).apply {
                    type = if (mime.isNotBlank()) mime else "application/octet-stream"
                    putExtra(Intent.EXTRA_STREAM, uri)
                    putExtra(Intent.EXTRA_SUBJECT, safe)
                    clipData = android.content.ClipData.newRawUri(safe, uri)
                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                }
                runOnUiThread {
                    startActivity(Intent.createChooser(sendIntent, "Compartir $safe"))
                }
                true
            } catch (_: Exception) {
                false
            }
        }

        @JavascriptInterface
        fun shareFileBase64(filename: String, mime: String, base64Content: String): Boolean =
            shareBinaryFile(filename, mime, base64Content)

        /* ---------- PERSISTENT OFFLINE GP-200 VAULT ("MI GP-200 GUARDADA EN EL TELÉFONO") ---------- */
        private fun vaultDir(sub: String = ""): File {
            val base = File(filesDir, "gp200_vault")
            val dir = if (sub.isNotBlank()) File(base, sub) else base
            if (!dir.exists()) dir.mkdirs()
            return dir
        }

        private fun vaultLoadMeta(): JSONObject = synchronized(vaultMetaLock) {
            val f = File(vaultDir(), "vault-meta.json")
            try {
                if (f.isFile) JSONObject(f.readText(Charsets.UTF_8)) else JSONObject()
            } catch (_: Exception) {
                JSONObject()
            }
        }

        private fun vaultSaveMeta(meta: JSONObject) = synchronized(vaultMetaLock) {
            val f = File(vaultDir(), "vault-meta.json")
            val tmp = File(vaultDir(), "vault-meta.${Thread.currentThread().id}.tmp")
            tmp.writeText(meta.toString(2), Charsets.UTF_8)
            if (f.exists()) f.delete()
            tmp.renameTo(f)
        }

        private fun vaultSlotLabel(s: Int): String = "%02d-%c".format((s / 4) + 1, 'A' + (s % 4))

        @JavascriptInterface
        fun vaultSaveItem(category: String, key: String, name: String, base64Data: String): Boolean {
            return try {
                val cat = category.trim().lowercase()
                val raw = Base64.decode(base64Data, Base64.DEFAULT)
                if (raw.isEmpty() || raw.size > 16 * 1024 * 1024) return false
                val meta = vaultLoadMeta()
                when (cat) {
                    "presets" -> {
                        val s = key.toIntOrNull()?.coerceIn(0, 255) ?: return false
                        File(vaultDir("presets"), "%03d.prst".format(s)).writeBytes(raw)
                        val names = meta.optJSONObject("names") ?: JSONObject().also { meta.put("names", it) }
                        names.put(s.toString(), name.trim().ifEmpty { "Preset %03d".format(s + 1) })
                    }
                    "scenes" -> {
                        val s = key.toIntOrNull()?.coerceIn(0, 255) ?: return false
                        File(vaultDir("scenes"), "%03d.gpscene".format(s)).writeBytes(raw)
                    }
                    "nams" -> {
                        val s = key.toIntOrNull()?.coerceIn(0, 31) ?: return false
                        val isCompiledBin = raw.size == 7552 && raw[0] != '{'.code.toByte()
                        val binF = File(vaultDir("nams"), "%02d.bin".format(s))
                        val namF = File(vaultDir("nams"), "%02d.nam".format(s))
                        if (isCompiledBin) {
                            binF.writeBytes(raw)
                            if (namF.isFile) namF.delete()
                        } else {
                            namF.writeBytes(raw)
                            if (binF.isFile) binF.delete()
                        }
                        val nams = meta.optJSONObject("nams") ?: JSONObject().also { meta.put("nams", it) }
                        nams.put(s.toString(), name.trim().ifEmpty { "NAM %02d".format(s + 1) })
                    }
                    "offline-presets" -> {
                        File(vaultDir(), "offline-presets.json").writeBytes(raw)
                    }
                    "irs" -> {
                        val safe = key.replace(Regex("[^A-Za-z0-9._\\- ]"), "_").trim().ifEmpty { "User_IR.wav" }
                        File(vaultDir("irs"), safe).writeBytes(raw)
                    }
                    "namlib" -> {
                        val safe = key.replace(Regex("[^A-Za-z0-9._\\- ]"), "_").trim().ifEmpty { "Capture.nam" }
                        File(vaultDir("namlib"), safe).writeBytes(raw)
                    }
                    "ir-slots" -> {
                        val s = key.toIntOrNull()?.coerceIn(0, 19) ?: return false
                        File(vaultDir("ir-slots"), "%02d.wav".format(s)).writeBytes(raw)
                        val irSlots = meta.optJSONObject("irSlots") ?: JSONObject().also { meta.put("irSlots", it) }
                        val parts = name.split("|", limit = 3)
                        val irNm = parts.getOrElse(0) { "IR %02d".format(s + 1) }.trim().ifEmpty { "IR %02d".format(s + 1) }.take(16)
                        val irFn = parts.getOrElse(1) { "IR_%02d.wav".format(s + 1) }.trim().ifEmpty { "IR_%02d.wav".format(s + 1) }
                        val irSum = parts.getOrElse(2) { "0" }.trim().toLongOrNull() ?: 0L
                        irSlots.put(s.toString(), JSONObject().apply {
                            put("slot", s)
                            put("name", irNm)
                            put("filename", irFn)
                            put("checksum", irSum)
                            put("size", raw.size)
                            put("updatedAt", System.currentTimeMillis())
                        })
                    }
                    "snaptone-slots" -> {
                        val s = key.toIntOrNull()?.coerceIn(0, 9) ?: return false
                        val blob = if (raw.size >= 0x1288) raw.copyOfRange(0, 0x1288) else raw
                        if (blob.size != 0x1288 || blob[0] != 'V'.code.toByte() || blob[1] != 'T'.code.toByte() || blob[2] != 'S'.code.toByte() || blob[3] != 'I'.code.toByte()) return false
                        File(vaultDir("snaptone-slots"), "%02d.clo".format(s)).writeBytes(blob)
                        val stSlots = meta.optJSONObject("snaptoneSlots") ?: JSONObject().also { meta.put("snaptoneSlots", it) }
                        val parts = name.split("|", limit = 2)
                        val stNm = parts.getOrElse(0) { "SnapTone %02d".format(s + 1) }.trim().ifEmpty { "SnapTone %02d".format(s + 1) }.take(15)
                        val stFn = parts.getOrElse(1) { "SnapTone_%02d.clo".format(s + 1) }.trim().ifEmpty { "SnapTone_%02d.clo".format(s + 1) }
                        stSlots.put(s.toString(), JSONObject().apply {
                            put("slot", s)
                            put("block", if (s < 5) "AMP" else "DST")
                            put("name", stNm)
                            put("filename", stFn)
                            put("size", blob.size)
                            put("updatedAt", System.currentTimeMillis())
                        })
                    }
                    "globals" -> {
                        File(vaultDir(), "globals.json").writeBytes(raw)
                        meta.put("globalsSavedAt", System.currentTimeMillis())
                        try {
                            val gObj = JSONObject(String(raw, Charsets.UTF_8))
                            val gt = gObj.optString("firmwareTag", "").trim().uppercase(java.util.Locale.US)
                            val gm = gObj.optString("firmwareMode", "").trim()
                            if (gt in setOf("GT", "GPF", "GPS", "STK", "MOD")) meta.put("firmwareTag", gt)
                            if (gm.isNotEmpty()) meta.put("firmwareMode", gm)
                        } catch (_: Exception) {}
                    }
                    else -> return false
                }
                meta.put("syncedAt", System.currentTimeMillis())
                vaultSaveMeta(meta)
                true
            } catch (_: Exception) {
                false
            }
        }

        @JavascriptInterface
        fun vaultDeleteItem(category: String, key: String): Boolean {
            return try {
                val cat = category.trim().lowercase()
                val meta = vaultLoadMeta()
                when (cat) {
                    "ir-slots" -> {
                        val s = key.toIntOrNull()?.coerceIn(0, 19) ?: return false
                        File(vaultDir("ir-slots"), "%02d.wav".format(s)).delete()
                        meta.optJSONObject("irSlots")?.remove(s.toString())
                    }
                    "snaptone-slots" -> {
                        val s = key.toIntOrNull()?.coerceIn(0, 9) ?: return false
                        File(vaultDir("snaptone-slots"), "%02d.clo".format(s)).delete()
                        meta.optJSONObject("snaptoneSlots")?.remove(s.toString())
                    }
                    "nams" -> {
                        val s = key.toIntOrNull()?.coerceIn(0, 31) ?: return false
                        File(vaultDir("nams"), "%02d.bin".format(s)).delete()
                        File(vaultDir("nams"), "%02d.nam".format(s)).delete()
                        meta.optJSONObject("nams")?.remove(s.toString())
                    }
                    else -> return false
                }
                vaultSaveMeta(meta)
                true
            } catch (_: Exception) {
                false
            }
        }

        @JavascriptInterface
        fun vaultSummary(): String {
            return try {
                val meta = vaultLoadMeta()
                val names = meta.optJSONObject("names") ?: JSONObject()
                val namNames = meta.optJSONObject("nams") ?: JSONObject()
                val pDir = vaultDir("presets")
                val sDir = vaultDir("scenes")
                val nDir = vaultDir("nams")
                val nlDir = vaultDir("namlib")
                val iDir = vaultDir("irs")

                val pArr = JSONArray()
                var scCnt = 0
                (pDir.listFiles()?.sortedBy { it.name } ?: emptyList()).forEach { f ->
                    if (f.isFile && f.name.endsWith(".prst") && f.name.length >= 8) {
                        val s = f.name.substring(0, 3).toIntOrNull()
                        if (s != null && s in 0..255) {
                            val hasSc = File(sDir, "%03d.gpscene".format(s)).isFile
                            if (hasSc) scCnt++
                            pArr.put(JSONObject().apply {
                                put("slot", s)
                                put("position", vaultSlotLabel(s))
                                put("name", names.optString(s.toString(), "").ifEmpty { "Preset %03d".format(s + 1) })
                                put("hasScene", hasSc)
                            })
                        }
                    }
                }
                val nArr = JSONArray()
                val seenNamSlots = HashSet<Int>()
                (nDir.listFiles()?.sortedBy { it.name } ?: emptyList()).forEach { f ->
                    if (f.isFile && (f.name.endsWith(".bin") || f.name.endsWith(".nam")) && f.name.length >= 6) {
                        val s = f.name.substring(0, 2).toIntOrNull()
                        if (s != null && s in 0..31 && seenNamSlots.add(s)) {
                            nArr.put(JSONObject().apply {
                                put("slot", s)
                                put("name", namNames.optString(s.toString(), "").ifEmpty { "NAM %02d".format(s + 1) })
                                put("isRawNam", f.name.endsWith(".nam"))
                            })
                        }
                    }
                }
                val nlArr = JSONArray()
                (nlDir.listFiles()?.sortedBy { it.name } ?: emptyList()).forEach { f ->
                    if (f.isFile) {
                        nlArr.put(JSONObject().apply {
                            put("filename", f.name)
                            put("name", f.nameWithoutExtension)
                            put("size", f.length())
                        })
                    }
                }
                val iArr = JSONArray()
                (iDir.listFiles()?.sortedBy { it.name } ?: emptyList()).forEach { f ->
                    if (f.isFile) {
                        iArr.put(JSONObject().apply {
                            put("filename", f.name)
                            put("name", f.nameWithoutExtension)
                            put("size", f.length())
                        })
                    }
                }
                val irSlotsMeta = meta.optJSONObject("irSlots") ?: JSONObject()
                val irSlotDir = vaultDir("ir-slots")
                val irSlotsArr = JSONArray()
                var irSlotCnt = 0
                for (s in 0 until 20) {
                    val f = File(irSlotDir, "%02d.wav".format(s))
                    val archived = f.isFile
                    if (archived) irSlotCnt++
                    val e = irSlotsMeta.optJSONObject(s.toString())
                    irSlotsArr.put(JSONObject().apply {
                        put("slot", s)
                        put("label", "IR %02d".format(s + 1))
                        put("archived", archived)
                        put("name", if (archived) (e?.optString("name", "")?.ifEmpty { "IR %02d".format(s + 1) } ?: "IR %02d".format(s + 1)) else "")
                        put("filename", if (archived) (e?.optString("filename", "") ?: f.name) else "")
                        put("checksum", if (archived) (e?.optLong("checksum", 0L) ?: 0L) else 0L)
                        put("size", if (archived) f.length() else 0L)
                    })
                }
                val stSlotsMeta = meta.optJSONObject("snaptoneSlots") ?: JSONObject()
                val stSlotDir = vaultDir("snaptone-slots")
                val stSlotsArr = JSONArray()
                var stSlotCnt = 0
                for (s in 0 until 10) {
                    val f = File(stSlotDir, "%02d.clo".format(s))
                    val archived = f.isFile
                    if (archived) stSlotCnt++
                    val e = stSlotsMeta.optJSONObject(s.toString())
                    val blk = if (s < 5) "AMP" else "DST"
                    stSlotsArr.put(JSONObject().apply {
                        put("slot", s)
                        put("block", blk)
                        put("label", "$blk ${(s % 5) + 1}")
                        put("archived", archived)
                        put("name", if (archived) (e?.optString("name", "")?.ifEmpty { "$blk ${(s % 5) + 1}" } ?: "$blk ${(s % 5) + 1}") else "")
                        put("filename", if (archived) (e?.optString("filename", "") ?: f.name) else "")
                        put("size", if (archived) f.length() else 0L)
                    })
                }
                val namSlotsFull = JSONArray()
                for (s in 0 until 32) {
                    val fBin = File(nDir, "%02d.bin".format(s))
                    val fNam = File(nDir, "%02d.nam".format(s))
                    val archived = fBin.isFile || fNam.isFile
                    namSlotsFull.put(JSONObject().apply {
                        put("slot", s)
                        put("label", "NAM %02d".format(s + 1))
                        put("archived", archived)
                        put("isRawNam", !fBin.isFile && fNam.isFile)
                        put("name", if (archived) namNames.optString(s.toString(), "NAM %02d".format(s + 1)) else "")
                    })
                }
                val hasGlobals = File(vaultDir(), "globals.json").isFile
                val hasOfflinePresets = File(vaultDir(), "offline-presets.json").isFile
                val localBkFile = File(vaultDir(), "local_rig_backup.zip")
                val phoneNamLibCnt = File(filesDir, "library/nam-library").listFiles()?.count { it.isFile } ?: 0
                val phoneIrLibCnt = File(filesDir, "library/ir-library").listFiles()?.count { it.isFile } ?: 0
                val phoneStLibCnt = File(filesDir, "library/snaptone-library").listFiles()?.count { it.isFile } ?: 0
                JSONObject().apply {
                    put("ok", true)
                    put("syncedAt", meta.optLong("syncedAt", 0L))
                    put("hasLocalBackup", localBkFile.isFile)
                    put("localBackupAt", meta.optLong("localBackupAt", 0L))
                    put("localBackupSize", if (localBkFile.isFile) localBkFile.length() else 0L)
                    put("pendingCloudSync", meta.optBoolean("pendingCloudSync", false))
                    put("presetCount", pArr.length())
                    put("scenesCount", scCnt)
                    put("namCount", nArr.length() + nlArr.length() + phoneNamLibCnt)
                    put("namSlotCount", nArr.length())
                    put("irCount", iArr.length() + phoneIrLibCnt)
                    put("irSlotCount", irSlotCnt)
                    put("snaptoneSlotCount", stSlotCnt)
                    put("snaptoneLibCount", phoneStLibCnt)
                    put("hasGlobals", hasGlobals)
                    put("hasOfflinePresets", hasOfflinePresets)
                    put("globalsSavedAt", if (hasGlobals) meta.optLong("globalsSavedAt", 0L) else 0L)
                    put("presets", pArr)
                    put("nams", nArr)
                    put("namSlots", namSlotsFull)
                    put("irSlots", irSlotsArr)
                    put("snaptoneSlots", stSlotsArr)
                    put("namLib", nlArr)
                    put("irs", iArr)
                    put("names", names)
                }.toString()
            } catch (e: Exception) {
                JSONObject().put("ok", false).put("error", e.message ?: "Error leyendo bóveda").toString()
            }
        }

        @JavascriptInterface
        fun vaultReadBase64(category: String, key: String): String {
            return try {
                val f = when (category.trim().lowercase()) {
                    "presets" -> File(vaultDir("presets"), "%03d.prst".format(key.toInt()))
                    "scenes" -> File(vaultDir("scenes"), "%03d.gpscene".format(key.toInt()))
                    "nams" -> {
                        val s = key.toInt()
                        val fb = File(vaultDir("nams"), "%02d.bin".format(s))
                        if (fb.isFile) fb else File(vaultDir("nams"), "%02d.nam".format(s))
                    }
                    "offline-presets" -> File(vaultDir(), "offline-presets.json")
                    "irs" -> {
                        val safe = File(key).name.replace(Regex("[^A-Za-z0-9._\\- ]"), "_").trim()
                        if (safe.isEmpty() || safe == "." || safe == "..") return ""
                        File(vaultDir("irs"), safe)
                    }
                    "namlib" -> {
                        val safe = File(key).name.replace(Regex("[^A-Za-z0-9._\\- ]"), "_").trim()
                        if (safe.isEmpty() || safe == "." || safe == "..") return ""
                        File(vaultDir("namlib"), safe)
                    }
                    "ir-slots" -> File(vaultDir("ir-slots"), "%02d.wav".format(key.toInt()))
                    "snaptone-slots" -> File(vaultDir("snaptone-slots"), "%02d.clo".format(key.toInt()))
                    "globals" -> File(vaultDir(), "globals.json")
                    else -> return ""
                }
                if (!f.isFile) "" else Base64.encodeToString(f.readBytes(), Base64.NO_WRAP)
            } catch (_: Exception) {
                ""
            }
        }

        @JavascriptInterface
        fun vaultSetFirmwareMeta(tag: String, mode: String): Boolean {
            return try {
                val meta = vaultLoadMeta()
                val t = tag.trim().uppercase(java.util.Locale.US)
                val m = mode.trim()
                if (t in setOf("GT", "GPF", "GPS", "STK", "MOD")) meta.put("firmwareTag", t)
                if (m.isNotEmpty()) meta.put("firmwareMode", m)
                vaultSaveMeta(meta)
                true
            } catch (_: Exception) {
                false
            }
        }

        private fun vaultResolveFirmwareTag(
            meta: JSONObject,
            explicitTag: String = "",
            explicitMode: String = "",
            sCnt: Int = 0,
            nCnt: Int = 0
        ): Pair<String, String> {
            val valid = setOf("GT", "GPF", "GPS", "STK", "MOD")
            val expT = explicitTag.trim().uppercase(java.util.Locale.US)
            val expM = explicitMode.trim()
            if (expT in valid) return expT to expM
            val mTag = meta.optString("firmwareTag", "").trim().uppercase(java.util.Locale.US)
            val mMode = meta.optString("firmwareMode", "").trim()
            if (mTag in valid) return mTag to mMode.ifEmpty { expM }
            val glFile = File(vaultDir(), "globals.json")
            if (glFile.isFile) {
                try {
                    val gObj = JSONObject(glFile.readText(Charsets.UTF_8))
                    val gt = gObj.optString("firmwareTag", "").trim().uppercase(java.util.Locale.US)
                    val gm = gObj.optString("firmwareMode", "").trim()
                    if (gt in valid) return gt to gm.ifEmpty { mMode }
                } catch (_: Exception) {}
            }
            val modeLow = expM.ifEmpty { mMode }.lowercase(java.util.Locale.US)
            val inferred = when {
                modeLow.contains("forge") || modeLow.contains("gpf1") -> "GPF"
                modeLow.contains("snap") || modeLow.contains("gsp1") -> "GPS"
                modeLow.contains("goaltoday") || modeLow.contains("mx42") || modeLow.contains("mx43") -> "GT"
                modeLow.contains("stock") || modeLow.contains("valeton") -> "STK"
                sCnt > 0 || nCnt > 0 -> "GT"
                else -> "STK"
            }
            return inferred to expM.ifEmpty { mMode }
        }

        @JavascriptInterface
        fun vaultExportRigZip(): String = vaultExportRigZipInternal("", "")

        private fun vaultExportRigZipInternal(explicitTag: String, explicitMode: String): String {
            return try {
                val meta = vaultLoadMeta()
                val pDir = vaultDir("presets")
                val sDir = vaultDir("scenes")
                val nDir = vaultDir("nams")
                val irDir = vaultDir("ir-slots")
                val stDir = vaultDir("snaptone-slots")
                val glFile = File(vaultDir(), "globals.json")
                val bos = java.io.ByteArrayOutputStream()
                var pCnt = 0; var sCnt = 0; var nCnt = 0; var irCnt = 0; var stCnt = 0; var hasGl = false
                var fwTag = "STK"
                var fwMode = ""
                java.util.zip.ZipOutputStream(bos).use { zos ->
                    fun addDir(dir: File, prefix: String, ext: String): Int {
                        var c = 0
                        (dir.listFiles()?.sortedBy { it.name } ?: emptyList()).forEach { f ->
                            if (f.isFile && f.name.endsWith(ext)) {
                                zos.putNextEntry(java.util.zip.ZipEntry("$prefix/${f.name}"))
                                zos.write(f.readBytes())
                                zos.closeEntry()
                                c++
                            }
                        }
                        return c
                    }
                    fun addDirAll(dir: File, prefix: String): Int {
                        var c = 0
                        (dir.listFiles()?.sortedBy { it.name } ?: emptyList()).forEach { f ->
                            if (f.isFile && !f.name.startsWith(".")) {
                                zos.putNextEntry(java.util.zip.ZipEntry("$prefix/${f.name}"))
                                zos.write(f.readBytes())
                                zos.closeEntry()
                                c++
                            }
                        }
                        return c
                    }
                    pCnt = addDir(pDir, "presets", ".prst")
                    sCnt = addDir(sDir, "scenes", ".gpscene")
                    nCnt = addDir(nDir, "nams", ".bin") + addDir(nDir, "nams", ".nam")
                    irCnt = addDir(irDir, "ir-slots", ".wav")
                    stCnt = addDir(stDir, "snaptone-slots", ".clo")
                    val libNamCnt = addDirAll(File(filesDir, "library/nam-library"), "library/nam-library")
                    val libIrCnt = addDirAll(File(filesDir, "library/ir-library"), "library/ir-library")
                    val libStCnt = addDirAll(File(filesDir, "library/snaptone-library"), "library/snaptone-library")
                    val offFile = File(vaultDir(), "offline-presets.json")
                    var hasOff = false
                    if (offFile.isFile) {
                        zos.putNextEntry(java.util.zip.ZipEntry("offline-presets.json"))
                        zos.write(offFile.readBytes())
                        zos.closeEntry()
                        hasOff = true
                    }
                    if (glFile.isFile) {
                        zos.putNextEntry(java.util.zip.ZipEntry("globals.json"))
                        zos.write(glFile.readBytes())
                        zos.closeEntry()
                        hasGl = true
                    }
                    val resolved = vaultResolveFirmwareTag(meta, explicitTag, explicitMode, sCnt, nCnt)
                    fwTag = resolved.first
                    fwMode = resolved.second
                    val manifest = JSONObject().apply {
                        put("format", "live-studio-rig-v1")
                        put("exportedAt", System.currentTimeMillis())
                        put("firmwareTag", fwTag)
                        put("firmwareMode", fwMode)
                        put("counts", JSONObject().apply {
                            put("presets", pCnt); put("scenes", sCnt); put("nams", nCnt)
                            put("irSlots", irCnt); put("snaptoneSlots", stCnt); put("globals", hasGl)
                            put("phoneNamLib", libNamCnt); put("phoneIrLib", libIrCnt); put("phoneSnaptoneLib", libStCnt)
                            put("offlinePresets", hasOff)
                        })
                        put("names", meta.optJSONObject("names") ?: JSONObject())
                        put("nams", meta.optJSONObject("nams") ?: JSONObject())
                        put("irSlots", meta.optJSONObject("irSlots") ?: JSONObject())
                        put("snaptoneSlots", meta.optJSONObject("snaptoneSlots") ?: JSONObject())
                    }
                    zos.putNextEntry(java.util.zip.ZipEntry("rig-manifest.json"))
                    zos.write(manifest.toString(2).toByteArray(Charsets.UTF_8))
                    zos.closeEntry()
                }
                val ts = java.text.SimpleDateFormat("yyyyMMdd_HHmmss", java.util.Locale.US).format(java.util.Date())
                val fn = "GP200_Rig_Completo_${fwTag}_$ts.zip"
                JSONObject().apply {
                    put("ok", true)
                    put("filename", fn)
                    put("firmwareTag", fwTag)
                    put("firmwareMode", fwMode)
                    put("mime", "application/zip")
                    put("base64", Base64.encodeToString(bos.toByteArray(), Base64.NO_WRAP))
                    put("counts", JSONObject().apply {
                        put("presets", pCnt); put("scenes", sCnt); put("nams", nCnt)
                        put("irSlots", irCnt); put("snaptoneSlots", stCnt); put("globals", hasGl)
                    })
                }.toString()
            } catch (e: Exception) {
                JSONObject().put("ok", false).put("error", e.message ?: "Error exportando Rig").toString()
            }
        }

        @JavascriptInterface
        fun vaultImportRigZip(base64Zip: String): String {
            return try {
                val rawZip = Base64.decode(base64Zip, Base64.DEFAULT)
                val meta = vaultLoadMeta()
                val names = meta.optJSONObject("names") ?: JSONObject().also { meta.put("names", it) }
                val nams = meta.optJSONObject("nams") ?: JSONObject().also { meta.put("nams", it) }
                val irSlots = meta.optJSONObject("irSlots") ?: JSONObject().also { meta.put("irSlots", it) }
                val stSlots = meta.optJSONObject("snaptoneSlots") ?: JSONObject().also { meta.put("snaptoneSlots", it) }
                var manifest: JSONObject? = null
                val entries = LinkedHashMap<String, ByteArray>()
                java.util.zip.ZipInputStream(java.io.ByteArrayInputStream(rawZip)).use { zis ->
                    var e = zis.nextEntry
                    while (e != null) {
                        if (!e.isDirectory && !e.name.contains("..")) {
                            val bytes = zis.readBytes()
                            entries[e.name] = bytes
                            if (e.name == "rig-manifest.json") {
                                manifest = try { JSONObject(String(bytes, Charsets.UTF_8)) } catch (_: Exception) { null }
                            }
                        }
                        zis.closeEntry()
                        e = zis.nextEntry
                    }
                }
                var pCnt = 0; var sCnt = 0; var nCnt = 0; var irCnt = 0; var stCnt = 0; var hasGl = false
                val mNames = manifest?.optJSONObject("names")
                val mNams = manifest?.optJSONObject("nams")
                val mIrs = manifest?.optJSONObject("irSlots")
                val mSts = manifest?.optJSONObject("snaptoneSlots")
                for ((entryName, bytes) in entries) {
                    val base = File(entryName).name
                    when {
                        entryName.startsWith("presets/") && base.endsWith(".prst") && base.length >= 8 -> {
                            val s = base.substring(0, 3).toIntOrNull()
                            if (s != null && s in 0..255) {
                                File(vaultDir("presets"), "%03d.prst".format(s)).writeBytes(bytes)
                                names.put(s.toString(), mNames?.optString(s.toString(), "")?.ifEmpty { "Preset %03d".format(s + 1) } ?: "Preset %03d".format(s + 1))
                                pCnt++
                            }
                        }
                        entryName.startsWith("scenes/") && base.endsWith(".gpscene") && base.length >= 11 -> {
                            val s = base.substring(0, 3).toIntOrNull()
                            if (s != null && s in 0..255) {
                                File(vaultDir("scenes"), "%03d.gpscene".format(s)).writeBytes(bytes)
                                sCnt++
                            }
                        }
                        entryName.startsWith("nams/") && (base.endsWith(".bin") || base.endsWith(".nam")) && base.length >= 6 -> {
                            val s = base.substring(0, 2).toIntOrNull()
                            if (s != null && s in 0..31 && bytes.isNotEmpty()) {
                                val isBin = base.endsWith(".bin") && bytes.size == 7552
                                val dest = File(vaultDir("nams"), if (isBin) "%02d.bin".format(s) else "%02d.nam".format(s))
                                dest.writeBytes(bytes)
                                nams.put(s.toString(), mNams?.optString(s.toString(), "")?.ifEmpty { "NAM %02d".format(s + 1) } ?: "NAM %02d".format(s + 1))
                                nCnt++
                            }
                        }
                        entryName.startsWith("library/nam-library/") && base.isNotEmpty() -> {
                            val d = File(filesDir, "library/nam-library").apply { mkdirs() }
                            File(d, base).writeBytes(bytes)
                        }
                        entryName.startsWith("library/ir-library/") && base.isNotEmpty() -> {
                            val d = File(filesDir, "library/ir-library").apply { mkdirs() }
                            File(d, base).writeBytes(bytes)
                        }
                        entryName.startsWith("library/snaptone-library/") && base.isNotEmpty() -> {
                            val d = File(filesDir, "library/snaptone-library").apply { mkdirs() }
                            File(d, base).writeBytes(bytes)
                        }
                        entryName == "offline-presets.json" -> {
                            File(vaultDir(), "offline-presets.json").writeBytes(bytes)
                        }
                        entryName.startsWith("ir-slots/") && base.endsWith(".wav") && base.length >= 6 -> {
                            val s = base.substring(0, 2).toIntOrNull()
                            if (s != null && s in 0..19) {
                                File(vaultDir("ir-slots"), "%02d.wav".format(s)).writeBytes(bytes)
                                val me = mIrs?.optJSONObject(s.toString())
                                irSlots.put(s.toString(), JSONObject().apply {
                                    put("slot", s)
                                    put("name", me?.optString("name", "")?.ifEmpty { "IR %02d".format(s + 1) } ?: "IR %02d".format(s + 1))
                                    put("filename", me?.optString("filename", "")?.ifEmpty { base } ?: base)
                                    put("checksum", me?.optLong("checksum", 0L) ?: 0L)
                                    put("size", bytes.size)
                                })
                                irCnt++
                            }
                        }
                        entryName.startsWith("snaptone-slots/") && base.endsWith(".clo") && base.length >= 6 -> {
                            val s = base.substring(0, 2).toIntOrNull()
                            if (s != null && s in 0..9 && bytes.size >= 0x1288) {
                                val blob = bytes.copyOfRange(0, 0x1288)
                                File(vaultDir("snaptone-slots"), "%02d.clo".format(s)).writeBytes(blob)
                                val me = mSts?.optJSONObject(s.toString())
                                stSlots.put(s.toString(), JSONObject().apply {
                                    put("slot", s)
                                    put("block", if (s < 5) "AMP" else "DST")
                                    put("name", me?.optString("name", "")?.ifEmpty { "SnapTone %02d".format(s + 1) } ?: "SnapTone %02d".format(s + 1))
                                    put("filename", me?.optString("filename", "")?.ifEmpty { base } ?: base)
                                    put("size", blob.size)
                                })
                                stCnt++
                            }
                        }
                        entryName == "globals.json" -> {
                            File(vaultDir(), "globals.json").writeBytes(bytes)
                            meta.put("globalsSavedAt", System.currentTimeMillis())
                            try {
                                val gObj = JSONObject(String(bytes, Charsets.UTF_8))
                                val gt = gObj.optString("firmwareTag", "").trim().uppercase(java.util.Locale.US)
                                val gm = gObj.optString("firmwareMode", "").trim()
                                if (gt in setOf("GT", "GPF", "GPS", "STK", "MOD")) meta.put("firmwareTag", gt)
                                if (gm.isNotEmpty()) meta.put("firmwareMode", gm)
                            } catch (_: Exception) {}
                            hasGl = true
                        }
                    }
                }
                val mFwTag = manifest?.optString("firmwareTag", "")?.trim()?.uppercase(java.util.Locale.US).orEmpty()
                val mFwMode = manifest?.optString("firmwareMode", "")?.trim().orEmpty()
                if (mFwTag in setOf("GT", "GPF", "GPS", "STK", "MOD")) meta.put("firmwareTag", mFwTag)
                if (mFwMode.isNotEmpty()) meta.put("firmwareMode", mFwMode)
                meta.put("syncedAt", System.currentTimeMillis())
                vaultSaveMeta(meta)
                JSONObject().apply {
                    put("ok", true)
                    put("imported", JSONObject().apply {
                        put("presets", pCnt); put("scenes", sCnt); put("nams", nCnt)
                        put("irSlots", irCnt); put("snaptoneSlots", stCnt); put("globals", hasGl)
                    })
                }.toString()
            } catch (e: Exception) {
                JSONObject().put("ok", false).put("error", e.message ?: "Error importando Rig").toString()
            }
        }

        private fun sha256Hex(bytes: ByteArray): String {
            val md = java.security.MessageDigest.getInstance("SHA-256")
            return md.digest(bytes).joinToString("") { "%02x".format(it) }
        }

        private fun vaultSaveLocalBackupMeta(
            zipBytes: ByteArray,
            counts: JSONObject,
            fwTag: String,
            fwMode: String,
            pendingCloud: Boolean
        ) {
            try {
                File(vaultDir(), "local_rig_backup.zip").writeBytes(zipBytes)
                val meta = vaultLoadMeta()
                meta.put("localBackupAt", System.currentTimeMillis())
                meta.put("localBackupSize", zipBytes.size.toLong())
                meta.put("localBackupCounts", counts)
                meta.put("pendingCloudSync", pendingCloud)
                if (fwTag.isNotBlank()) meta.put("firmwareTag", fwTag.trim().uppercase(java.util.Locale.US))
                if (fwMode.isNotBlank()) meta.put("firmwareMode", fwMode.trim())
                vaultSaveMeta(meta)
            } catch (_: Exception) {}
        }

        private fun hasLocalVaultData(): Boolean {
            if (File(vaultDir(), "local_rig_backup.zip").isFile) return true
            if (File(vaultDir(), "globals.json").isFile) return true
            val dirs = listOf(
                vaultDir("presets"),
                vaultDir("scenes"),
                vaultDir("nams"),
                vaultDir("ir-slots"),
                vaultDir("snaptone-slots"),
                File(filesDir, "library/nam-library"),
                File(filesDir, "library/ir-library"),
                File(filesDir, "library/snaptone-library")
            )
            if (dirs.any { d -> d.listFiles()?.any { it.isFile && !it.name.startsWith(".") } == true }) return true
            val offF = File(vaultDir(), "offline-presets.json")
            if (offF.isFile) {
                try {
                    val obj = JSONObject(offF.readText(Charsets.UTF_8))
                    val arr = obj.optJSONArray("presets")
                    if (arr != null && arr.length() > 0) return true
                } catch (_: Exception) {}
            }
            return false
        }

        private fun offlinePresetSignature(p: JSONObject): String {
            val canon = JSONObject().apply {
                put("name", p.optString("name", "").trim().lowercase(java.util.Locale.US))
                put("volume", p.optInt("volume", 50))
                put("tempo", p.optInt("tempo", 120))
                put("chain", p.optJSONArray("chain")?.toString() ?: "")
                put("effects", p.optJSONArray("effects")?.toString() ?: "")
            }
            return sha256Hex(canon.toString().toByteArray(Charsets.UTF_8))
        }

        private fun uniqueLocalFilename(dir: File, origName: String): String {
            val dot = origName.lastIndexOf('.')
            val stem = if (dot > 0) origName.substring(0, dot) else origName
            val ext = if (dot > 0) origName.substring(dot) else ""
            var i = 1
            while (true) {
                val cand = "${stem}_local${if (i == 1) "" else "_$i"}$ext"
                if (!File(dir, cand).exists()) return cand
                i++
            }
        }

        private fun vaultSmartMergeCloudZip(rawZip: ByteArray): JSONObject {
            val cloudNamHashes = HashSet<String>()
            val cloudNamNames = HashMap<String, String>()
            val cloudIrHashes = HashSet<String>()
            val cloudIrNames = HashMap<String, String>()
            val cloudStHashes = HashSet<String>()
            val cloudStNames = HashMap<String, String>()
            val cloudPresetSlots = HashSet<Int>()
            val cloudSceneSlots = HashSet<Int>()
            val cloudNamSlots = HashSet<Int>()
            val cloudIrSlots = HashSet<Int>()
            val cloudStSlots = HashSet<Int>()
            var cloudHasGlobals = false
            var cloudOfflineBytes: ByteArray? = null

            java.util.zip.ZipInputStream(java.io.ByteArrayInputStream(rawZip)).use { zis ->
                var e = zis.nextEntry
                while (e != null) {
                    if (!e.isDirectory && !e.name.contains("..")) {
                        val entryName = e.name
                        val base = File(entryName).name
                        val bytes = zis.readBytes()
                        when {
                            entryName.startsWith("library/nam-library/") && base.isNotEmpty() -> {
                                val h = sha256Hex(bytes); cloudNamHashes.add(h); cloudNamNames[base] = h
                            }
                            entryName.startsWith("library/ir-library/") && base.isNotEmpty() -> {
                                val h = sha256Hex(bytes); cloudIrHashes.add(h); cloudIrNames[base] = h
                            }
                            entryName.startsWith("library/snaptone-library/") && base.isNotEmpty() -> {
                                val h = sha256Hex(bytes); cloudStHashes.add(h); cloudStNames[base] = h
                            }
                            entryName.startsWith("presets/") && base.endsWith(".prst") && base.length >= 8 -> {
                                base.substring(0, 3).toIntOrNull()?.let { cloudPresetSlots.add(it) }
                            }
                            entryName.startsWith("scenes/") && base.endsWith(".gpscene") && base.length >= 11 -> {
                                base.substring(0, 3).toIntOrNull()?.let { cloudSceneSlots.add(it) }
                            }
                            entryName.startsWith("nams/") && (base.endsWith(".bin") || base.endsWith(".nam")) && base.length >= 6 -> {
                                base.substring(0, 2).toIntOrNull()?.let { cloudNamSlots.add(it) }
                            }
                            entryName.startsWith("ir-slots/") && base.endsWith(".wav") && base.length >= 6 -> {
                                base.substring(0, 2).toIntOrNull()?.let { cloudIrSlots.add(it) }
                            }
                            entryName.startsWith("snaptone-slots/") && base.endsWith(".clo") && base.length >= 6 -> {
                                base.substring(0, 2).toIntOrNull()?.let { cloudStSlots.add(it) }
                            }
                            entryName == "globals.json" -> cloudHasGlobals = true
                            entryName == "offline-presets.json" -> cloudOfflineBytes = bytes
                        }
                    }
                    zis.closeEntry()
                    e = zis.nextEntry
                }
            }

            var deduped = 0
            var added = 0

            fun mergeLibDir(dir: File, cHashes: Set<String>, cNames: Map<String, String>) {
                if (!dir.isDirectory) return
                (dir.listFiles() ?: emptyArray()).forEach { f ->
                    if (!f.isFile || f.name.startsWith(".")) return@forEach
                    val lh = try { sha256Hex(f.readBytes()) } catch (_: Exception) { return@forEach }
                    if (lh in cHashes) {
                        deduped++
                        if (cNames[f.name] != lh) {
                            try { f.delete() } catch (_: Exception) {}
                        }
                    } else {
                        added++
                        if (f.name in cNames && cNames[f.name] != lh) {
                            val newName = uniqueLocalFilename(dir, f.name)
                            try { f.renameTo(File(dir, newName)) } catch (_: Exception) {}
                        }
                    }
                }
            }

            mergeLibDir(File(filesDir, "library/nam-library"), cloudNamHashes, cloudNamNames)
            mergeLibDir(File(filesDir, "library/ir-library"), cloudIrHashes, cloudIrNames)
            mergeLibDir(File(filesDir, "library/snaptone-library"), cloudStHashes, cloudStNames)

            // Merge offline-presets.json with Cloud priority & canonical signature deduplication
            var mergedOfflineJson: String? = null
            val localOffFile = File(vaultDir(), "offline-presets.json")
            val localOffObj = if (localOffFile.isFile) {
                try { JSONObject(localOffFile.readText(Charsets.UTF_8)) } catch (_: Exception) { null }
            } else null
            val cloudOffObj = cloudOfflineBytes?.let {
                try { JSONObject(String(it, Charsets.UTF_8)) } catch (_: Exception) { null }
            }
            if (cloudOffObj != null || localOffObj != null) {
                val mergedPresets = JSONArray()
                val cloudSigs = HashSet<String>()
                val mergedTags = JSONObject()
                val cPresets = cloudOffObj?.optJSONArray("presets") ?: JSONArray()
                for (i in 0 until cPresets.length()) {
                    val item = cPresets.optJSONObject(i) ?: continue
                    mergedPresets.put(item)
                    cloudSigs.add(offlinePresetSignature(item))
                }
                val lTags = localOffObj?.optJSONObject("tags")
                lTags?.keys()?.forEach { k -> mergedTags.put(k, lTags.get(k)) }
                val cTags = cloudOffObj?.optJSONObject("tags")
                cTags?.keys()?.forEach { k -> mergedTags.put(k, cTags.get(k)) }

                val lPresets = localOffObj?.optJSONArray("presets") ?: JSONArray()
                for (i in 0 until lPresets.length()) {
                    val item = lPresets.optJSONObject(i) ?: continue
                    val sig = offlinePresetSignature(item)
                    if (sig in cloudSigs) {
                        deduped++
                    } else {
                        mergedPresets.put(item)
                        cloudSigs.add(sig)
                        added++
                    }
                }
                mergedOfflineJson = JSONObject().apply {
                    put("format", "live-studio-offline-presets-v1")
                    put("savedAt", System.currentTimeMillis())
                    put("presets", mergedPresets)
                    put("tags", mergedTags)
                }.toString()
            }

            // Count any local-only Vault slots not present in Cloud
            vaultDir("presets").listFiles()?.forEach { f ->
                if (f.isFile && f.name.endsWith(".prst") && f.name.length >= 8) {
                    val s = f.name.substring(0, 3).toIntOrNull()
                    if (s != null && s !in cloudPresetSlots) added++
                }
            }
            vaultDir("scenes").listFiles()?.forEach { f ->
                if (f.isFile && f.name.endsWith(".gpscene") && f.name.length >= 11) {
                    val s = f.name.substring(0, 3).toIntOrNull()
                    if (s != null && s !in cloudSceneSlots) added++
                }
            }
            vaultDir("nams").listFiles()?.forEach { f ->
                if (f.isFile && (f.name.endsWith(".bin") || f.name.endsWith(".nam")) && f.name.length >= 6) {
                    val s = f.name.substring(0, 2).toIntOrNull()
                    if (s != null && s !in cloudNamSlots) added++
                }
            }
            vaultDir("ir-slots").listFiles()?.forEach { f ->
                if (f.isFile && f.name.endsWith(".wav") && f.name.length >= 6) {
                    val s = f.name.substring(0, 2).toIntOrNull()
                    if (s != null && s !in cloudIrSlots) added++
                }
            }
            vaultDir("snaptone-slots").listFiles()?.forEach { f ->
                if (f.isFile && f.name.endsWith(".clo") && f.name.length >= 6) {
                    val s = f.name.substring(0, 2).toIntOrNull()
                    if (s != null && s !in cloudStSlots) added++
                }
            }
            if (File(vaultDir(), "globals.json").isFile && !cloudHasGlobals) added++

            // Authoritatively import Cloud ZIP (unique local files stay intact)
            val impRes = JSONObject(vaultImportRigZip(Base64.encodeToString(rawZip, Base64.NO_WRAP)))
            if (mergedOfflineJson != null) {
                try { File(vaultDir(), "offline-presets.json").writeText(mergedOfflineJson, Charsets.UTF_8) } catch (_: Exception) {}
            }
            return JSONObject().apply {
                put("ok", impRes.optBoolean("ok", true))
                put("deduped", deduped)
                put("added", added)
                put("imported", impRes.optJSONObject("imported") ?: JSONObject())
            }
        }

        @JavascriptInterface
        fun vaultShareBundle(specJson: String): String {
            return try {
                val body = JSONObject(specJson)
                val kind = body.optString("kind", "presets").trim().lowercase()
                val meta = vaultLoadMeta()
                val names = meta.optJSONObject("names") ?: JSONObject()
                val namNames = meta.optJSONObject("nams") ?: JSONObject()
                val pDir = vaultDir("presets")
                val sDir = vaultDir("scenes")
                val nDir = vaultDir("nams")
                val nlDir = vaultDir("namlib")
                val iDir = vaultDir("irs")

                if (kind == "irs") {
                    val files = body.optJSONArray("files") ?: JSONArray()
                    val picked = mutableListOf<Pair<String, ByteArray>>()
                    for (i in 0 until files.length()) {
                        val safe = files.optString(i, "").replace(Regex("[^A-Za-z0-9._\\- ]"), "_").trim()
                        val f = File(iDir, safe)
                        if (f.isFile) picked.add(f.name to f.readBytes())
                    }
                    if (picked.isEmpty()) throw IllegalStateException("No se encontraron IRs guardados en el teléfono.")
                    if (picked.size == 1) {
                        val (fn, raw) = picked[0]
                        return JSONObject().put("ok", true).put("filename", fn).put("mime", "audio/wav").put("count", 1)
                            .put("base64", Base64.encodeToString(raw, Base64.NO_WRAP)).toString()
                    }
                    val bos = java.io.ByteArrayOutputStream()
                    java.util.zip.ZipOutputStream(bos).use { zos ->
                        for ((fn, raw) in picked) { zos.putNextEntry(java.util.zip.ZipEntry(fn)); zos.write(raw); zos.closeEntry() }
                    }
                    return JSONObject().put("ok", true).put("filename", "GP200_IRs_${picked.size}.zip").put("mime", "application/zip")
                        .put("count", picked.size).put("base64", Base64.encodeToString(bos.toByteArray(), Base64.NO_WRAP)).toString()
                }

                if (kind == "captures" || kind == "nams" || kind == "nam") {
                    val picked = mutableListOf<Pair<String, ByteArray>>()
                    val sArr = body.optJSONArray("slots")
                    if (sArr != null) {
                        for (i in 0 until sArr.length()) {
                            val s = sArr.optInt(i, -1)
                            if (s in 0..31) {
                                val f = File(nDir, "%02d.bin".format(s))
                                if (f.isFile) {
                                    val nm = namNames.optString(s.toString(), "NAM_${s + 1}").replace(Regex("[^A-Za-z0-9._\\-]"), "_")
                                    picked.add("NAM%02d_%s.bin".format(s + 1, nm) to f.readBytes())
                                }
                            }
                        }
                    }
                    val fArr = body.optJSONArray("files")
                    if (fArr != null) {
                        for (i in 0 until fArr.length()) {
                            val safe = fArr.optString(i, "").replace(Regex("[^A-Za-z0-9._\\- ]"), "_").trim()
                            val f = File(nlDir, safe)
                            if (f.isFile) picked.add(f.name to f.readBytes())
                        }
                    }
                    if (picked.isEmpty()) throw IllegalStateException("No hay capturas guardadas en tu Bóveda para los slots elegidos.")
                    if (picked.size == 1) {
                        val (fn, raw) = picked[0]
                        return JSONObject().put("ok", true).put("filename", fn).put("mime", "application/octet-stream").put("count", 1)
                            .put("base64", Base64.encodeToString(raw, Base64.NO_WRAP)).toString()
                    }
                    val bos = java.io.ByteArrayOutputStream()
                    java.util.zip.ZipOutputStream(bos).use { zos ->
                        for ((fn, raw) in picked) { zos.putNextEntry(java.util.zip.ZipEntry(fn)); zos.write(raw); zos.closeEntry() }
                    }
                    return JSONObject().put("ok", true).put("filename", "GP200_Capturas_${picked.size}.zip").put("mime", "application/zip")
                        .put("count", picked.size).put("base64", Base64.encodeToString(bos.toByteArray(), Base64.NO_WRAP)).toString()
                }

                if (kind == "scene" || kind == "scenes") {
                    val scSlots = mutableListOf<Int>()
                    val scSeen = LinkedHashSet<Int>()
                    val bArr = body.optJSONArray("banks")
                    if (bArr != null) {
                        for (i in 0 until bArr.length()) {
                            val b = bArr.optInt(i, -1)
                            if (b in 0..63) for (k in 0 until 4) { val s = b * 4 + k; if (scSeen.add(s)) scSlots.add(s) }
                        }
                    }
                    val sArr = body.optJSONArray("slots")
                    if (sArr != null) {
                        for (i in 0 until sArr.length()) {
                            val s = sArr.optInt(i, -1)
                            if (s in 0..255 && scSeen.add(s)) scSlots.add(s)
                        }
                    }
                    val pickedSc = mutableListOf<Pair<String, ByteArray>>()
                    for (s in scSlots) {
                        val sf = File(sDir, "%03d.gpscene".format(s))
                        if (sf.isFile) {
                            val nm = names.optString(s.toString(), "Preset").replace(Regex("[^A-Za-z0-9._\\-]"), "_")
                            pickedSc.add("${vaultSlotLabel(s)}_${nm}.gpscene" to sf.readBytes())
                        }
                    }
                    if (pickedSc.isEmpty()) throw IllegalStateException("No hay escenas guardadas en la Bóveda para los slots elegidos.")
                    if (pickedSc.size == 1) {
                        val (fn, raw) = pickedSc[0]
                        return JSONObject().put("ok", true).put("filename", fn).put("mime", "application/json").put("count", 1)
                            .put("base64", Base64.encodeToString(raw, Base64.NO_WRAP)).toString()
                    }
                    val bos = java.io.ByteArrayOutputStream()
                    java.util.zip.ZipOutputStream(bos).use { zos ->
                        for ((fn, raw) in pickedSc) { zos.putNextEntry(java.util.zip.ZipEntry(fn)); zos.write(raw); zos.closeEntry() }
                    }
                    return JSONObject().put("ok", true).put("filename", "GP200_Escenas_${pickedSc.size}.zip").put("mime", "application/zip")
                        .put("count", pickedSc.size).put("base64", Base64.encodeToString(bos.toByteArray(), Base64.NO_WRAP)).toString()
                }

                // Presets / Banks from phone Vault
                val targetSlots = mutableListOf<Int>()
                val seen = LinkedHashSet<Int>()
                val bArr = body.optJSONArray("banks")
                if (bArr != null) {
                    for (i in 0 until bArr.length()) {
                        val b = bArr.optInt(i, -1)
                        if (b in 0..63) for (k in 0 until 4) { val s = b * 4 + k; if (seen.add(s)) targetSlots.add(s) }
                    }
                }
                val sArr = body.optJSONArray("slots")
                if (sArr != null) {
                    for (i in 0 until sArr.length()) {
                        val s = sArr.optInt(i, -1)
                        if (s in 0..255 && seen.add(s)) targetSlots.add(s)
                    }
                }
                val incSc = body.optBoolean("includeScenes", true)
                val existing = targetSlots.filter { File(pDir, "%03d.prst".format(it)).isFile }
                if (existing.isEmpty()) throw IllegalStateException("No tenés esos presets guardados en el teléfono. Sincronizá tu GP-200 una vez.")
                if (existing.size == 1 && !incSc) {
                    val s = existing[0]
                    val nm = names.optString(s.toString(), "Preset").replace(Regex("[^A-Za-z0-9._\\-]"), "_")
                    val raw = File(pDir, "%03d.prst".format(s)).readBytes()
                    return JSONObject().put("ok", true).put("filename", "${vaultSlotLabel(s)}_${nm}.prst")
                        .put("mime", "application/octet-stream").put("count", 1)
                        .put("base64", Base64.encodeToString(raw, Base64.NO_WRAP)).toString()
                }
                val bos = java.io.ByteArrayOutputStream()
                var scCnt = 0
                java.util.zip.ZipOutputStream(bos).use { zos ->
                    for (s in existing) {
                        val nm = names.optString(s.toString(), "Preset").replace(Regex("[^A-Za-z0-9._\\-]"), "_")
                        val pos = vaultSlotLabel(s)
                        zos.putNextEntry(java.util.zip.ZipEntry("${pos}_${nm}.prst"))
                        zos.write(File(pDir, "%03d.prst".format(s)).readBytes())
                        zos.closeEntry()
                        if (incSc) {
                            val sf = File(sDir, "%03d.gpscene".format(s))
                            if (sf.isFile) {
                                zos.putNextEntry(java.util.zip.ZipEntry("${pos}_${nm}.gpscene"))
                                zos.write(sf.readBytes())
                                zos.closeEntry()
                                scCnt++
                            }
                        }
                    }
                    zos.putNextEntry(java.util.zip.ZipEntry("manifest.json"))
                    zos.write(JSONObject().put("format", "live-studio-share-bundle-v1").put("source", "android-vault").put("count", existing.size).put("scenesCount", scCnt).toString(2).toByteArray(Charsets.UTF_8))
                    zos.closeEntry()
                }
                val zipName = if (existing.size == 1) "${vaultSlotLabel(existing[0])}.gp200pack.zip"
                    else if (bArr != null && bArr.length() == 1 && (sArr == null || sArr.length() == 0)) "GP200_Banco_%02d.zip".format(bArr.optInt(0) + 1)
                    else "GP200_${existing.size}_Presets.zip"
                JSONObject().put("ok", true).put("filename", zipName).put("mime", "application/zip")
                    .put("count", existing.size).put("base64", Base64.encodeToString(bos.toByteArray(), Base64.NO_WRAP)).toString()
            } catch (e: Exception) {
                JSONObject().put("ok", false).put("error", e.message ?: "Error empaquetando Bóveda").toString()
            }
        }

        /* ---------- NATIVE BINARY DOWNLOAD (TONE3000 / CLOUD DIRECT FOR USB-OTG) ---------- */
        @JavascriptInterface
        fun httpGetBase64(reqId: Int, urlStr: String) {
            httpGetBase64WithPin(reqId, urlStr, "")
        }

        @JavascriptInterface
        fun httpGetBase64WithPin(reqId: Int, urlStr: String, pin: String) {
            ioPool.execute {
                var conn: HttpURLConnection? = null
                try {
                    val u = URL(urlStr.trim())
                    if (u.protocol != "https" && u.protocol != "http") {
                        throw SecurityException("Protocolo no permitido.")
                    }
                    conn = (u.openConnection() as HttpURLConnection).apply {
                        requestMethod = "GET"
                        instanceFollowRedirects = true
                        connectTimeout = 8000
                        readTimeout = 25000
                        setRequestProperty("User-Agent", "LiveStudio-Android/1.9")
                        if (pin.isNotBlank()) setRequestProperty("X-GP200-Pin", pin.trim())
                    }
                    val code = conn.responseCode
                    if (code !in 200..299) {
                        throw IllegalStateException("Error descargando archivo (HTTP $code)")
                    }
                    val bos = java.io.ByteArrayOutputStream()
                    val buf = ByteArray(16384)
                    var total = 0
                    conn.inputStream.use { inp ->
                        while (true) {
                            val r = inp.read(buf)
                            if (r <= 0) break
                            total += r
                            if (total > 10 * 1024 * 1024) throw IllegalStateException("Archivo demasiado grande (>10 MB).")
                            bos.write(buf, 0, r)
                        }
                    }
                    val b64 = android.util.Base64.encodeToString(bos.toByteArray(), android.util.Base64.NO_WRAP)
                    val res = JSONObject().put("ok", true).put("size", total).put("base64", b64).toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 200, ${JSONObject.quote(res)});")
                } catch (e: Exception) {
                    val err = JSONObject().put("error", e.message ?: "Error descargando archivo").toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 502, ${JSONObject.quote(err)});")
                } finally {
                    conn?.disconnect()
                }
            }
        }

        /* ---------- NATIVE HTTP PROXY (LAN WI-FI) ---------- */
        @JavascriptInterface
        fun httpRequestAuth(reqId: Int, urlStr: String, method: String, authHeader: String, bodyJson: String) {
            ioPool.execute {
                var conn: HttpURLConnection? = null
                try {
                    conn = (URL(urlStr).openConnection() as HttpURLConnection).apply {
                        requestMethod = method
                        connectTimeout = 8000
                        readTimeout = 20000
                        setRequestProperty("Accept", "application/json")
                        setRequestProperty("User-Agent", "LiveStudio-Android/2.0")
                        if (authHeader.isNotBlank()) setRequestProperty("Authorization", authHeader)
                        if (method == "POST") {
                            setRequestProperty("Content-Type", "application/json")
                            doOutput = true
                            val payload = if (bodyJson.isNotBlank()) bodyJson else "{}"
                            outputStream.use { it.write(payload.toByteArray(Charsets.UTF_8)) }
                        }
                    }
                    val code = conn.responseCode
                    val stream = if (code in 200..299) conn.inputStream else conn.errorStream
                    val text = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() } ?: "{}"
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, $code, ${JSONObject.quote(text)});")
                } catch (e: Exception) {
                    val err = JSONObject().put("error", e.message ?: "Error de red").toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 503, ${JSONObject.quote(err)});")
                } finally {
                    conn?.disconnect()
                }
            }
        }

        @JavascriptInterface
        fun cloudPresetsRequest(reqId: Int, action: String, bodyJson: String) {
            ioPool.execute {
                try {
                    val body = if (bodyJson.isNotBlank()) JSONObject(bodyJson) else JSONObject()
                    val res = when (action) {
                        "list" -> cloudPresetsListNative(
                            source = body.optString("source", "all").trim().lowercase(Locale.ROOT),
                            page = body.optInt("page", 1).coerceAtLeast(1),
                            query = body.optString("q", "").trim()
                        )
                        "download" -> cloudPresetDownloadNative(
                            urlStr = body.optString("url", "").trim(),
                            suggestedName = body.optString("name", "cloud_preset.prst").trim()
                        )
                        else -> JSONObject().put("error", "Acción cloud desconocida: $action")
                    }
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 200, ${JSONObject.quote(res.toString())});")
                } catch (e: Exception) {
                    val err = JSONObject().put("error", e.message ?: "Error consultando presets online").toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 500, ${JSONObject.quote(err)});")
                }
            }
        }

        private fun httpFetchBytesNative(urlStr: String, postForm: String? = null, timeoutMs: Int = 16000, maxBytes: Int = 8 * 1024 * 1024): ByteArray {
            if (!urlStr.startsWith("https://", ignoreCase = true) && !urlStr.startsWith("http://", ignoreCase = true)) {
                throw IllegalArgumentException("URL inválida")
            }
            var curUrl = urlStr
            var redirects = 0
            while (redirects < 5) {
                val conn = (URL(curUrl).openConnection() as HttpURLConnection).apply {
                    instanceFollowRedirects = false
                    requestMethod = if (postForm != null && redirects == 0) "POST" else "GET"
                    connectTimeout = 9000
                    readTimeout = timeoutMs
                    setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14) Live-Studio/2.1.0")
                    if (postForm != null && redirects == 0) {
                        setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
                        doOutput = true
                        outputStream.use { it.write(postForm.toByteArray(Charsets.UTF_8)) }
                    }
                }
                try {
                    val code = conn.responseCode
                    if (code in listOf(301, 302, 303, 307, 308)) {
                        val loc = conn.getHeaderField("Location")?.trim().orEmpty()
                        if (loc.isEmpty()) throw IllegalStateException("Redirección vacía")
                        curUrl = URL(URL(curUrl), loc).toString()
                        redirects++
                        continue
                    }
                    if (code !in 200..299) throw IllegalStateException("HTTP $code")
                    val bos = java.io.ByteArrayOutputStream()
                    val buf = ByteArray(16384)
                    conn.inputStream.use { ins ->
                        while (true) {
                            val n = ins.read(buf)
                            if (n <= 0) break
                            if (bos.size() + n > maxBytes) throw IllegalStateException("Archivo excede 8 MB")
                            bos.write(buf, 0, n)
                        }
                    }
                    return bos.toByteArray()
                } finally {
                    conn.disconnect()
                }
            }
            throw IllegalStateException("Demasiadas redirecciones")
        }

        private fun stripHtmlNative(s: String): String =
            android.text.Html.fromHtml(s, android.text.Html.FROM_HTML_MODE_LEGACY).toString().replace(Regex("\\s+"), " ").trim()

        private fun parseGuitarPatchesNative(htmlTxt: String, page: Int): JSONObject {
            val arr = JSONArray()
            val seen = HashSet<String>()
            val cardRe = Regex("ID=(\\d+)['\"][^>]*>([\\s\\S]*?)</div>\\s*</div>", RegexOption.IGNORE_CASE)
            val h1Re = Regex("<h1[^>]*>([\\s\\S]*?)</h1>", RegexOption.IGNORE_CASE)
            val h2Re = Regex("<h2[^>]*>([\\s\\S]*?)</h2>", RegexOption.IGNORE_CASE)
            val dtRe = Regex("<p[^>]*>(\\d{4}-\\d{2}-\\d{2})</p>", RegexOption.IGNORE_CASE)
            val rtRe = Regex("Rating:\\s*(\\d)", RegexOption.IGNORE_CASE)
            for (m in cardRe.findAll(htmlTxt)) {
                val pid = m.groupValues[1]
                val id = "gp-$pid"
                if (!seen.add(id)) continue
                val blk = m.groupValues[2]
                val name = h1Re.find(blk)?.groupValues?.get(1)?.let { stripHtmlNative(it) }.orEmpty().ifEmpty { "Patch #$pid" }
                val artist = h2Re.find(blk)?.groupValues?.get(1)?.let { stripHtmlNative(it) }.orEmpty().ifEmpty { "Comunidad GP-200" }
                val date = dtRe.find(blk)?.groupValues?.get(1).orEmpty()
                val rating = rtRe.find(blk)?.groupValues?.get(1)?.toIntOrNull() ?: 0
                arr.put(JSONObject().apply {
                    put("id", id)
                    put("name", name)
                    put("artist", artist)
                    put("date", date)
                    put("rating", rating)
                    put("source", "guitarpatches")
                    put("sourceLabel", "GuitarPatches")
                    put("image", "")
                    put("pageUrl", "https://guitarpatches.com/patches.php?mode=show&unit=GP200&ID=$pid")
                    put("downloadUrl", "https://guitarpatches.com/download.php?unit=GP200&mode=download&ID=$pid")
                })
            }
            var maxPg = page.coerceAtLeast(1)
            for (pm in Regex("page=(\\d+)").findAll(htmlTxt)) {
                val n = pm.groupValues[1].toIntOrNull() ?: 1
                if (n > maxPg) maxPg = n
            }
            return JSONObject().put("presets", arr).put("page", page).put("totalPages", maxPg).put("source", "guitarpatches")
        }

        private fun fetchGuitarPatchesNative(page: Int, query: String): JSONObject {
            return if (query.isNotEmpty()) {
                val form = "sstring=" + java.net.URLEncoder.encode(query, "UTF-8")
                val raw = String(httpFetchBytesNative("https://guitarpatches.com/search.php?unit=GP200", form), Charsets.UTF_8)
                parseGuitarPatchesNative(raw, 1).put("totalPages", 1)
            } else {
                val raw = String(httpFetchBytesNative("https://guitarpatches.com/patches.php?unit=GP200&sort=date&page=$page"), Charsets.UTF_8)
                parseGuitarPatchesNative(raw, page)
            }
        }

        private fun fetchMythicFxNative(query: String): JSONObject {
            val raw = String(httpFetchBytesNative("https://www.mythicfx.co.uk/mfx-patches"), Charsets.UTF_8)
            val dlRe = Regex(
                """href="(https://www\.mythicfx\.co\.uk/_downloads/[A-Za-z0-9]+)"[^>]*class="[^"]*jw-download-content__image[^"]*"[\s\S]*?<h4[^>]*class="jw-download-content__title"[^>]*>([\s\S]*?)</h4>([\s\S]{0,400})""",
                RegexOption.IGNORE_CASE
            )
            val imgRe = Regex("""https://primary\.jwwb\.nl/public/[^\s"',?]+""", RegexOption.IGNORE_CASE)
            val cntRe = Regex("""(\d+)\s+downloads""", RegexOption.IGNORE_CASE)
            val matches = dlRe.findAll(raw).toList()
            val groups = mutableListOf<MutableList<MatchResult>>()
            for (m in matches) {
                if (groups.isNotEmpty() && (m.range.first - groups.last().last().range.last) < 3000) {
                    groups.last().add(m)
                } else {
                    groups.add(mutableListOf(m))
                }
            }
            val arr = JSONArray()
            val seenUrls = HashSet<String>()
            var prevEnd = 0
            val ql = query.lowercase(Locale.ROOT)
            for (g in groups) {
                val seg = raw.substring(prevEnd, g.first().range.first)
                prevEnd = g.last().range.last + 1
                val seenImgKeys = mutableListOf<String>()
                val imgByKey = LinkedHashMap<String, String>()
                for (im in imgRe.findAll(seg)) {
                    val u = im.value
                    val key = u.replace(Regex("-(?:high|standard)(\\.[a-z0-9]+)$", RegexOption.IGNORE_CASE), "$1")
                    if (!imgByKey.containsKey(key)) {
                        seenImgKeys.add(key)
                        imgByKey[key] = u
                    } else if (u.lowercase(Locale.ROOT).contains("-high.")) {
                        imgByKey[key] = u
                    }
                }
                val k = g.size
                val chosenKeys = if (seenImgKeys.size >= k) seenImgKeys.takeLast(k) else seenImgKeys
                g.forEachIndexed { idx, m ->
                    val dlUrl = m.groupValues[1]
                    if (!seenUrls.add(dlUrl)) return@forEachIndexed
                    val baseImg = if (idx < chosenKeys.size) (imgByKey[chosenKeys[idx]] ?: "") else ""
                    val imgUrl = if (baseImg.isNotEmpty()) "$baseImg?enable-io=true&width=480" else ""
                    val title = stripHtmlNative(m.groupValues[2]).replace(Regex("\\s*Zip$", RegexOption.IGNORE_CASE), "").trim()
                    val dls = cntRe.find(m.groupValues[3])?.groupValues?.get(1)?.let { "$it descargas" } ?: "Pack GP-200"
                    val artist = "MythicFX · $dls"
                    if (ql.isNotEmpty() && !title.lowercase(Locale.ROOT).contains(ql) && !artist.lowercase(Locale.ROOT).contains(ql)) {
                        return@forEachIndexed
                    }
                    val slug = dlUrl.substringAfterLast('/').take(10)
                    arr.put(JSONObject().apply {
                        put("id", "mfx-$slug")
                        put("name", title.ifEmpty { "MythicFX Pack" })
                        put("artist", artist)
                        put("date", "2026")
                        put("rating", 5)
                        put("source", "mythicfx")
                        put("sourceLabel", "MythicFX")
                        put("image", imgUrl)
                        put("pageUrl", "https://www.mythicfx.co.uk/mfx-patches")
                        put("downloadUrl", dlUrl)
                    })
                }
            }
            return JSONObject().put("presets", arr).put("page", 1).put("totalPages", 1).put("source", "mythicfx")
        }

        private fun fetchCopperChainCloudNative(query: String): JSONObject {
            val arr = JSONArray()
            try {
                val raw = String(httpFetchBytesNative("https://copperchain-labs.github.io/presets/index.json", timeoutMs = 8000), Charsets.UTF_8)
                val items = if (raw.trim().startsWith("[")) JSONArray(raw) else JSONObject(raw).optJSONArray("presets") ?: JSONArray()
                val ql = query.lowercase(Locale.ROOT)
                for (i in 0 until items.length()) {
                    val x = items.optJSONObject(i) ?: continue
                    val dlUrl = x.optString("downloadUrl", "").ifEmpty { x.optString("url", "") }
                    if (dlUrl.isEmpty()) continue
                    val nm = x.optString("name", "Preset ${i + 1}")
                    val ar = x.optString("artist", "").ifEmpty { x.optString("author", "Live Studio") }
                    if (ql.isNotEmpty() && !nm.lowercase(Locale.ROOT).contains(ql) && !ar.lowercase(Locale.ROOT).contains(ql)) continue
                    arr.put(JSONObject().apply {
                        put("id", "ls-${x.optString("id", i.toString())}")
                        put("name", nm)
                        put("artist", ar)
                        put("date", x.optString("date", ""))
                        put("rating", x.optInt("rating", 5))
                        put("source", "livestage")
                        put("sourceLabel", "CopperChain")
                        put("image", x.optString("image", ""))
                        put("pageUrl", x.optString("pageUrl", "https://copperchain-labs.github.io/"))
                        put("downloadUrl", dlUrl)
                    })
                }
            } catch (_: Exception) {}
            return JSONObject().put("presets", arr).put("page", 1).put("totalPages", 1).put("source", "livestage")
        }

        private fun cloudPresetsListNative(source: String, page: Int, query: String): JSONObject {
            return when (source) {
                "guitarpatches" -> fetchGuitarPatchesNative(page, query)
                "mythicfx" -> fetchMythicFxNative(query)
                "livestage", "copperchain" -> fetchCopperChainCloudNative(query)
                else -> {
                    val cc = try { fetchCopperChainCloudNative(query).optJSONArray("presets") } catch (_: Exception) { null } ?: JSONArray()
                    val mfx = if (query.isNotEmpty() || page == 1) {
                        try { fetchMythicFxNative(query).optJSONArray("presets") } catch (_: Exception) { null } ?: JSONArray()
                    } else JSONArray()
                    val gpObj = try { fetchGuitarPatchesNative(page, query) } catch (_: Exception) { null }
                    val gp = gpObj?.optJSONArray("presets") ?: JSONArray()
                    val totalPages = (gpObj?.optInt("totalPages", 1) ?: 1).coerceAtLeast(1)
                    val combined = JSONArray()
                    for (i in 0 until cc.length()) combined.put(cc.get(i))
                    var i = 0; var j = 0
                    while (i < mfx.length() || j < gp.length()) {
                        if (i < mfx.length()) combined.put(mfx.get(i++))
                        if (j < gp.length()) combined.put(gp.get(j++))
                    }
                    JSONObject().put("presets", combined).put("page", page).put("totalPages", totalPages).put("source", "all")
                }
            }
        }

        private fun cloudPresetDownloadNative(urlStr: String, suggestedName: String): JSONObject {
            val raw = httpFetchBytesNative(urlStr, timeoutMs = 25000, maxBytes = 8 * 1024 * 1024)
            if (raw.size < 256) throw IllegalStateException("Archivo descargado demasiado pequeño.")
            var prstBytes = raw
            var fname = suggestedName.replace(Regex("[^A-Za-z0-9._ -]"), "_").trim().ifEmpty { "cloud_preset" }
            if (raw.size >= 2 && raw[0] == 'P'.code.toByte() && raw[1] == 'K'.code.toByte()) {
                var found: ByteArray? = null
                java.util.zip.ZipInputStream(java.io.ByteArrayInputStream(raw)).use { zis ->
                    var e = zis.nextEntry
                    while (e != null) {
                        if (!e.isDirectory && e.name.lowercase(Locale.ROOT).endsWith(".prst") && !e.name.startsWith("__MACOSX")) {
                            found = zis.readBytes()
                            val inner = e.name.replace('\\', '/').substringAfterLast('/')
                            fname = inner.replace(Regex("[^A-Za-z0-9._ -]"), "_").trim().ifEmpty { fname }
                            break
                        }
                        zis.closeEntry()
                        e = zis.nextEntry
                    }
                }
                prstBytes = found ?: throw IllegalStateException("El archivo ZIP no contiene ningún preset .prst de GP-200.")
            }
            val head = String(prstBytes.copyOfRange(0, minOf(32, prstBytes.size)), Charsets.ISO_8859_1)
            if (!head.contains("TSRP")) {
                throw IllegalStateException("El archivo descargado no parece un preset .prst válido de Valeton GP-200.")
            }
            if (!fname.lowercase(Locale.ROOT).endsWith(".prst")) fname += ".prst"
            return JSONObject().apply {
                put("ok", true)
                put("filename", fname)
                put("base64", Base64.encodeToString(prstBytes, Base64.NO_WRAP))
            }
        }

        @JavascriptInterface
        fun httpRequest(reqId: Int, urlStr: String, method: String, pin: String, bodyJson: String) {
            ioPool.execute {
                var conn: HttpURLConnection? = null
                try {
                    val isSlowOp = urlStr.contains("/upload") || urlStr.contains("/backup") ||
                        urlStr.contains("/organize") || urlStr.contains("/undo") ||
                        urlStr.contains("/drum/bank") || urlStr.contains("/rename") ||
                        urlStr.contains("/save") || urlStr.contains("/firmware")
                    conn = (URL(urlStr).openConnection() as HttpURLConnection).apply {
                        requestMethod = method
                        connectTimeout = 6000
                        readTimeout = if (isSlowOp) 45000 else 18000
                        setRequestProperty("Content-Type", "application/json")
                        if (pin.isNotBlank()) setRequestProperty("X-GP200-Pin", pin)
                        if (method == "POST") {
                            doOutput = true
                            val payload = if (bodyJson.isNotBlank()) bodyJson else "{}"
                            outputStream.use { it.write(payload.toByteArray(Charsets.UTF_8)) }
                        }
                    }
                    val code = conn.responseCode
                    val stream = if (code in 200..299) conn.inputStream else conn.errorStream
                    val text = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() } ?: "{}"
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, $code, ${JSONObject.quote(text)});")
                } catch (e: Exception) {
                    val err = JSONObject().put("error", e.message ?: "PC inalcanzable").toString()
                    evalJs("window.__onNativeResponse && window.__onNativeResponse($reqId, 503, ${JSONObject.quote(err)});")
                } finally {
                    conn?.disconnect()
                }
            }
        }
    }
}
