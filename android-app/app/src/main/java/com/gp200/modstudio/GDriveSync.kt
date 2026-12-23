package com.gp200.modstudio

import android.accounts.Account
import android.app.Activity
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.util.Base64
import com.google.android.gms.auth.GoogleAuthUtil
import com.google.android.gms.auth.UserRecoverableAuthException
import com.google.android.gms.auth.api.signin.GoogleSignIn
import com.google.android.gms.auth.api.signin.GoogleSignInClient
import com.google.android.gms.auth.api.signin.GoogleSignInOptions
import com.google.android.gms.common.ConnectionResult
import com.google.android.gms.common.GoogleApiAvailability
import com.google.android.gms.common.api.ApiException
import com.google.android.gms.common.api.Scope
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.security.MessageDigest
import java.security.SecureRandom
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone

/**
 * Native Android Google Drive Personal Rig Vault Sync.
 * Reuses the exact same Google Cloud / Firebase project (`live-stage-e29de`) and native
 * floating Google Account Picker as Live Stage (`play-services-auth`), requesting ONLY
 * the non-sensitive `drive.file` scope with automatic silent token refresh via GoogleAuthUtil.
 */
@Suppress("DEPRECATION")
class GDriveSync(private val ctx: Context) {

    companion object {
        const val REQ_SIGN_IN = 205
        const val REQ_CONSENT = 206
        const val WEB_CLIENT_ID = "715680114318-lrds75m04nknqvcr0gg0cfqipsc4lcdt.apps.googleusercontent.com"
        const val REDIRECT_URI = "com.gp200.modstudio:/oauth2redirect"
        private const val PREFS_NAME = "gp200_gdrive_sync_v1"
        private const val DRIVE_SCOPE = "https://www.googleapis.com/auth/drive.file"
        private const val AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
        private const val TOKEN_URL = "https://oauth2.googleapis.com/token"
        private const val REVOKE_URL = "https://oauth2.googleapis.com/revoke"
        private const val USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
        private const val DRIVE_FILES_URL = "https://www.googleapis.com/drive/v3/files"
        private const val DRIVE_UPLOAD_URL = "https://www.googleapis.com/upload/drive/v3/files"
        private const val SCOPES = "$DRIVE_SCOPE openid email profile"
        private const val FOLDER_NAME = "Live Studio GP-200"
        private const val RIG_FILENAME = "LiveStudio_GP200_Rig_Vault.zip"
        private const val META_FILENAME = "LiveStudio_GP200_Meta.json"
    }

    private val prefs = ctx.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
    private val lock = Any()
    private var pendingState: String? = null
    private var pendingVerifier: String? = null
    private var pendingAtMs: Long = 0L

    private fun b64Url(bytes: ByteArray): String =
        Base64.encodeToString(bytes, Base64.URL_SAFE or Base64.NO_PADDING or Base64.NO_WRAP)

    private fun urlEnc(s: String): String = URLEncoder.encode(s, "UTF-8")

    private fun nowIso(): String {
        val df = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US)
        df.timeZone = TimeZone.getTimeZone("UTC")
        return df.format(Date())
    }

    private fun customClientId(): String = prefs.getString("clientId", "")?.trim().orEmpty()
    private fun customClientSecret(): String = prefs.getString("clientSecret", "")?.trim().orEmpty()

    private fun buildNativeClient(): GoogleSignInClient {
        val gso = GoogleSignInOptions.Builder(GoogleSignInOptions.DEFAULT_SIGN_IN)
            .requestEmail()
            .requestScopes(Scope(DRIVE_SCOPE))
            .build()
        return GoogleSignIn.getClient(ctx, gso)
    }

    fun launchNativeSignIn(activity: Activity) {
        val avail = GoogleApiAvailability.getInstance().isGooglePlayServicesAvailable(activity)
        if (avail != ConnectionResult.SUCCESS) {
            throw IllegalStateException("Google Play Services no está disponible (código $avail).")
        }
        val client = buildNativeClient()
        val launch = {
            activity.startActivityForResult(client.signInIntent, REQ_SIGN_IN)
        }
        try {
            client.signOut().addOnCompleteListener(activity) { launch() }
        } catch (_: Throwable) {
            launch()
        }
    }

    fun handleNativeSignInResult(activity: Activity, resultCode: Int, data: Intent?): JSONObject {
        if (data == null) {
            val msg = if (resultCode == Activity.RESULT_CANCELED) "Inicio de sesión cancelado" else "Google no devolvió datos de sesión"
            return JSONObject().put("ok", false).put("error", msg)
        }
        return try {
            val task = GoogleSignIn.getSignedInAccountFromIntent(data)
            val acct = task.getResult(ApiException::class.java)
            val email = acct?.email.orEmpty()
            val name = acct?.displayName.orEmpty()
            val androidAcct = acct?.account ?: (if (email.isNotEmpty()) Account(email, "com.google") else null)
            if (androidAcct == null) {
                return JSONObject().put("ok", false).put("error", "No se pudo leer la cuenta de Google seleccionada.")
            }
            // Fetch initial Drive OAuth token silently (or trigger consent prompt if needed)
            val token = try {
                GoogleAuthUtil.getToken(ctx, androidAcct, "oauth2:$DRIVE_SCOPE")
            } catch (e: UserRecoverableAuthException) {
                e.intent?.let { consentIntent ->
                    activity.runOnUiThread {
                        try { activity.startActivityForResult(consentIntent, REQ_CONSENT) } catch (_: Throwable) {}
                    }
                }
                prefs.edit().putString("email", email).putString("name", name).putString("authMode", "native").apply()
                return JSONObject().put("ok", true).put("pendingConsent", true).put("email", email)
            }
            prefs.edit()
                .putString("authMode", "native")
                .putString("email", email)
                .putString("name", name)
                .putString("accessToken", token)
                .putLong("expiresAt", System.currentTimeMillis() + 50 * 60_000L)
                .apply()
            JSONObject().put("ok", true).put("email", email).put("name", name).put("status", status())
        } catch (e: ApiException) {
            val msg = when (e.statusCode) {
                12501 -> "Inicio de sesión cancelado"
                10 -> "Error 10 (SHA-1): Registrá la app Android com.gp200.modstudio con tu huella SHA-1 en Firebase Console (live-stage-e29de)."
                12500 -> "Error 12500: Verificá la pantalla de consentimiento OAuth en Google Cloud (live-stage-e29de)."
                7 -> "Sin conexión a internet para verificar tu cuenta de Google."
                else -> "Error Google Sign-In (código ${e.statusCode}): ${e.message ?: ""}".trim()
            }
            JSONObject().put("ok", false).put("error", msg)
        } catch (t: Throwable) {
            JSONObject().put("ok", false).put("error", t.message ?: "Error iniciando sesión con Google")
        }
    }

    fun handleConsentResult(resultCode: Int): JSONObject {
        if (resultCode != Activity.RESULT_OK) {
            return JSONObject().put("ok", false).put("error", "Permiso de Google Drive cancelado.")
        }
        val email = prefs.getString("email", "").orEmpty()
        if (email.isEmpty()) return JSONObject().put("ok", false).put("error", "Cuenta de Google no encontrada.")
        return try {
            val token = GoogleAuthUtil.getToken(ctx, Account(email, "com.google"), "oauth2:$DRIVE_SCOPE")
            prefs.edit()
                .putString("authMode", "native")
                .putString("accessToken", token)
                .putLong("expiresAt", System.currentTimeMillis() + 50 * 60_000L)
                .apply()
            JSONObject().put("ok", true).put("email", email).put("status", status())
        } catch (e: Exception) {
            JSONObject().put("ok", false).put("error", e.message ?: "Error obteniendo token de Drive")
        }
    }

    fun saveConfig(cid: String, csec: String = ""): JSONObject {
        synchronized(lock) {
            prefs.edit()
                .putString("clientId", cid.trim())
                .putString("clientSecret", csec.trim())
                .apply()
        }
        return status()
    }

    fun status(): JSONObject {
        val cid = customClientId()
        val authMode = prefs.getString("authMode", "native") ?: "native"
        val email = prefs.getString("email", "") ?: ""
        val refresh = prefs.getString("refreshToken", "") ?: ""
        val access = prefs.getString("accessToken", "") ?: ""
        val expiresAt = prefs.getLong("expiresAt", 0L)
        val hasNativeAcct = authMode == "native" && email.isNotEmpty()
        val connected = hasNativeAcct || refresh.isNotEmpty() || (access.isNotEmpty() && expiresAt > System.currentTimeMillis())
        val remoteStr = prefs.getString("remoteCache", null)
        val remoteObj = try { if (!remoteStr.isNullOrBlank()) JSONObject(remoteStr) else null } catch (_: Exception) { null }
        val hint = if (cid.length > 30) "${cid.take(14)}…${cid.takeLast(12)}" else cid
        return JSONObject().apply {
            put("ok", true)
            put("configured", true)
            put("hasCustomClient", cid.isNotEmpty())
            put("authMode", if (cid.isNotEmpty()) "oauth_pkce" else "native")
            put("clientIdHint", hint)
            put("redirectUri", REDIRECT_URI)
            put("connected", connected)
            put("email", email)
            put("name", prefs.getString("name", "") ?: "")
            put("lastPushAt", prefs.getString("lastPushAt", "") ?: "")
            put("lastPullAt", prefs.getString("lastPullAt", "") ?: "")
            if (remoteObj != null) put("remote", remoteObj) else put("remote", JSONObject.NULL)
        }
    }

    fun buildAuthUrl(): String {
        val cid = customClientId()
        if (cid.isEmpty()) throw IllegalStateException("Sin Client ID personalizado.")
        val rng = SecureRandom()
        val vBytes = ByteArray(32).also { rng.nextBytes(it) }
        val sBytes = ByteArray(16).also { rng.nextBytes(it) }
        val verifier = b64Url(vBytes)
        val challenge = b64Url(MessageDigest.getInstance("SHA-256").digest(verifier.toByteArray(Charsets.US_ASCII)))
        val state = b64Url(sBytes)
        synchronized(lock) {
            pendingState = state
            pendingVerifier = verifier
            pendingAtMs = System.currentTimeMillis()
        }
        return "$AUTH_URL?client_id=${urlEnc(cid)}" +
            "&redirect_uri=${urlEnc(REDIRECT_URI)}" +
            "&response_type=code" +
            "&scope=${urlEnc(SCOPES)}" +
            "&access_type=offline" +
            "&prompt=consent" +
            "&code_challenge=${urlEnc(challenge)}" +
            "&code_challenge_method=S256" +
            "&state=${urlEnc(state)}"
    }

    fun handleRedirectUri(uri: Uri): JSONObject {
        val err = uri.getQueryParameter("error")
        if (!err.isNullOrBlank()) return JSONObject().put("ok", false).put("error", "Autorización cancelada ($err).")
        val code = uri.getQueryParameter("code")?.trim().orEmpty()
        val state = uri.getQueryParameter("state")?.trim().orEmpty()
        val verifier: String
        synchronized(lock) {
            if (code.isEmpty() || state.isEmpty() || state != pendingState || (System.currentTimeMillis() - pendingAtMs) > 600_000L) {
                return JSONObject().put("ok", false).put("error", "Sesión OAuth vencida o inválida.")
            }
            verifier = pendingVerifier ?: ""
            pendingState = null
            pendingVerifier = null
        }
        val cid = customClientId()
        val csec = customClientSecret()
        val form = StringBuilder()
            .append("client_id=").append(urlEnc(cid))
            .append("&code=").append(urlEnc(code))
            .append("&code_verifier=").append(urlEnc(verifier))
            .append("&grant_type=authorization_code")
            .append("&redirect_uri=").append(urlEnc(REDIRECT_URI))
        if (csec.isNotEmpty()) form.append("&client_secret=").append(urlEnc(csec))

        val (_, bodyBytes, _) = httpRaw(
            TOKEN_URL, "POST", mapOf("Content-Type" to "application/x-www-form-urlencoded"),
            form.toString().toByteArray(Charsets.UTF_8), 25_000
        )
        val tok = JSONObject(String(bodyBytes, Charsets.UTF_8))
        val access = tok.optString("access_token", "")
        if (access.isEmpty()) throw IllegalStateException("Google no devolvió access_token.")
        val expiresIn = tok.optLong("expires_in", 3600L).coerceAtLeast(60L)
        val refresh = tok.optString("refresh_token", "").ifEmpty { prefs.getString("refreshToken", "") ?: "" }
        var email = ""
        var name = ""
        try {
            val (_, uBytes, _) = httpRaw(USERINFO_URL, "GET", mapOf("Authorization" to "Bearer $access"), null, 12_000)
            val ui = JSONObject(String(uBytes, Charsets.UTF_8))
            email = ui.optString("email", "")
            name = ui.optString("name", "")
        } catch (_: Exception) {}
        prefs.edit()
            .putString("authMode", "oauth_pkce")
            .putString("accessToken", access)
            .putString("refreshToken", refresh)
            .putLong("expiresAt", System.currentTimeMillis() + (expiresIn - 60L) * 1000L)
            .apply {
                if (email.isNotEmpty()) putString("email", email)
                if (name.isNotEmpty()) putString("name", name)
            }
            .apply()
        return JSONObject().put("ok", true).put("email", email).put("status", status())
    }

    private fun validAccessToken(): String {
        val authMode = prefs.getString("authMode", "native") ?: "native"
        val email = prefs.getString("email", "") ?: ""
        if (authMode == "native" && email.isNotEmpty()) {
            // Play Services caches and auto-refreshes silently!
            val tok = GoogleAuthUtil.getToken(ctx, Account(email, "com.google"), "oauth2:$DRIVE_SCOPE")
            prefs.edit()
                .putString("accessToken", tok)
                .putLong("expiresAt", System.currentTimeMillis() + 50 * 60_000L)
                .apply()
            return tok
        }
        val access = prefs.getString("accessToken", "") ?: ""
        val exp = prefs.getLong("expiresAt", 0L)
        if (access.isNotEmpty() && exp > System.currentTimeMillis() + 30_000L) return access
        val refresh = prefs.getString("refreshToken", "") ?: ""
        val cid = customClientId()
        if (refresh.isEmpty() || cid.isEmpty()) {
            throw IllegalStateException("No estás conectado a Google Drive. Conectá tu cuenta primero.")
        }
        val csec = customClientSecret()
        val form = StringBuilder()
            .append("client_id=").append(urlEnc(cid))
            .append("&refresh_token=").append(urlEnc(refresh))
            .append("&grant_type=refresh_token")
        if (csec.isNotEmpty()) form.append("&client_secret=").append(urlEnc(csec))
        val (_, bytes, _) = httpRaw(
            TOKEN_URL, "POST", mapOf("Content-Type" to "application/x-www-form-urlencoded"),
            form.toString().toByteArray(Charsets.UTF_8), 20_000
        )
        val tok = JSONObject(String(bytes, Charsets.UTF_8))
        val newAccess = tok.optString("access_token", "")
        if (newAccess.isEmpty()) throw IllegalStateException("No se pudo renovar el token de Google Drive.")
        val expiresIn = tok.optLong("expires_in", 3600L).coerceAtLeast(60L)
        prefs.edit()
            .putString("accessToken", newAccess)
            .putLong("expiresAt", System.currentTimeMillis() + (expiresIn - 60L) * 1000L)
            .apply()
        return newAccess
    }

    private fun httpRaw(
        urlStr: String,
        method: String,
        headers: Map<String, String>,
        body: ByteArray?,
        timeoutMs: Int
    ): Triple<Int, ByteArray, Map<String, String>> {
        val conn = (URL(urlStr).openConnection() as HttpURLConnection).apply {
            requestMethod = method
            connectTimeout = timeoutMs
            readTimeout = timeoutMs
            doInput = true
            headers.forEach { (k, v) -> setRequestProperty(k, v) }
            if (body != null) {
                doOutput = true
                setFixedLengthStreamingMode(body.size)
            }
        }
        try {
            if (body != null) conn.outputStream.use { it.write(body) }
            val code = conn.responseCode
            val stream = if (code in 200..399) conn.inputStream else conn.errorStream
            val bytes = stream?.use { input ->
                val bos = ByteArrayOutputStream()
                val buf = ByteArray(16384)
                var n: Int
                while (input.read(buf).also { n = it } > 0) bos.write(buf, 0, n)
                bos.toByteArray()
            } ?: ByteArray(0)
            if (code !in 200..399) {
                val msg = String(bytes, Charsets.UTF_8)
                val parsed = try {
                    val j = JSONObject(msg)
                    j.optString("error_description").ifEmpty {
                        j.optJSONObject("error")?.optString("message").orEmpty().ifEmpty { msg }
                    }
                } catch (_: Exception) { msg }
                throw IllegalStateException("Google Drive HTTP $code: $parsed")
            }
            val outHdrs = HashMap<String, String>()
            conn.headerFields?.forEach { (k, vals) ->
                if (k != null && !vals.isNullOrEmpty()) outHdrs[k.lowercase(Locale.US)] = vals[0]
            }
            return Triple(code, bytes, outHdrs)
        } finally {
            conn.disconnect()
        }
    }

    private fun ensureFolder(token: String): String {
        val q = "mimeType='application/vnd.google-apps.folder' and name='$FOLDER_NAME' and trashed=false"
        val url = "$DRIVE_FILES_URL?q=${urlEnc(q)}&fields=${urlEnc("files(id,name)")}&spaces=drive"
        val (_, bytes, _) = httpRaw(url, "GET", mapOf("Authorization" to "Bearer $token"), null, 20_000)
        val files = JSONObject(String(bytes, Charsets.UTF_8)).optJSONArray("files")
        if (files != null && files.length() > 0) return files.getJSONObject(0).getString("id")
        val meta = JSONObject().put("name", FOLDER_NAME).put("mimeType", "application/vnd.google-apps.folder")
        val (_, cBytes, _) = httpRaw(
            "$DRIVE_FILES_URL?fields=id", "POST",
            mapOf("Authorization" to "Bearer $token", "Content-Type" to "application/json; charset=UTF-8"),
            meta.toString().toByteArray(Charsets.UTF_8), 20_000
        )
        return JSONObject(String(cBytes, Charsets.UTF_8)).getString("id")
    }

    private fun findFileInFolder(token: String, folderId: String, name: String): JSONObject? {
        val q = "'$folderId' in parents and name='$name' and trashed=false"
        val url = "$DRIVE_FILES_URL?q=${urlEnc(q)}&fields=${urlEnc("files(id,name,size,modifiedTime)")}&spaces=drive"
        val (_, bytes, _) = httpRaw(url, "GET", mapOf("Authorization" to "Bearer $token"), null, 20_000)
        val files = JSONObject(String(bytes, Charsets.UTF_8)).optJSONArray("files")
        return if (files != null && files.length() > 0) files.getJSONObject(0) else null
    }

    private fun uploadResumable(token: String, folderId: String, name: String, mime: String, data: ByteArray, existingId: String?): JSONObject {
        val initUrl: String
        val method: String
        val meta = JSONObject().put("name", name)
        if (!existingId.isNullOrBlank()) {
            initUrl = "$DRIVE_UPLOAD_URL/${urlEnc(existingId)}?uploadType=resumable&fields=id,name,size,modifiedTime"
            method = "PATCH"
        } else {
            initUrl = "$DRIVE_UPLOAD_URL?uploadType=resumable&fields=id,name,size,modifiedTime"
            method = "POST"
            meta.put("parents", JSONArray().put(folderId))
        }
        val (_, _, hdrs) = httpRaw(
            initUrl, method,
            mapOf(
                "Authorization" to "Bearer $token",
                "Content-Type" to "application/json; charset=UTF-8",
                "X-Upload-Content-Type" to mime,
                "X-Upload-Content-Length" to data.size.toString()
            ),
            meta.toString().toByteArray(Charsets.UTF_8), 25_000
        )
        val loc = hdrs["location"] ?: throw IllegalStateException("Google Drive no devolvió URL de subida.")
        val (_, upBytes, _) = httpRaw(loc, "PUT", mapOf("Content-Type" to mime), data, 180_000)
        return try { JSONObject(String(upBytes, Charsets.UTF_8)) } catch (_: Exception) { JSONObject() }
    }

    fun refreshRemote(): JSONObject {
        val token = validAccessToken()
        val folderId = ensureFolder(token)
        val rigFile = findFileInFolder(token, folderId, RIG_FILENAME)
        val metaFile = findFileInFolder(token, folderId, META_FILENAME)
        var metaObj: JSONObject? = null
        if (metaFile != null && metaFile.optString("id").isNotEmpty()) {
            try {
                val dl = "$DRIVE_FILES_URL/${urlEnc(metaFile.getString("id"))}?alt=media"
                val (_, mBytes, _) = httpRaw(dl, "GET", mapOf("Authorization" to "Bearer $token"), null, 15_000)
                metaObj = JSONObject(String(mBytes, Charsets.UTF_8))
            } catch (_: Exception) {}
        }
        val remote = JSONObject().apply {
            put("exists", rigFile != null)
            put("fileId", rigFile?.optString("id") ?: JSONObject.NULL)
            put("name", rigFile?.optString("name", RIG_FILENAME) ?: RIG_FILENAME)
            put("size", rigFile?.optLong("size", 0L) ?: 0L)
            put("modifiedTime", rigFile?.optString("modifiedTime") ?: JSONObject.NULL)
            put("meta", metaObj ?: JSONObject.NULL)
        }
        prefs.edit().putString("remoteCache", remote.toString()).apply()
        return JSONObject().put("ok", true).put("remote", remote).put("status", status())
    }

    fun pushRig(zipBytes: ByteArray, counts: JSONObject): JSONObject {
        val token = validAccessToken()
        val folderId = ensureFolder(token)
        val existing = findFileInFolder(token, folderId, RIG_FILENAME)
        val uploaded = uploadResumable(token, folderId, RIG_FILENAME, "application/zip", zipBytes, existing?.optString("id"))
        val now = nowIso()
        val metaPayload = JSONObject().apply {
            put("format", "live-studio-rig-v1")
            put("updatedAt", now)
            put("sourceDevice", "Android (${Build.MODEL ?: "Phone"})")
            put("size", zipBytes.size)
            put("counts", counts)
        }
        val existingMeta = findFileInFolder(token, folderId, META_FILENAME)
        uploadResumable(token, folderId, META_FILENAME, "application/json", metaPayload.toString(2).toByteArray(Charsets.UTF_8), existingMeta?.optString("id"))
        val remote = JSONObject().apply {
            put("exists", true)
            put("fileId", uploaded.optString("id"))
            put("name", RIG_FILENAME)
            put("size", zipBytes.size)
            put("modifiedTime", uploaded.optString("modifiedTime", now))
            put("meta", metaPayload)
        }
        prefs.edit()
            .putString("lastPushAt", now)
            .putString("remoteCache", remote.toString())
            .apply()
        return JSONObject().put("ok", true).put("size", zipBytes.size).put("counts", counts).put("status", status())
    }

    fun pullRigBytes(): ByteArray {
        val token = validAccessToken()
        val folderId = ensureFolder(token)
        val rigFile = findFileInFolder(token, folderId, RIG_FILENAME)
            ?: throw IllegalStateException("No hay ningún Rig guardado todavía en tu Google Drive (carpeta 'Live Studio GP-200').")
        val dl = "$DRIVE_FILES_URL/${urlEnc(rigFile.getString("id"))}?alt=media"
        val (_, bytes, _) = httpRaw(dl, "GET", mapOf("Authorization" to "Bearer $token"), null, 180_000)
        prefs.edit().putString("lastPullAt", nowIso()).apply()
        return bytes
    }

    fun disconnect(): JSONObject {
        val rev = prefs.getString("refreshToken", "")?.ifEmpty { prefs.getString("accessToken", "") ?: "" } ?: ""
        try { buildNativeClient().signOut() } catch (_: Throwable) {}
        prefs.edit()
            .remove("accessToken")
            .remove("refreshToken")
            .remove("expiresAt")
            .remove("email")
            .remove("name")
            .remove("remoteCache")
            .apply()
        if (rev.isNotEmpty()) {
            try {
                httpRaw("$REVOKE_URL?token=${urlEnc(rev)}", "POST", mapOf("Content-Type" to "application/x-www-form-urlencoded"), ByteArray(0), 8_000)
            } catch (_: Exception) {}
        }
        return status()
    }
}
