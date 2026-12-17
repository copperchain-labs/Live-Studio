<p align="center">
  <img src="web/icon.svg" alt="Live Studio" width="88" height="88" />
</p>

<h1 align="center">Live Studio</h1>

<p align="center">
  <strong>Editor profesional de escritorio (Windows y Linux) + App Android nativa para la pedalera Valeton GP-200.</strong><br/>
  Compatible con <strong>Firmware Original (Stock)</strong> y mods comunitarios <strong>Goaltoday MX42 / MX43</strong>, <strong>GP Forge</strong> y <strong>GP-Snap</strong> (NAM A2 Lite, Dual Chain, Escenas y Drum Live).
</p>

<p align="center">
  <a href="#descargas--última-release-y-último-build-dev">
    <img src="https://img.shields.io/badge/Descargar-Estable_%C2%B7_DEV-D71921?style=for-the-badge&logo=githubpages&logoColor=white" alt="Descargar Live Studio" />
  </a>
  <a href="https://github.com/copperchain-labs/Live-Studio/releases/latest">
    <img src="https://img.shields.io/badge/Release-v1.9.0-10b981?style=for-the-badge" alt="Release v1.9.0" />
  </a>
  <a href="https://copperchain-labs.github.io/downloads/Live-Studio-Android-dev.apk">
    <img src="https://img.shields.io/badge/DEV-build_75-f59e0b?style=for-the-badge" alt="Build DEV 75" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Licencia-GPL--3.0-2563eb?style=for-the-badge" alt="Licencia GNU GPL v3.0" />
  </a>
  <img src="https://img.shields.io/badge/Plataformas-Windows_%C2%B7_Linux_%C2%B7_Android-0ea5e9?style=for-the-badge" alt="Windows · Linux · Android" />
</p>

> [!WARNING]
> **Proyecto experimental en desarrollo activo:** Live Studio evoluciona de forma continua y puede presentar cambios entre builds. Se recomienda hacer un **backup completo de tus presets** antes de realizar cambios importantes o pruebas de firmware.

---

## Capturas de pantalla

### Escritorio (Windows & Linux)
![Live Studio PC — Editor Modo Oscuro](docs/screenshots/live-studio-pc.jpg)
![Live Studio PC — Editor Modo Claro](docs/screenshots/live-studio-pc-vintage.jpg)

<details>
<summary><strong>Ver más capturas de escritorio (Global EQ Pro-Q, NAM & TONE3000, Librería y Flasher de Firmware)</strong></summary>
<br/>

![Global EQ Pro-Q — Modo Oscuro](docs/screenshots/pc-eq-dark.jpg)
![Global EQ Pro-Q — Modo Claro](docs/screenshots/pc-eq-light.jpg)
![NAM & TONE3000 — Modo Oscuro](docs/screenshots/pc-nam-dark.jpg)
![Librería de Presets — Modo Oscuro](docs/screenshots/pc-library-dark.jpg)
![Actualizador Nativo de Firmware — Modo Oscuro](docs/screenshots/pc-firmware-dark.jpg)

</details>

### Android (USB-C OTG, Wi-Fi / Hotspot y Modo Offline)
<p align="center">
  <img src="docs/screenshots/live-studio-android.jpg" alt="Live Studio Android — Editor Modo Oscuro" width="230" />
  <img src="docs/screenshots/android-amp-dark.jpg" alt="Live Studio Android — Panel 3D de Amplificador" width="230" />
  <img src="docs/screenshots/android-eq-landscape-dark.jpg" alt="Live Studio Android — Global EQ Horizontal" width="230" />
</p>

<details>
<summary><strong>Ver más capturas de Android (Modo Claro, NAM, User IR, TONE3000, Footswitches y Drum Live 1/16)</strong></summary>
<br/>
<p align="center">
  <img src="docs/screenshots/live-studio-android-light.jpg" alt="Android Modo Claro" width="210" />
  <img src="docs/screenshots/android-eq-landscape-light.jpg" alt="Global EQ Horizontal Claro" width="210" />
  <img src="docs/screenshots/android-nam-dark.jpg" alt="Android NAM Slots" width="210" />
  <img src="docs/screenshots/android-ir-dark.jpg" alt="Android User IR Cabs" width="210" />
  <img src="docs/screenshots/android-tone3000-light.jpg" alt="Android TONE3000" width="210" />
  <img src="docs/screenshots/android-fs-dark.jpg" alt="Android Footswitches FS1-FS8" width="210" />
  <img src="docs/screenshots/android-drum-dark.jpg" alt="Android Drum Live 1/16" width="210" />
</p>
</details>

---

## Qué ofrece Live Studio

### Cuatro modos de trabajo
1. **PC directo por USB (Plug & Play)**: detecta la Valeton GP-200 por USB-MIDI en Windows y Linux sin instalar drivers extra.
2. **Android ↔ GP-200 por cable USB-C OTG (sin PC)**: edición en vivo de presets, bloques, perillas, Global EQ, Footswitches, Escenas, Bancos y Ritmos desde el teléfono.
3. **Android ↔ PC por Wi-Fi o Hotspot**: descubrimiento automático en red local y sincronización en vivo con keep-alive en segundo plano.
4. **Modo Offline Studio**: creá, editá y compartí archivos `.prst` reales de 1224 bytes sin tener la pedalera conectada.

### Funciones principales
- **Editor en tiempo real & Cadena Dual Chain**: 11 bloques con más de **360 modelos** y **skins 3D**, perillas **Hardware / Clásico**, carriles paralelos `RUTA A / B` (Pan, Blend y CHAIN + FX Loop), historial **Deshacer / Rehacer**, **Comparador A/B** y **Modo Escenario** en Android con afinador real por MIDI CC 58.
- **Organizador Drag & Drop (Presets, Bancos y Escenas)**: reordená presets (`01-A`–`64-D`), bancos completos de 4 slots y Escenas (`A · B · C · D`) con respaldo automático previo y **Deshacer** en 1 clic.
- **Global EQ Pro-Q de 4 Bandas + Control Global**: curvas logarítmicas RBJ Biquad con visor horizontal a pantalla completa en Android, Footswitches `FS1–FS8`, Looper/Afinador/EXP1/CTRL vía MIDI CC y **Drum Live 1/16** con guardado en Flash.
- **TONE3000, NAM, Snaptone e IRs**: buscador integrado con filtro **NAM A2 Lite**, importación directa a carpetas designadas (`offline-presets`, `scenes`, `nam-library`, `ir-library`, `snaptone-library`) desde WhatsApp/Telegram/Archivos en Android o Drag & Drop en PC.
- **Actualizador Nativo de Firmware & Backups**: flasheo de **Goaltoday MX42/MX43**, **GP Forge**, **GP-Snap**, **Stock V1.8.2** o `.bin` local con validación `FRMW` + SHA-256, y backups completos de los 256 presets + Escenas en `.zip`.

### Compatibilidad: Firmware Stock vs Mods Comunitarios

| Función | Firmware Stock | Goaltoday MX42 / MX43 |
|---|:---:|:---:|
| Edición en vivo de los 11 bloques, +360 modelos, Skins 3D y Modo Oscuro/Claro | Sí | Sí |
| Modo Offline Studio, archivos `.prst`, Nube y Backups completos | Sí | Sí |
| Organizador Drag & Drop de Presets y Bancos (`01–64`) | Sí | Sí |
| Control Android por Wi-Fi / Hotspot y cable USB-C OTG | Sí | Sí |
| Global Settings, Global EQ Pro-Q (vertical/horizontal), Footswitches, IRs y Flasher | Sí | Sí |
| Escenas (`BASE / A / B / C / D`), `.gpscene` y reordenamiento de Escenas | — | Sí |
| Capturas **NAM A2 Lite** (32 slots), **Dual Chain v0.8+** y **Drum Live 1/16** | — | Sí |

---

## Guía rápida de instalación y atajos

- **Windows 10 / 11:** descargá y ejecutá **`Live-Studio-Windows-Setup.exe`** (instalador 100% autocontenido, sin Python ni drivers extra).
- **Linux (Arch / Ubuntu / Fedora):** instalá en una línea (agrega ícono de menú y comando `live-studio`; usá `--uninstall` para quitarlo):
  ```bash
  curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh | bash
  ```
- **Android:** descargá e instalá **`Live-Studio-Android.apk`** (Wi-Fi, USB-C OTG y Offline incluidos).

<details>
<summary><strong>Atajos útiles en PC y ejecución desde el código fuente</strong></summary>
<br/>

**Atajos en escritorio:**
- `Espacio`: Tap Tempo en vivo.
- `Ctrl + K`: Buscador rápido de presets (`01-A`–`64-D`), bloques o modelos.
- `Ctrl + Z` / `Ctrl + Y`: Deshacer / Rehacer cambios de tono.
- `Ctrl + S`: Guardar preset en GP-200 o biblioteca Offline.
- **Doble clic** en cualquier perilla: volver al valor por defecto · **Rueda del mouse**: ajuste fino.

**Ejecutar desde código fuente:**
```bash
git clone https://github.com/copperchain-labs/Live-Studio.git
cd Live-Studio
./launch.sh          # Linux (Python 3)
launch_windows.bat   # Windows
./build_android_apk.sh  # Compilar APK Android (JDK 17 + Android SDK + Gradle 8.10+)
```

</details>

---

## Historial de cambios

### v1.9.0 · build 75 *(canal `dev`)*
- **Organizador Drag & Drop puro (PC y Android)**: reorganizá presets, bancos enteros (4 slots) y **Escenas (`A · B · C · D`)** en `Librería` con reordenamiento optimista en 0 ms, vista `Todos (01–64)`, drag táctil a 120fps (`requestAnimationFrame`) en Android, respaldo automático previo en `backups/organizer/`, soporte MX42 + GP-Snap, botón **↶ Deshacer** y `user-select: none` global.
- **Modo Escenario Android a 60fps**: activaciones `ON / OFF` de alto contraste sin reconstruir el DOM, ciclo inteligente `Escena A–D → BASE → MODO PRESET → MODO ESCENAS`, y botón **Afinador** conectado al afinador real de la GP-200 por **MIDI CC 58**.
- **Importación directa universal y Wi-Fi persistente**: abrir o compartir `.prst`, `.gpscene`, `.nam`, `.wav`/`.ir` y **Snaptone (`.clo`/`.snt`)** desde WhatsApp/Telegram/Archivos o Drag & Drop en PC los guarda directo en su carpeta/librería designada; nuevo `WifiKeepAliveService` (`WifiLock` + heartbeat + reconexión al volver); instalador OTA nativo con **`PackageInstaller.Session`** y botón persistente **"Instalar ahora"**.
- **Productividad & Flasher**: aviso de actualización en PC, respaldo automático antes de flashear Drum Bank, compartir `.prst` offline + Undo/A-B en Android y flasher USB-MIDI optimizado.

### v1.9.0 · build 70 + Hotfix Windows *(estable)*
- **Hotfix crítico de Windows 64-bit (`WinMM`)**: corregida la corrupción de paquetes SysEx en bytes `0x00` (`MIDIHDR.lpData` como `c_void_p` + `_pack_ = 1` de 112 bytes en `protocol.py` y `flasher.py`), firmas Win64 completas y mensajes claros de error de conexión.
- **Android Dual Chain Studio & CopperChain Labs**: nuevo visor Dual Chain en móvil (carriles paralelos, Pan A/B y mezcla), pantalla de inicio nativa *"Live Studio · by CopperChain Labs"*, mejoras de seguridad (anti-SSRF en redirects, sanitización ZIP, Demo Mode) y firma Release estable.

<details>
<summary><strong>Ver historial de versiones anteriores (v1.9.0 build 64 · v1.8.2 build 40)</strong></summary>
<br/>

#### v1.9.0 (build 64)
- Rediseño **Liquid Glass Studio** (Modo Oscuro y Modo Claro), ícono Dual Chain (Titanio & Ámbar), skins 3D unificadas y perillas Hardware/Clásico 1:1 entre PC y Android.
- **Global EQ Pro-Q de 4 Bandas** con visor horizontal a pantalla completa en Android.
- Transporte Android **USB-C OTG** mejorado (`MidiManager` SysEx + fallback Bulk 64B) con Global Settings, EQ, Footswitches y Ritmos.
- Eliminación segura de presets Offline/Nube, enrutamiento IR desde TONE3000 y endurecimiento de seguridad (`netsec.py`, CORS local, límite 48 MB, escape XSS y limpieza de rutas personales).

#### v1.8.2 (build 40)
- Soporte completo de **Goaltoday Mod v0.8.1**: **Drum Live** (rejilla 1/16), **Drum Length** y **Drum Bank** en Flash con verificación CRC32.
- Parches de estabilidad en PC (Windows Auto-Sync con `midi.is_open`, deadlock `RLock` en backups, Dual Chain move, `pointercancel` en perillas) y Android (USB-OTG `ioLock`, OTA `i18n.js` y limpieza de ciclo de vida Bluetooth/WebView).

</details>

---

## Comunidad, soporte y licencia

- **Reportar errores o sugerir funciones:** [Abrir Issue en GitHub](https://github.com/copperchain-labs/Live-Studio/issues/new/choose) · [Ver Issues activos](https://github.com/copperchain-labs/Live-Studio/issues)
- **Apoyar el proyecto (100% gratuito y Open Source):** [Gumroad (USD)](https://copperchain.gumroad.com/l/Live-Studio) · [Cafecito (ARS)](https://cafecito.app/copperchain)
- **Créditos:** basado en la investigación abierta de la comunidad de **Valeton GP-200**, **Goaltoday MX42/MX43**, **GP-Snap**, **Neural Amp Modeler (NAM)** y **TONE3000**.
- **Licencia:** software libre bajo **[GNU General Public License v3.0 (GPL-3.0)](LICENSE)**. *Proyecto independiente, no afiliado ni respaldado por Valeton / Hotone.*

---

## Descargas · Última Release y Último Build DEV

| Canal | Versión actual | Windows 10/11 (`.exe`) | Android (`.apk`) | Linux |
|---|---|---|---|---|
| **Estable (Recomendada)** | **v1.9.0** *(build 70 + Hotfix WinMM)* | [Live-Studio-Windows-Setup.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup.exe) | [Live-Studio-Android.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android.apk) | `curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh \| bash` |
| **DEV (Experimental)** | **v1.9.0** *(build 75)* | [Live-Studio-Windows-Setup-dev.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup-dev.exe) | [Live-Studio-Android-dev.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android-dev.apk) | `git clone -b dev https://github.com/copperchain-labs/Live-Studio.git` |

- **Última Release en GitHub:** [Live Studio v1.9.0 (Releases)](https://github.com/copperchain-labs/Live-Studio/releases/latest)
- **Portal oficial de descargas:** [copperchain-labs.github.io](https://copperchain-labs.github.io/)
