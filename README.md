<p align="center">
  <img src="web/icon.svg" alt="Live Studio" width="88" height="88" />
</p>

<h1 align="center">Live Studio</h1>

<p align="center">
  <strong>Editor profesional de escritorio (Windows y Linux) + App Android nativa para la pedalera Valeton GP-200.</strong><br/>
  Compatible con <strong>Firmware Original (Stock)</strong> y mods comunitarios <strong>Goaltoday MX42 / MX43</strong>, <strong>GP Forge</strong> y <strong>GP-Snap</strong> (NAM A2 Lite, Dual Chain, Escenas y Drum Live).
</p>

<p align="center">
  <a href="https://copperchain-labs.github.io/">
    <img src="https://img.shields.io/badge/Portal_Oficial-Descargar-D71921?style=for-the-badge&logo=githubpages&logoColor=white" alt="Portal Oficial de Descargas" />
  </a>
  <a href="https://github.com/copperchain-labs/Live-Studio/releases/latest">
    <img src="https://img.shields.io/badge/Versi%C3%B3n-v1.9.0-10b981?style=for-the-badge" alt="Versión v1.9.0" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Licencia-GPL--3.0-2563eb?style=for-the-badge" alt="Licencia GNU GPL v3.0" />
  </a>
  <a href="https://copperchain.gumroad.com/l/Live-Studio">
    <img src="https://img.shields.io/badge/Support_(USD)-Gumroad-e3a857?style=for-the-badge&logo=gumroad&logoColor=141210" alt="Support on Gumroad (USD)" />
  </a>
  <a href="https://cafecito.app/copperchain">
    <img src="https://img.shields.io/badge/Apoyar_(ARS)-Cafecito-d97706?style=for-the-badge&logo=buymeacoffee&logoColor=white" alt="Apoyar en Cafecito (Argentina)" />
  </a>
  <img src="https://img.shields.io/badge/Plataformas-Windows_%C2%B7_Linux_%C2%B7_Android-0ea5e9?style=for-the-badge" alt="Windows · Linux · Android" />
  <br/>
  <img src="https://img.shields.io/badge/Estado-Experimental_%C2%B7_En_desarrollo-f59e0b?style=for-the-badge" alt="Proyecto experimental en desarrollo" />
</p>

> [!WARNING]
> **Proyecto experimental en desarrollo activo:** Live Studio es un proyecto experimental en desarrollo continuo y puede presentar errores o cambios entre versiones. Se recomienda hacer un **backup completo de tus presets** antes de realizar cambios importantes o pruebas de firmware.

---

## Novedades en v1.9.0

- **Rediseño Liquid Glass Studio (PC y Android)**: interfaz limpia en **Modo Oscuro** y **Modo Claro** (paleta cálida de estudio), nuevo ícono oficial **Dual Chain (Titanio & Ámbar)** en Windows, Linux y Android (Adaptativo + Monocromo), nueva iconografía original y cables de estudio suaves sin rayas.
- **Global EQ Pro-Q de 4 Bandas + Visor Horizontal Pantalla Completa en Android**: gráfica logarítmica profesional (`SUB · LOW · WARMTH · MIDS · PRESENCE · AIR`) con curvas biquad RBJ, filtros `LC`/`HC`, campanas codificadas por color, nodos táctiles arrastrables y **modo horizontal a pantalla completa con rotación automática** al tocar la gráfica en Android.
- **Skins 3D realistas y perillas 1:1 en PC y Android**: perillas **Hardware** y **Clásico** unificadas con respuesta fluida y estética coherente entre escritorio y móvil.
- **Conexión directa Android USB-C OTG mejorada**: transporte `MidiManager` de trama completa SysEx con fallback automático por bloques Bulk de 64B, lectura y escritura completa de **Global Settings, Global EQ, Footswitches y Ritmos** directo por cable OTG sin PC.
- **Gestión completa de Biblioteca y Nube**: buscador de presets comunitarios, eliminación segura de presets Offline y Descargados de la Nube con confirmación **Liquid Glass**, y soporte ampliado en el **Actualizador Nativo de Firmware** (`Goaltoday`, `GP Forge`, `GP-Snap`, `Stock V1.8.2` e imágenes `.bin`).
- **Seguridad y privacidad endurecidas**: protección anti-SSRF en descargas remotas, política CORS estricta de red local, límite seguro de tamaño JSON (`413`), protección anti path-traversal, verificación de URLs OTA en Android y cero rutas personales, IPs o hostnames visibles en la interfaz.

---

## Descarga oficial

- **Portal oficial de descargas:** [https://copperchain-labs.github.io/](https://copperchain-labs.github.io/)
- **Windows 10 / 11 (Instalador):** [Live-Studio-Windows-Setup.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup.exe)
- **Android (APK):** [Live-Studio-Android.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android.apk)
- **Linux (Arch / Ubuntu / Fedora):** instalación rápida en una línea (ver [Guía de instalación](#guía-de-instalación-y-uso))

---

## Capturas de pantalla

### Live Studio PC (Windows & Linux)
![Live Studio PC — Editor Modo Oscuro](docs/screenshots/live-studio-pc.jpg)
![Live Studio PC — Editor Modo Claro](docs/screenshots/live-studio-pc-vintage.jpg)

<details>
<summary><strong>Ver más capturas de escritorio (Global EQ Pro-Q, NAM & TONE3000, Librería y Actualizador de Firmware)</strong></summary>
<br/>

![Global EQ Pro-Q — Modo Oscuro](docs/screenshots/pc-eq-dark.jpg)
![Global EQ Pro-Q — Modo Claro](docs/screenshots/pc-eq-light.jpg)
![NAM & TONE3000 — Modo Oscuro](docs/screenshots/pc-nam-dark.jpg)
![Librería de Presets — Modo Oscuro](docs/screenshots/pc-library-dark.jpg)
![Actualizador Nativo de Firmware — Modo Oscuro](docs/screenshots/pc-firmware-dark.jpg)

</details>

### Live Studio Android (Wi-Fi / Hotspot, USB-C OTG y Modo Offline)
<p align="center">
  <img src="docs/screenshots/live-studio-android.jpg" alt="Live Studio Android — Editor Modo Oscuro" width="230" />
  <img src="docs/screenshots/android-amp-dark.jpg" alt="Live Studio Android — Panel 3D de Amplificador" width="230" />
  <img src="docs/screenshots/live-studio-android-light.jpg" alt="Live Studio Android — Editor Modo Claro" width="230" />
</p>

#### Visor Horizontal Pro-Q Global EQ en Android (Pantalla Completa)
![Live Studio Android — Global EQ Pro-Q Horizontal Modo Oscuro](docs/screenshots/android-eq-landscape-dark.jpg)
![Live Studio Android — Global EQ Pro-Q Horizontal Modo Claro](docs/screenshots/android-eq-landscape-light.jpg)

<details>
<summary><strong>Ver más capturas de Android (NAM, User IR, TONE3000, Global EQ vertical, Footswitches y Drum Live 1/16)</strong></summary>
<br/>
<p align="center">
  <img src="docs/screenshots/android-nam-dark.jpg" alt="Android NAM Slots" width="210" />
  <img src="docs/screenshots/android-ir-dark.jpg" alt="Android User IR Cabs" width="210" />
  <img src="docs/screenshots/android-tone3000-light.jpg" alt="Android TONE3000" width="210" />
  <img src="docs/screenshots/android-eq-dark.jpg" alt="Android Global EQ Vertical" width="210" />
  <img src="docs/screenshots/android-fs-dark.jpg" alt="Android Footswitches FS1-FS8" width="210" />
  <img src="docs/screenshots/android-drum-dark.jpg" alt="Android Drum Live 1/16" width="210" />
</p>
</details>

---

## Cómo funciona

**Live Studio** se comunica de forma bidireccional y en tiempo real con tu **Valeton GP-200** mediante protocolo USB-MIDI SysEx, ofreciendo **cuatro formas de trabajo** que se adaptan tanto al estudio como al escenario en vivo:

1. **PC directo por USB (Plug & Play)**: conectás tu GP-200 por USB a Windows o Linux. Live Studio detecta automáticamente la pedalera sin instalar drivers ni software extra, lee el preset activo, la cadena de 11 bloques, escenas y nombres de los 256 slots, y refleja cada movimiento de perilla al instante.
2. **Android ↔ PC por Wi-Fi o Hotspot privado**: la app de PC expone un puente seguro en tu red local o zona Wi-Fi privada. **Live Studio Android** encuentra tu PC automáticamente por descubrimiento local (UDP + escaneo de subred), sincronizando ambos dispositivos en vivo.
3. **Android ↔ GP-200 directo por cable USB-C OTG (sin PC)**: conectás tu teléfono directo a la pedalera con un cable USB-C OTG para editar presets, cadena de efectos, modelos, perillas, Global Settings, Global EQ Pro-Q, Footswitches y Ritmos en el escenario sin llevar computadora.
4. **Modo Offline Studio (sin pedalera ni PC)**: armá, editá, cloná y organizá presets completos con más de 360 efectos del catálogo en cualquier lugar. Se guardan como archivos `.prst` reales compatibles con la GP-200 y podés enviarlos a la pedalera en un toque cuando volvés a conectarla.

---

## Funciones y características

### Editor en tiempo real y Cadena de Señal
- **Cadena interactiva de 11 bloques** (`PRE`, `WAH`, `DST`, `AMP`, `NR`, `CAB`, `EQ`, `MOD`, `DLY`, `RVB`, `VOL`) con cableado de estudio limpio, vista **Dual Chain** (carriles paralelos `RUTA A` / `RUTA B` con Pan y Blend) y reordenamiento libre.
- **Más de 360 modelos catalogados** con **skins 3D realistas únicas** por pedal, amplificador y cabina, más **Grilla Visual** de selección rápida.
- **Perillas táctiles de estudio** en estilos **Hardware** y **Clásico** sincronizados 1:1 entre PC y Android, switches táctiles (`FAT`, `AIR`, `SYNC`) y paneles Liquid Glass.
- **Copiar / Pegar bloque**, historial **Deshacer / Rehacer**, comparador **A/B**, **Tap Tempo** instantáneo (`Espacio` en PC / botón `TAP` en Android) y doble clic para restablecer cualquier perilla.
- **Escenas `BASE / A / B / C / D` y selector rápido `Modo Preset | Modo Escenas`**: capturá y dispará hasta 4 escenas por preset y exportá/restaurá backups `.gpscene`.

### Diseño Liquid Glass · Oscuro y Claro
- **Estética unificada en Modo Oscuro y Modo Claro** con superficies traslúcidas, contraste nítido, acceso directo de cambio de modo en la barra superior, **zoom de interfaz en PC (`75% – 130%`)** y 3 idiomas completos (**Español**, **English**, **Português**).

### TONE3000, Capturas NAM e Impulsos IR
- **Buscador integrado de TONE3000** desde PC y Android con traducción automática de descripciones y filtro **Solo NAM A2 Lite**.
- **Enrutamiento inteligente de destino**:
  - Archivos `.wav` (cabinas/impulsos) → directo a **Bloque CAB · Slots IR (01–20)** con vista previa de respuesta en frecuencia (`25 Hz – 20 kHz`).
  - Capturas **NAM A2 Lite 48 kHz** → **Bloque NAM (Slots 01–32)** o conversión a **SnapTone**.
  - Capturas **NAM estándar** → conversión automática a **SnapTone (AMP / DST)**.
- **Reconocimiento automático de skins**: al cargar un IR o perfil NAM nombrado por marca/modelo (ej. *Match DC30*, *Vox AC30*, *Klon*), Live Studio le asigna automáticamente su skin 3D y color característico.

### Motor de Presets Offline, Nube y Backups
- Creación desde cero, clonación de presets actuales, renombre, edición completa de bloques/perillas, eliminación segura con confirmación y guardado local.
- **Exportación e importación real de archivos `.prst`** (formato nativo 1224 bytes de Valeton GP-200) y respaldos `.json`.
- **Backup completo de los 256 presets + Escenas** (`.prst` + `.gpscene` + `.zip`) con progreso en vivo y restauración preset por preset.

### Global EQ Pro-Q, Configuración Global, Ritmos y Actualizador de Firmware
- **Global EQ Paramétrico de 4 Bandas (Pro-Q)**: curva maestra combinada, 4 campanas de color independientes, filtros `Low Cut` / `High Cut`, curvas rápidas (`Plano`, `FOH`, `FRFR`, `Cortar Mezcla`, `Clean`) y **Visor Horizontal a pantalla completa** en Android.
- **Global Settings completos**: Volumen Maestro, Nivel/Modo de Entrada (`E.GT` / `A.GT` / `Line`), `No CAB (L/R)`, Auto CAB Match, Audio USB 6-In/4-Out, **Footswitches FS1–FS8** (`Patch`, `Stomp`, `User`, `Scenes`), **Looper, Afinador, EXP1 y CTRL 1–8 en vivo vía MIDI CC**, **MIDI & Clock** y **EXP2 / Footswitches Externos**.
- **Caja de ritmos (100 patrones) + Drum Live 1/16**: editor interactivo de patrones en rejilla de 16 pasos con guardado directo en Flash (CRC32).
- **Actualizador Nativo de Firmware (Windows y Linux)**: soporte para **Goaltoday Custom Mod** (conservando NAMs instalados), **GP Forge**, **GP-Snap**, **Firmware Oficial Valeton V1.8.2** e imágenes `.bin` locales con verificación `FRMW` + SHA-256.
- **Actualizador OTA integrado en Android**: consulta nuevas versiones desde el portal oficial e instala actualizaciones en un toque.

---

## Compatibilidad: Firmware Stock vs Mods Comunitarios

| Función | Firmware Original (Stock) | Mod Goaltoday MX42 / MX43 |
|---|:---:|:---:|
| Edición en vivo de los 11 bloques, +360 modelos y cadena | Sí | Sí |
| Skins 3D, Modo Oscuro/Claro, perillas Hardware/Clásico y ES/EN/PT | Sí | Sí |
| Modo Offline Studio y archivos `.prst` reales | Sí | Sí |
| Control Android por Wi-Fi / Hotspot y cable USB-C OTG | Sí | Sí |
| Global Settings, Global EQ Pro-Q (vertical/horizontal), Footswitches, IRs y Backups | Sí | Sí |
| Escenas instantáneas (`BASE / A / B / C / D`) y `.gpscene` | — | Sí |
| Carga nativa de capturas **NAM A2 Lite** (32 slots) | — | Sí |
| **Dual Chain v0.8+** (2 carriles paralelos, Pan A/B y CHAIN + FX Loop) | — | Sí |
| **Drum Live / Length / Bank v0.8.1** (rejilla 1/16, compás/compases y Flash) | — | Sí |
| **Actualizador nativo de Firmware (Windows y Linux)** (Mod / GP Forge / GP-Snap / Stock / `.bin`) | Sí | Sí |

---

## Historial de cambios

### v1.9.0 (build 75 · canal `dev`)
- **Organizador Drag & Drop de Presets, Bancos y Escenas (PC y Android)**:
  - Integrado directamente en **Librería**: arrastrá cualquier **preset**, **banco entero (4 slots)** o **Escena (`A · B · C · D`)** para **Intercambiar**, **Mover / Desplazar** o **Copiar**, con respaldo automático previo en `backups/organizer/`, soporte de Escenas **MX42/MX43** y **GP-Snap**, y **↶ Deshacer último movimiento** en 1 clic.
  - Reordenamiento optimista en **0 ms** con rollback automático, vista **Todos los Bancos (01–64)**, drag táctil nativo a 120fps (`requestAnimationFrame`) en Android, y `user-select: none` global (sensación de app nativa).
- **Modo Escenario (Gig View) renovado en Android**:
  - Renderizado in-place a 60fps con toque optimista en 0 ms (sin parpadeos en toques rápidos) y bloques `ON` / `OFF` de alto contraste.
  - Ciclo inteligente de 3 estados en el botón **`BASE`**: `Escena A–D → BASE → MODO PRESET (Escenas en bypass) → MODO ESCENAS`.
  - El botón **Afinador** abre y cierra directamente el **afinador real de la GP-200** mediante **MIDI CC 58**.
- **Importación directa universal (WhatsApp / Telegram / Archivos) y Wi-Fi en segundo plano**:
  - Al abrir o compartir archivos **`.prst`**, **`.gpscene`**, **`.nam`**, **`.wav`/`.ir`** o **Snaptone (`.clo`/`.snt`)** se detectan por extensión o firma binaria (hasta 6 MB) y se guardan directo en su librería/carpeta designada (`offline-presets`, `scenes`, `nam-library`, `ir-library`, `snaptone-library`), tanto en Android como en PC (incluyendo Drag & Drop universal en PC).
  - Nuevo servicio **`WifiKeepAliveService`** (`WifiLock` + heartbeat liviano + reconexión silenciosa al volver a la app) para mantener el enlace Wi-Fi activo en segundo plano.
  - Instalador OTA nativo migrado a la API oficial **`PackageInstaller.Session`** de Android con botón persistente **"Instalar ahora"** y respaldo automático antes de flashear **Drum Bank**.
- **Productividad extra y Flasher optimizado**:
  - Aviso automático de actualizaciones en PC, compartir/abrir `.prst` offline nativo en Android, barra rápida Undo/Redo + Comparador A/B en móvil, y optimización del flasher USB-MIDI (pipelining 1-bloque, `select.poll()`, `MOM_DONE` y caché `MIDIHDR`).

### v1.9.0 (build 70 + Hotfix Windows · estable)
- **Hotfix crítico de Windows 64-bit (`WinMM`)**:
  - Corregida la corrupción de paquetes SysEx en el primer byte `0x00` (`MIDIHDR.lpData` cambiado de `c_char_p` a `c_void_p` + `addressof`) y empaquetado exacto `_pack_ = 1` (112 bytes Win64) en `protocol.py` y `flasher.py`, con firmas `argtypes` completas y mensajes claros cuando el puerto está ocupado o hay timeout.
- **Android Dual Chain Studio & Identidad CopperChain Labs**:
  - Visor Dual Chain rediseñado en móvil con carriles paralelos, Pan A/B y controles de mezcla/alineación, pantalla de inicio nativa *"Live Studio · by CopperChain Labs"* y migración oficial a **CopperChain Labs**.
  - Endurecimiento de seguridad en redirecciones anti-SSRF, sanitización de nombres ZIP, soporte completo de Modo Demo y firma Release estable.

### v1.9.0 (build 64)
- **Interfaz Liquid Glass Studio & Nueva Identidad Visual**:
  - Nuevo ícono oficial **Dual Chain (Titanio & Ámbar)** en Linux, Windows (`.ico` multi-resolución 16–256 px) y Android (Adaptativo + Monocromo).
  - Paleta unificada **Modo Oscuro / Modo Claro** con botón de cambio rápido en la barra superior, iconografía original de sidebar/dock y cables de estudio suaves (incluyendo carriles **Dual Chain** Steel Blue / Warm Amber).
  - Skins **3D realistas** unificadas y perillas **Hardware / Clásico** portadas 1:1 a PC y Android.
- **Global EQ Pro-Q en PC y Android (con Visor Horizontal Pantalla Completa)**:
  - Motor gráfico logarítmico RBJ Biquad + Butterworth `LC`/`HC`, zonas espectrales, 4 campanas de colores, nodos arrastrables con HUD flotante y tarjetas por banda con botón `0 dB`.
  - En Android: al tocar la gráfica o el botón **`⤢ Horizontal`** gira automáticamente a **pantalla completa horizontal** con curvas rápidas, selector de banda, slider `Q` y cierre automático al volver atrás.
- **Android USB-C OTG & Global Settings completos**:
  - Restaurado `MidiManager` SysEx de trama completa como vía principal con fallback `UsbManager` Bulk de 64B, reglas R8 `-keep` y lectura/escritura completa de Global Settings, Global EQ, Footswitches y Ritmos por OTG.
  - Reparada lectura y envío de Global Settings / Global EQ en PC con reconexión automática.
- **Biblioteca, Eliminación Segura y Seguridad**:
  - Eliminación de presets **Offline** y **Descargados de la Nube** con modal de confirmación Liquid Glass en PC y Android.
  - Enrutamiento corregido de archivos IR `.wav` desde TONE3000 hacia la biblioteca IR y subida directa a slots IR.
  - Blindaje integral: módulo anti-SSRF (`gp200/netsec.py`), política CORS restringida a localhost/LAN, límite de carga JSON de 48 MB (`HTTP 413`), protección `_safe_join`, escape XSS en tarjetas cloud, whitelist OTA en Android y limpieza completa de rutas personales, IPs, hostnames y SSIDs en toda la UI.

### v1.8.2 (build 40)
- **Soporte completo para Goaltoday Mod v0.8.1**:
  - **Drum Live**: editor de patrones de batería en rejilla 1/16 en vivo (normal, acento, suave y quitar) con validación de máximo 4 golpes simultáneos por paso.
  - **Drum Length**: edición de compás (`1..12` / `4` o `8`) y cantidad de compases (`1..16`) con aviso antes de recortar golpes.
  - **Drum Bank**: guardado del patrón editado en la memoria Flash de la GP-200 con verificación CRC32 y relectura byte a byte.
  - Detección automática de `Custom0.8.1.html` / `Custom0.8.1.bin` y parser de changelog actualizado.
- **Parches críticos en PC**:
  - **Windows Auto-Sync**: corregido `poll_live_state()` y `push_offline_to_device()` que chequeaban `midi.fd` en lugar de `midi.is_open`.
  - **Respaldo de Presets/Escenas**: eliminado deadlock en `start_presets_scenes_backup()` usando `RLock`.
  - **Dual Chain**: `set_dual_chain_move()` ahora aplica cambios de `blend`, `align` e `inverted` aunque no cambien los cortes.
  - **Estabilidad y seguridad**: validación de slot NAM (`0..31`), HTTP `400` limpio ante JSON incompleto, `os.path.commonpath` para archivos estáticos, lock en lectura de `songbook.json`, cierre limpio de FDs/sockets UDP y timeout seguro en WinMM bootloader.
  - **Interfaz PC**: manejo de `pointercancel` en perillas (no traba el Auto-Sync), `try/catch` en respuestas no-JSON y protección para que el auto-connect USB no pise el Modo Offline.
- **Parches críticos en Android**:
  - **USB-OTG**: endpoints no soportados ya no devuelven `{ok: true}`, `connect()`/`disconnect()` protegidos con `ioLock`, reset de estado SysEx al desconectar y validación `asmReceived >= total`.
  - **OTA UI (LAN y Nube)**: corregido 404 por `songbook.js` e incluida la descarga de `i18n.js` en ambos flujos OTA.
  - **Bluetooth y ciclo de vida**: eliminada race condition al reconectar BT, chequeo de `BLUETOOTH_CONNECT` en Android 12+ y limpieza completa de callbacks y WebViews en `onDestroy()`.

---

## Guía de instalación y uso

### 1. Windows 10 / 11
1. Descargá **`Live-Studio-Windows-Setup.exe`** desde **[copperchain-labs.github.io](https://copperchain-labs.github.io/)**.
2. Ejecutá el instalador. Es 100% autocontenido (no requiere instalar Python ni drivers externos), crea accesos directos en el Escritorio y Menú Inicio, e incluye desinstalador oficial.
3. Enchufá tu Valeton GP-200 por USB y abrí **Live Studio**.

### 2. Linux (Arch / Ubuntu / Fedora)
Instalá desde la terminal en una sola línea (funciona con `git` o solo `curl`/`wget` + `python3`):

```bash
curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh | bash
```

*(Si no tenés `curl`, podés usar `wget -qO- https://copperchain-labs.github.io/downloads/install_linux.sh | bash`)*

Crea automáticamente el acceso directo **Live Studio** en el menú de aplicaciones (con ícono oficial) y el comando de terminal `live-studio`. Para desinstalarlo en cualquier momento, ejecutá el script con `--uninstall`.

### 3. Android
1. Descargá **`Live-Studio-Android.apk`** desde **[copperchain-labs.github.io](https://copperchain-labs.github.io/)** e instalalo.
2. Elegí cómo querés trabajar desde el asistente de conexión:
   - **Wi-Fi / Hotspot**: asegurate de estar en la misma red que tu PC (o activá el Hotspot del teléfono) y tocá **Buscar mi PC**.
   - **USB-C OTG**: enchufá un cable USB-C OTG directo del celular a la Valeton GP-200 y tocá **Conectar GP-200 por USB-C**.
   - **Modo Offline**: entrá directo a crear y editar presets sin hardware conectado.

### Atajos útiles en PC
- `Espacio`: Tap Tempo en vivo.
- `Ctrl + K`: Buscador rápido de presets (`01A–64D`), bloques o efectos.
- `Ctrl + Z` / `Ctrl + Y`: Deshacer / Rehacer cambios de tono.
- `Ctrl + S`: Guardar preset en GP-200 o archivo Offline.
- **Doble clic en cualquier perilla**: restablecer a su valor por defecto.
- **Rueda del mouse sobre perillas o switches**: ajuste fino sin arrastrar.

---

## Créditos y tecnologías base

Live Studio se apoya en la investigación abierta de la comunidad de **Valeton GP-200**, **Goaltoday MX42/MX43**, **Neural Amp Modeler (NAM)** y **TONE3000**.

---

## Apoyar el proyecto

**Live Studio** es 100% gratuito y de código abierto (GPL-3.0). Si te ahorró tiempo en el estudio o en vivo y querés dar una mano para seguir sumando funciones y manteniendo el proyecto:

- **Internacional (Tarjeta / Apple Pay / Google Pay · USD):** [copperchain.gumroad.com/l/Live-Studio](https://copperchain.gumroad.com/l/Live-Studio)
- **Argentina (Mercado Pago · ARS):** [cafecito.app/copperchain](https://cafecito.app/copperchain)

---

## Reportar bugs y enviar comentarios

¿Encontraste un error, un problema con tu pedalera o tenés una sugerencia para mejorar Live Studio? Podés enviarlo directamente desde GitHub Issues (con formulario guiado):

- **Reportar un error o enviar sugerencias:** [Abrir un nuevo reporte en GitHub Issues](https://github.com/copperchain-labs/Live-Studio/issues/new/choose)
- **Ver reportes y mejoras en curso:** [Lista de Issues](https://github.com/copperchain-labs/Live-Studio/issues)

---

## Ejecutar desde el código fuente

```bash
git clone https://github.com/copperchain-labs/Live-Studio.git
cd Live-Studio
./launch.sh          # Linux (Python 3, sin dependencias pip obligatorias)
# En Windows:
launch_windows.bat
```

Para compilar la app Android desde el código fuente (requiere JDK 17, Android SDK y Gradle 8.10+):
```bash
./build_android_apk.sh
```

---

## Licencia

**Live Studio** es software libre publicado bajo la licencia **[GNU General Public License v3.0 (GPL-3.0)](LICENSE)**.

Podés usar, estudiar, modificar y redistribuir el código respetando los términos de la GPL v3.0 (cualquier obra derivada distribuida debe conservar los avisos de autoría y publicarse bajo la misma licencia GPL v3.0).  
*Live Studio es un proyecto independiente y no está afiliado ni respaldado por Valeton / Hotone.*

---

## Descargas directas · Última Release y Último Build DEV

| Canal | Versión | Windows 10/11 (`.exe`) | Android (`.apk`) | Linux |
|---|---|---|---|---|
| **Estable (Recomendada)** | **v1.9.0** *(build 70 + Hotfix WinMM)* | [Live-Studio-Windows-Setup.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup.exe) | [Live-Studio-Android.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android.apk) | `curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh \| bash` |
| **DEV (Experimental)** | **v1.9.0** *(build 75)* | [Live-Studio-Windows-Setup-dev.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup-dev.exe) | [Live-Studio-Android-dev.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android-dev.apk) | `git clone -b dev https://github.com/copperchain-labs/Live-Studio.git` |

- **Última Release en GitHub:** [Releases · Live Studio v1.9.0](https://github.com/copperchain-labs/Live-Studio/releases/latest)
- **Portal oficial de descargas:** [copperchain-labs.github.io](https://copperchain-labs.github.io/)
