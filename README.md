<p align="center">
  <img src="web/icon.svg" alt="Live Studio" width="88" height="88" />
</p>

<h1 align="center">Live Studio</h1>

<p align="center">
  <strong>Editor de escritorio (Windows, macOS y Linux) + App Android nativa para la pedalera Valeton GP-200.</strong><br/>
  Compatible con <strong>Firmware Original (Stock)</strong> y los mods comunitarios <strong>Goaltoday (MX42 / MX43)</strong>, <strong>GP Forge</strong>, <strong>GP-Snap (Groove Gurus)</strong>, <strong>tntexplosivesltd</strong> y <strong>dkzT</strong>.
</p>

<p align="center">
  <a href="#descargas--última-release-y-último-build-dev">
    <img src="https://img.shields.io/badge/Descargar-Estable_%C2%B7_DEV-D71921?style=for-the-badge&logo=githubpages&logoColor=white" alt="Descargar Live Studio" />
  </a>
  <a href="https://github.com/copperchain-labs/Live-Studio/releases/latest">
    <img src="https://img.shields.io/badge/Release-v2.0.0-10b981?style=for-the-badge" alt="Release v2.0.0" />
  </a>
  <a href="https://copperchain-labs.github.io/downloads/Live-Studio-Android-dev.apk">
    <img src="https://img.shields.io/badge/DEV-build_93-f59e0b?style=for-the-badge" alt="Build DEV 93" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Licencia-GPL--3.0-2563eb?style=for-the-badge" alt="Licencia GNU GPL v3.0" />
  </a>
  <img src="https://img.shields.io/badge/Plataformas-Windows_%C2%B7_macOS_%C2%B7_Linux_%C2%B7_Android-0ea5e9?style=for-the-badge" alt="Windows · macOS · Linux · Android" />
</p>

> [!WARNING]
> **En desarrollo activo:** Live Studio está en desarrollo activo y podría presentar errores o cambios entre builds. Se recomienda hacer un **backup completo de tus presets** antes de realizar cambios importantes o pruebas de firmware.

---

## Capturas de pantalla

### Escritorio (Windows & Linux)
![Live Studio PC](docs/screenshots/live-studio-pc.jpg)
![Live Studio PC — Alternativa](docs/screenshots/live-studio-pc-vintage.jpg)

<details>
<summary><strong>Ver más capturas de escritorio (Global EQ, NAM & TONE3000, Librería y Actualizador de Firmware)</strong></summary>
<br/>

![Global EQ](docs/screenshots/pc-eq-dark.jpg)
![Global EQ — Alternativa](docs/screenshots/pc-eq-light.jpg)
![NAM & TONE3000](docs/screenshots/pc-nam-dark.jpg)
![Librería de Presets](docs/screenshots/pc-library-dark.jpg)
![Actualizador de Firmware](docs/screenshots/pc-firmware-dark.jpg)

</details>

### Android (USB-C OTG, Wi-Fi / Hotspot y Modo Offline)
<p align="center">
  <img src="docs/screenshots/live-studio-android.jpg" alt="Live Studio Android — Editor" width="230" />
  <img src="docs/screenshots/android-amp-dark.jpg" alt="Live Studio Android — Amplificador" width="230" />
  <img src="docs/screenshots/android-eq-landscape-dark.jpg" alt="Live Studio Android — Global EQ" width="230" />
</p>

<details>
<summary><strong>Ver más capturas de Android (NAM, User IR, TONE3000, Footswitches y Drum Live)</strong></summary>
<br/>
<p align="center">
  <img src="docs/screenshots/live-studio-android-light.jpg" alt="Android Editor" width="210" />
  <img src="docs/screenshots/android-eq-landscape-light.jpg" alt="Global EQ Android" width="210" />
  <img src="docs/screenshots/android-nam-dark.jpg" alt="Android NAM Slots" width="210" />
  <img src="docs/screenshots/android-ir-dark.jpg" alt="Android User IR Cabs" width="210" />
  <img src="docs/screenshots/android-tone3000-light.jpg" alt="Android TONE3000" width="210" />
  <img src="docs/screenshots/android-fs-dark.jpg" alt="Android Footswitches FS1-FS8" width="210" />
  <img src="docs/screenshots/android-drum-dark.jpg" alt="Android Drum Live" width="210" />
</p>
</details>

---

## Qué ofrece Live Studio

### Cuatro modos de trabajo
1. **PC por USB**: conectás la Valeton GP-200 en Windows o Linux y funciona directo, sin instalar drivers extra.
2. **Android por cable USB-C OTG (sin PC)**: editás presets, efectos, Global EQ, Footswitches, Escenas, Bancos y Ritmos directamente desde el celular.
3. **Android conectado a la PC por Wi-Fi o Hotspot**: control inalámbrico en red local que mantiene la conexión activa incluso al pasar a otra app.
4. **Modo Offline**: creá, editá y compartí presets (`.prst`) aunque no tengas la pedalera conectada.

### Funciones principales
- **Edición en tiempo real y cadena doble (Dual Chain)**: control de los 11 bloques de efectos (+360 modelos), rutas paralelas (`A / B` con mezcla, paneo y FX Loop), historial **Deshacer / Rehacer**, **Comparador A/B** y **Modo Escenario** en Android con acceso al afinador de la pedalera.
- **Organizador de Presets, Bancos y Escenas**: reordená presets (`01-A`–`64-D`), bancos completos de 4 slots y Escenas (`A · B · C · D`) arrastrando y soltando, con respaldo automático previo y botón para deshacer.
- **Global EQ, Footswitches y Ritmos**: ecualizador global de 4 bandas, configuración de footswitches (`FS1–FS8`), control de Looper, Afinador y pedal de expresión, y editor **Drum Live** con guardado directo en la pedalera.
- **TONE3000, Conversor NAM nativo, SnapTone e IRs**: buscador integrado de capturas e impulsos, **conversor offline integrado de archivos `.nam` a SnapTone GP-200 (`.clo`, con opción de sumar Cab IR `.wav`) y a NAM A2 Lite** con subida directa a la pedalera desde PC o Android (USB-C OTG / Wi-Fi), e importación directa de `.prst`, `.gpscene`, `.nam`, `.wav`/`.ir` y SnapTone desde WhatsApp, Telegram o tu gestor de archivos.
- **Actualizador de Firmware y Backups**: instalación de firmware original (**Stock V1.8.2**), mods comunitarios (**Goaltoday MX42/MX43**, **GP Forge**, **GP-Snap**) o archivos `.bin` propios con verificación de integridad, además de copias de seguridad completas de los 256 presets y Escenas en `.zip`.

### Firmwares y mods soportados

Live Studio funciona tanto con el firmware oficial de Valeton como con los principales mods comunitarios de la GP-200:

| Función | Stock (Original) | Goaltoday (MX42/MX43) | GP Forge | GP-Snap (Groove Gurus) | Otros mods (`tntexplosivesltd`, `dkzT`) |
|---|:---:|:---:|:---:|:---:|:---:|
| Edición en vivo de los 11 bloques de efectos (+360 modelos) | Sí | Sí | Sí (+80 extra, hasta v12) | Sí | Sí |
| Modo Offline, archivos `.prst`, librería en la nube y Backups | Sí | Sí | Sí | Sí | Sí |
| Organizador de Presets y Bancos (`01–64`) | Sí | Sí | Sí | Sí | Sí |
| Control Android (Wi-Fi / Hotspot y cable USB-C OTG) | Sí | Sí | Sí | Sí | Sí |
| Ajustes globales, Global EQ, Footswitches, User IRs y Flasher | Sí | Sí | Sí | Sí | Sí |
| Escenas (`A / B / C / D`) y reordenamiento de Escenas | — | Sí | Sí | Sí | — |
| Capturas **NAM A2 Lite** (32 slots), **Dual Chain** y **Drum Live** | — | Sí | Sí | — | — |
| Instalación desde el Actualizador de Live Studio | 1 clic | 1 clic | Desde `.bin` local | 1 clic | Desde `.bin` local |

---

## Guía rápida de instalación y atajos

- **Windows 10 / 11:** descargá y ejecutá **`Live-Studio-Windows-Setup.exe`** (instalador completo, sin programas ni drivers extra).
- **macOS *(Beta · Apple Silicon M1+ e Intel)*:** descargá el `.dmg` para tu Mac, arrastrá **Live Studio** a *Aplicaciones* y en el primer inicio habilitalo en *Ajustes del Sistema → Privacidad y seguridad → Abrir igualmente* (o ejecutá `xattr -cr "/Applications/Live Studio.app"` en Terminal).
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
- `Ctrl + Z` / `Ctrl + Y`: Deshacer / Rehacer cambios.
- `Ctrl + S`: Guardar preset en la GP-200 o en tu biblioteca Offline.
- **Doble clic** en cualquier control: volver al valor por defecto · **Rueda del mouse**: ajuste fino.

**Ejecutar desde código fuente:**
```bash
git clone https://github.com/copperchain-labs/Live-Studio.git
cd Live-Studio
./launch.sh          # Linux (Python 3)
launch_windows.bat   # Windows
./build_android_apk.sh  # Compilar APK Android
```

</details>

---

## Historial de cambios

### v2.0.0 *(estable)*
- **Conversor nativo offline NAM → SnapTone (`.clo`) y NAM A2 Lite (PC y Android)**: convertí cualquier captura `.nam` directo en Live Studio sin internet ni programas externos (con opción de embeber un Cab IR `.wav` para SnapTone y calibración de ganancia 1:1 para A2 Lite), y subila al instante a los 10 slots **SnapTone** (`AMP/DST 1–5`, compatible incluso con **Firmware Stock V1.8.2** y **GP-Snap**) o a los 32 slots **NAM A2 Lite** por USB, Wi-Fi o cable USB-C OTG; también convierte automáticamente al instalar desde **TONE3000**.
- **Control total desde Android por cable USB-C OTG (sin PC)**: ya podés subir y respaldar capturas **NAM** (`.zip`) y **User IRs**, instalar amplis e IRs desde **TONE3000**, editar ritmos **Drum Live 1/16** con selector de compás y compases, manejar **Escenas**, **Dual Chain**, **Organizador de Bancos**, **Nivelador de Banco**, **Copias de Seguridad `.zip`** y cargar archivos `.nam`, `.clo` y `.wav` guardados en tu teléfono en 1 toque.
- **Mi GP-200 Guardada (Bóveda Offline) y Centro de Compartir universal (PC y Android)**: sincronizá una vez tus 256 presets, escenas, capturas NAM e IRs en bloques con barra de progreso y botón Cancelar para editarlos y compartirlos en cualquier lugar sin la pedalera enchufada; nuevo menú contextual para compartir presets (`.prst`), packs completos preset + escenas (`.gp200pack.zip`), bancos completos (`.zip`), capturas o IRs con selección múltiple, e importación directa desde WhatsApp, Telegram o Archivos.
- **Organizador Drag & Drop + Nivelador rápido de Banco + Modo Escenario mejorado**: reordená presets (`01-A`–`64-D`), bancos completos y Escenas (`A / B / C / D`) arrastrando y soltando (con respaldo automático y Deshacer), emparejá el volumen de los 4 presets de cualquier banco en vivo, y en **Modo Escenario** (Android) disfrutá cambios instantáneos entre `BASE`, `A–D` y presets, Modo Preset (`A–D` por banco), afinador directo de la pedalera, edición rápida manteniendo presionado un bloque y **Candado de Escenario**.
- **Reconocimiento de firmware mejorado + GP Forge v12 + Actualizador Goaltoday v0.8.1**: detección con reintento inteligente al conectar la GP-200 (identificando exactamente **Stock V1.8.x**, **Goaltoday v0.8.1+ / v0.8.0 / v0.7.x**, **GP Forge v12** con sus **80 modelos** incluyendo Plini, Abasi y Morello, **GP-Snap** con corrección de Escenas por USB-C OTG, y mods comunitarios), y actualizador Goaltoday reparado para instalar siempre `v0.8.1+` con **Drum Live 1/16** conservando tus NAMs.
- **Estabilidad, seguridad y renovada identidad visual (PC y Android)**: nueva estética unificada en **Plata cepillado** (Modo Oscuro) y **Negro sólido** (Modo Claro) con acentos **Cobre** y **Verde esmeralda**, indicador de cambios sin guardar + botón **Revertir**, aviso de NAM o IR faltante al importar presets, **Deshacer / Rehacer** y **Comparador A/B** completos, opción de PIN de 4 dígitos en redes Wi-Fi compartidas, reconexión Wi-Fi en segundo plano y correcciones en Global EQ, skins 3D y actualizaciones automáticas en Android.

### v1.9.0 *(estable)*
- **Corrección crítica de conexión en Windows 10/11**: solucionado el error que impedía detectar la Valeton GP-200 en Windows 64-bit, con avisos claros si el puerto USB está ocupado o no responde.
- **Dual Chain completo en Android y estabilidad**: soporte completo de cadena doble (rutas paralelas, paneo y mezcla) en la app móvil, mejoras de seguridad y correcciones en el Modo Demo.

<details>
<summary><strong>Ver historial de versiones anteriores (v1.9.0 build 64 · v1.8.2 build 40)</strong></summary>
<br/>

#### v1.9.0 (build 64)
- Nuevo **Global EQ de 4 bandas** en PC y Android.
- Conexión directa por cable **USB-C OTG** mejorada en Android, con soporte para Ajustes Globales, EQ, Footswitches y Ritmos.
- Importación directa de IRs desde TONE3000, borrado seguro de presets guardados y mejoras generales de seguridad.

#### v1.8.2 (build 40)
- Soporte completo para **Goaltoday Mod v0.8.1**: editor de ritmos **Drum Live**, ajuste de duración y guardado directo en la memoria de la pedalera.
- Correcciones de estabilidad en sincronización de Windows, copias de seguridad y sesiones largas por USB-C OTG en Android.

</details>

---

## Comunidad, soporte y licencia

- **Reportar errores o sugerir funciones:** [Abrir Issue en GitHub](https://github.com/copperchain-labs/Live-Studio/issues/new/choose) · [Ver Issues activos](https://github.com/copperchain-labs/Live-Studio/issues)
- **Apoyar el proyecto (100% gratuito y Open Source):** [Gumroad (USD)](https://copperchain.gumroad.com/l/Live-Studio) · [Cafecito (ARS)](https://cafecito.app/copperchain)
- **Créditos:** basado en la investigación abierta de la comunidad de **Valeton GP-200**, **Goaltoday (MX42/MX43)**, **GP Forge**, **GP-Snap (Groove Gurus)**, **tntexplosivesltd / dkzT**, **VLTN-Tone-Studio**, **Neural Amp Modeler (NAM)** y **TONE3000**.
- **Licencia:** software libre bajo **[GNU General Public License v3.0 (GPL-3.0)](LICENSE)**. *Proyecto independiente, no afiliado ni respaldado por Valeton / Hotone.*

---

## Descargas · Última Release y Último Build DEV

| Canal | Versión actual | Windows 10/11 (`.exe`) | macOS *Beta* (`.dmg`) | Android (`.apk`) | Linux |
|---|---|---|---|---|---|
| **Estable (Recomendada)** | **v2.0.0** *(build 94)* | [Live-Studio-Windows-Setup.exe](https://github.com/copperchain-labs/Live-Studio/releases/latest/download/Live-Studio-Windows-Setup.exe) | [Apple Silicon (M1+)](https://github.com/copperchain-labs/Live-Studio/releases/latest/download/Live-Studio-macOS-AppleSilicon.dmg) · [Intel](https://github.com/copperchain-labs/Live-Studio/releases/latest/download/Live-Studio-macOS-Intel.dmg) | [Live-Studio-Android.apk](https://github.com/copperchain-labs/Live-Studio/releases/latest/download/Live-Studio-Android.apk) | `curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh \| bash` |
| **DEV (En desarrollo)** | **v2.0.0** *(build 93)* | [Live-Studio-Windows-Setup-dev.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup-dev.exe) | — | [Live-Studio-Android-dev.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android-dev.apk) | `git clone -b dev https://github.com/copperchain-labs/Live-Studio.git` |

- **Última Release en GitHub:** [Live Studio v2.0.0 (Releases)](https://github.com/copperchain-labs/Live-Studio/releases/latest)
- **Portal oficial de descargas:** [copperchain-labs.github.io](https://copperchain-labs.github.io/)
