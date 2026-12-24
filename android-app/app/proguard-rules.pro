# Keep WebView JavaScript bridge & USB-MIDI driver completely intact under R8
-keepattributes *Annotation*,JavascriptInterface
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}
-keep class com.gp200.modstudio.MainActivity$GP200Bridge { *; }
-keep class com.gp200.modstudio.Gp200UsbMidi { *; }
-keep class com.gp200.modstudio.Gp200UsbMidi$* { *; }
-keep class com.gp200.modstudio.GDriveSync { *; }
-keep class com.google.android.gms.auth.** { *; }
-dontwarn android.webkit.**
-dontwarn com.google.android.gms.**
