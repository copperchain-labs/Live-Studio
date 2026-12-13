# Keep WebView JavaScript bridge methods intact while obfuscating the rest of the app
-keepattributes *Annotation*,JavascriptInterface
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}
-dontwarn android.webkit.**
