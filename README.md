<p align="center">
  <img src="https://copperchain-labs.github.io/assets/icon.svg" alt="Live Studio" width="88" height="88" />
</p>

<h1 align="center">Live Studio</h1>

<p align="center">
  <strong>App de escritorio nativa (Windows, macOS y Linux) + App Android nativa (Teléfono y Tablet) para la pedalera Valeton GP-200.</strong><br/>
  Compatible con <strong>Firmware Oficial Stock (V1.8.2)</strong> y los <strong>3 mods comunitarios principales</strong>:
  <strong>Goaltoday (MX42/MX43 v0.8.4)</strong>, <strong>GP Forge (v53)</strong> y <strong>GP-Snap (Groove Gurus v1.0.0)</strong>
  <em>(+ soporte para imágenes .bin personalizadas como tntexplosivesltd y dkzT)</em>.
</p>

<p align="center">
  <a href="#descargas--última-release-y-canal-dev">
    <img src="https://img.shields.io/badge/Descargar-Estable_%C2%B7_DEV-D71921?style=for-the-badge&logo=githubpages&logoColor=white" alt="Descargar Live Studio" />
  </a>
  <a href="https://github.com/copperchain-labs/Live-Studio/releases/latest">
    <img src="https://img.shields.io/badge/Release-v2.1.0-10b981?style=for-the-badge" alt="Release v2.1.0" />
  </a>
  <a href="https://copperchain-labs.github.io/downloads/Live-Studio-Android.apk">
    <img src="https://img.shields.io/badge/Android-build_142-f59e0b?style=for-the-badge" alt="Android build 142" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Licencia-Privativa_(All_Rights_Reserved)-2563eb?style=for-the-badge" alt="Licencia Privativa" />
  </a>
  <img src="https://img.shields.io/badge/Plataformas-Windows_%C2%B7_macOS_%C2%B7_Linux_%C2%B7_Android-0ea5e9?style=for-the-badge" alt="Windows · macOS · Linux · Android" />
</p>

> [!TIP]
> **Respaldo primero:** Antes de probar firmwares o reorganizar bancos masivamente, hacé un **Backup completo (Local `.zip` o Google Drive privado)** desde *Librería → Respaldos*. Incluye tus 256 presets, escenas, NAMs, User IRs, SnapTones, ajustes globales, presets offline/nube y etiquetas.

---

## Capturas de pantalla

### Escritorio (Windows, macOS & Linux)
![Live Studio PC](https://copperchain-labs.github.io/assets/live-studio-pc.jpg)
![Live Studio PC — Alternativa](https://copperchain-labs.github.io/assets/live-studio-pc-vintage.jpg)

<details>
<summary><strong>Ver más capturas de escritorio (Global EQ, NAM & TONE3000, Librería y Actualizador de Firmware)</strong></summary>
<br/>

![Global EQ](https://copperchain-labs.github.io/assets/pc-eq-dark.jpg)
![Global EQ — Alternativa](https://copperchain-labs.github.io/assets/pc-eq-light.jpg)
![NAM & TONE3000](https://copperchain-labs.github.io/assets/pc-nam-dark.jpg)
![Librería de Presets](https://copperchain-labs.github.io/assets/pc-library-dark.jpg)
![Actualizador de Firmware](https://copperchain-labs.github.io/assets/pc-firmware-dark.jpg)

</details>

### Android (Teléfono y Tablet · USB-C OTG, Wi-Fi / Hotspot y Modo Offline)
<p align="center">
  <img src="https://copperchain-labs.github.io/assets/live-studio-android.jpg" alt="Live Studio Android — Editor" width="230" />
  <img src="https://copperchain-labs.github.io/assets/android-amp-dark.jpg" alt="Live Studio Android — Amplificador" width="230" />
  <img src="https://copperchain-labs.github.io/assets/android-eq-landscape-dark.jpg" alt="Live Studio Android — Global EQ" width="230" />
</p>

<details>
<summary><strong>Ver más capturas de Android (NAM, User IR, TONE3000, Footswitches y Drum Live)</strong></summary>
<br/>
<p align="center">
  <img src="https://copperchain-labs.github.io/assets/live-studio-android-light.jpg" alt="Android Editor" width="210" />
  <img src="https://copperchain-labs.github.io/assets/android-eq-landscape-light.jpg" alt="Global EQ Android" width="210" />
  <img src="https://copperchain-labs.github.io/assets/android-nam-dark.jpg" alt="Android NAM Slots" width="210" />
  <img src="https://copperchain-labs.github.io/assets/android-ir-dark.jpg" alt="Android User IR Cabs" width="210" />
  <img src="https://copperchain-labs.github.io/assets/android-tone3000-light.jpg" alt="Android TONE3000" width="210" />
  <img src="https://copperchain-labs.github.io/assets/android-fs-dark.jpg" alt="Android Footswitches FS1-FS8" width="210" />
  <img src="https://copperchain-labs.github.io/assets/android-drum-dark.jpg" alt="Android Drum Live" width="210" />
</p>
</details>

---

## Catálogo completo de funciones

### 1. Cuatro modos de conexión y trabajo
- **PC por USB (app de escritorio nativa):** ventana nativa sin bordes en Windows (WebView2 `>= 110` instalado/actualizado automáticamente por el Setup), macOS (WKWebView) y Linux (WebKitGTK), con actualizaciones integradas desde la app. Conectás la GP-200 por USB y arranca al instante, sin drivers extra.
- **Android por cable USB-C OTG en segundo plano (sin PC):** control completo directamente desde tu teléfono o tablet — edición en vivo, **8 Escenas A–H**, Dual Chain, Global EQ, Footswitches, Ritmos Drum Live, subida de NAMs/IRs/SnapTones, **AI Tone Chat**, Backups en Drive, reconexión automática en segundo plano y **Actualizador de Firmware nativo con entrada automática a Modo Update**.
- **Android por Wi-Fi / Hotspot:** control inalámbrico conectado a Live Studio en tu PC (con soporte para PIN de seguridad de 4 dígitos y reconexión en segundo plano).
- **Modo Offline + Modo Demo:** creá, editá, etiquetá y compartí presets (`.prst`), convertí `.nam` a `.clo`/A2 Lite y organizá tu biblioteca aunque no tengas la pedalera conectada. En *Personalización* también podés activar el **Modo Demo** para probar todas las pantallas sin hardware.

### 2. Editor de Tono en Tiempo Real (PC, Teléfono y Tablet)
- **Cadena de 11 bloques interactiva (+360 modelos):** arrastrá cualquier bloque para reordenar la cadena en vivo (en Android con auto-scroll suave proporcional a la presión contra los bordes, sin saltos al inicio).
- **Sliders dedicados en bloques EQ:** todos los módulos de ecualización muestran sliders verticales táctiles para mayor precisión e inmersión.
- **Dual Chain (Cadena Doble A/B):** ruteo paralelo con control de mezcla, paneo A/B y FX Loop en firmwares compatibles.
- **Escenas (`BASE`, `A–H`):** edición, activación en vivo, generación asistida y reordenamiento de hasta **8 escenas** en Goaltoday (`0.8.4`) y GP Forge (`v53`), y 4 escenas en GP-Snap.
- **AI Tone Chat (PC y Android):** asistente interactivo estilo chat para crear tonos desde cero, refinar parámetros en vivo en lenguaje natural, generar **8 escenas A–H** y deshacer cambios en 1 clic (motor offline instantáneo sin API key + soporte opcional de Gemini, Groq, OpenRouter, Ollama y OpenAI).
- **Historial y utilidades:** **Deshacer / Rehacer**, **Copiar / Pegar** bloques o presets, **Comparador A/B**, indicador de cambios sin guardar + **Revertir**, y soporte correcto de subdivisiones musicales (`1/4`, `1/8D`, etc.) cuando *Sync* está activo en Delays/Mods.
- **Interfaz adaptativa para Tablets Android:** barra lateral fija (`Side Rail`) y disposición panorámica de los 11 bloques + editor de parámetros en paralelo para aprovechar pantallas de 7" a 13".
- **Modo Escenario (Android):** botones grandes para tocar en vivo con cambios instantáneos entre `BASE`, `A–D` y presets del banco, acceso directo al afinador real de la GP-200 y **Candado de Escenario** para evitar toques accidentales.

### 3. Carpeta Unificada "Guardados", Sincronización Inteligente y Etiquetas
- **Una sola carpeta para todo (`saved-presets`):** tus presets creados **Offline**, los descargados de la **Nube** y los sincronizados desde tu **GP-200** conviven en una sola vista con filtros rápidos por origen (`Todos · Offline · Nube · GP-200 · Pendientes`), buscador y filtro por etiquetas.
- **Detección inteligente de sincronización por parámetros:** al conectar tu GP-200, Live Studio compara el hash canónico de parámetros y cadena de cada preset guardado contra la pedalera:
  - Si ya está idéntico en tu GP-200 → muestra **`✓ En GP-200`** (oculta el botón de subir para evitar duplicados).
  - Si editaste cualquier parámetro o el orden de la cadena → muestra **`● Cambios locales`** + el botón **`Subir a GP-200`** para actualizar el slot elegido (o probarlo en vivo sin sobrescribir).
- **Etiquetas estilo editor oficial:** asigná etiquetas predefinidas (`Clean`, `Crunch`, `Lead`, `Metal`, `Worship`, `Ambient`, `Favorito`, etc.) o creá etiquetas personalizadas por preset y por slot.
- **Organizador de Presets y Bancos con ventana contextual:** además de arrastrar y soltar, hacé **clic derecho** en PC (o tocá el menú contextual en Android) sobre cualquier preset en *Organizador* para abrir la ventana de **Intercambiar / Copiar a / Mover a** con selector lado a lado de preset o banco completo y casilla **Incluir Escenas**.

### 4. NAM, SnapTone, User IRs, Conversor Offline y TONE3000
- **Conversor WASM nativo offline (PC y Android):** convertí cualquier archivo `.nam` directamente en la app sin internet ni herramientas externas:
  - A **SnapTone (`.clo`)** para los 10 slots (`AMP 1–5` / `DST 1–5`) — compatible incluso con **Firmware Original Stock V1.8.2** y **GP-Snap**, con opción de embeber un **Cab IR `.wav`** dentro de la captura.
  - A **NAM A2 Lite** para los 32 slots dedicados de **Goaltoday** y **GP Forge** con calibración de ganancia 1:1.
- **Biblioteca local offline de NAMs e IRs:** guardá tus `.nam`, `.clo` y `.wav` en tu PC o teléfono, probalos, fijá a qué slot de la GP-200 corresponden (**Fijar slot**) y subilos en 1 toque por USB o USB-C OTG.
- **TONE3000 integrado:** explorá capturas e IRs en tendencia sin necesidad de cuenta, buscá con tu API Token personal de TONE3000 o abrí búsqueda web directa, descargá e instalá automáticamente en el slot elegido.

### 5. Actualizador de Firmware 1-Clic (PC y Android USB-C OTG)
- **Catálogo verificado con SHA-256 en 1 clic (Firmware Oficial + los 3 mods):** instalá directamente sin descargar nada aparte:
  - **Goaltoday Custom Mod (`v0.8.4` · Jesús Serra):** 8 Escenas A–H + BASE, Footswitches SFU2, integración **FX Lab (`.fxlab`)**, **Drop Tune**, 32 NAMs A2 Lite, Dual Chain con Pan A/B, Delays L / L+R y Drum Live 1/16 conservando tus NAMs.
  - **GP Forge (`v53` · Neural-style):** 96 amps, pedales y reverbs (Neural DSP + Strymon BigSky + Cory Wong + 32 NAMs con 3-Band EQ), 8 Escenas A–H, 2° Efecto por slot, Split C/D y medición de DSP real.
  - **GP-Snap (`v1.0.0` · Groove Gurus):** 4 Escenas A–D con 4 CTRLs por escena, VU estéreo, bloques invitados y parche GSP1 verificado.
  - **Firmware Oficial Valeton (`V1.8.2`):** firmware original de fábrica.
  - **Imagen `.bin` personalizada:** flasheá cualquier `.bin` local (`tntexplosivesltd`, `dkzT`, etc.) con validación previa de cabecera `FRMW` y checksum.
- **Modo Update automático:** al presionar *Actualizar GP-200* tanto en PC como en Android por cable USB-C OTG, Live Studio envía la señal a la pedalera para que entre en Modo Update automáticamente y muestra barra de progreso en tiempo real con protocolo optimizado de alta velocidad.

### 6. Backups Unificados y Sincronización Privada con Google Drive (Paridad 100% PC ↔ Android)
- **Todo en un solo lugar (*Librería → Respaldos*):** historial en la nube, barra de almacenamiento usado en Google Drive y barra de progreso en vivo.
- **Identificación automática de firmware/mod:** cada archivo `.zip` o backup en la nube muestra la etiqueta del mod de origen (`GT`, `GPF`, `GPS`, `STOCK`, etc.) para que nunca mezcles rigs de distintos firmwares.
- **Paridad bidireccional completa PC ↔ Android:** un mismo backup `.zip` o en Google Drive guarda y restaura:
  - Los **256 presets** y **Escenas (`.gpscene`)**.
  - Los **32 slots NAM** (`.bin` y `.nam`), **20 slots User IR** (`.wav`) y **10 slots SnapTone** (`.clo`) con su mapa exacto de ranuras.
  - Tus **Ajustes Globales** (`globals.json`).
  - Tus **bibliotecas locales** de NAMs, IRs, **presets Guardados** (Offline + Nube + editados) y todas tus **Etiquetas**.
- **Privacidad 100% garantizada y sesión persistente:** Live Studio se conecta **directamente por HTTPS a tu propia cuenta de Google Drive** mediante OAuth 2.0 Desktop con PKCE en PC y Google Play Services nativo en Android, usando únicamente el permiso restringido `drive.file` (solo accede a la carpeta de backups que la propia app crea en tu Drive; no puede leer ningún otro archivo tuyo). No existe ningún servidor central ni intermediario, los tokens se guardan localmente (`chmod 600` en PC / `MODE_PRIVATE` en Android) y se revocan inmediatamente en Google al desconectar tu cuenta.

### 7. Global EQ, Footswitches, Drum Live y Personalización
- **Global EQ de 4 bandas**, **Footswitches (`FS1–FS8` Tap/Hold)**, **Pedal de Expresión**, **Looper**, **Afinador**, **Nivelador de Banco** (emparejá el volumen de los 4 slots `A–D` en vivo) y **Drum Live 1/16** con guardado directo en la GP-200.
- **Personalización en vivo:** Modo Oscuro / Claro, idioma (**Español**, **English**, **Português** — traducciones completas en PC y Android), estilo de perillas (*Hardware* / *Clásico*) y zoom de interfaz en escritorio.

---

## Compatibilidad de firmwares (Oficial + los 3 mods)

Live Studio detecta automáticamente qué firmware está corriendo en tu Valeton GP-200 y adapta controles, protocolos y catálogo al instante:

| Función | Stock (`V1.8.2`) | Goaltoday (`v0.8.4`) | GP Forge (`v53`) | GP-Snap (`v1.0.0`) | Otros mods (`.bin` local) |
|---|:---:|:---:|:---:|:---:|:---:|
| Edición en vivo de 11 bloques (+360 modelos) + Sliders EQ + AI Tone | Sí | Sí (+ FX Lab / Drop Tune) | Sí (96 modelos + 2° FX) | Sí | Sí |
| Carpeta unificada *Guardados*, detección GP-200 y Etiquetas | Sí | Sí | Sí | Sí | Sí |
| Organizador Drag & Drop + Menú contextual (Presets/Bancos) | Sí | Sí | Sí | Sí | Sí |
| Conversor offline `.nam` → **SnapTone (`.clo`)** + Cab IR | Sí | Sí | Sí | Sí | Sí |
| Capturas **NAM A2 Lite** (32 slots), **Dual Chain** y **Drum Live** | — | Sí | Sí (+ NAM 3-Band EQ) | — | Según mod |
| **Escenas (`A–H`)** y reordenamiento de Escenas | — | Sí (8 Escenas + SFU2) | Sí (8 Escenas) | Sí (4 Escenas + 4 CTRLs) | Según mod |
| Control Android (USB-C OTG, Tablet, Wi-Fi y Offline) | Sí | Sí | Sí | Sí | Sí |
| Backups completos Local `.zip` y Google Drive privado | Sí | Sí | Sí | Sí | Sí |
| Instalación 1-clic desde el Actualizador (PC y Android OTG) | 1 clic | 1 clic | 1 clic | 1 clic | Desde `.bin` local |

---

## Instrucciones de uso paso a paso

### Instalación rápida
- **Windows 10 / 11:** descargá y ejecutá **`Live-Studio-Windows-Setup.exe`**. Cuando salga una versión nueva, la app te avisa y se actualiza sola desde adentro.
- **macOS *(Apple Silicon M1+ e Intel)*:** descargá el `.dmg` para tu Mac, arrastrá **Live Studio** a *Aplicaciones* y en el primer inicio habilitalo en *Ajustes del Sistema → Privacidad y seguridad → Abrir igualmente* (o ejecutá `xattr -cr "/Applications/Live Studio.app"` en Terminal).
- **Linux (Arch / CachyOS / Ubuntu / Fedora):** instalá en una línea (crea ícono de menú y comando `live-studio`; usá `--uninstall` para quitarlo):
  ```bash
  curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh | bash
  ```
- **Android (Teléfono y Tablet):** descargá e instalá **`Live-Studio-Android.apk`** (habilitá *"Instalar apps desconocidas"* si Android lo solicita).

### Cómo conectar tu Valeton GP-200
1. **En PC (USB):** enchufá la GP-200 por USB y abrí **Live Studio**. La pedalera y su firmware/mod se detectan automáticamente.
2. **En Android sin PC (USB-C OTG):** conectá un cable/adaptador USB-C OTG entre tu teléfono/tablet y la GP-200, abrí la app, entrá a **Conectar → USB-C OTG** y aceptá el permiso USB de Android.
3. **En Android por Wi-Fi:** abrí Live Studio en tu PC, verificá la IP que figura en el panel de conexión remota (opcionalmente activá un PIN de 4 dígitos) y conectate desde Android en la misma red Wi-Fi o Hotspot.
4. **Sin pedalera (Modo Offline):** abrí la pestaña **Librería → Guardados** y tocá **＋ Nuevo** (o abrí cualquiera de tus presets sincronizados/descargados) para editarlo y guardarlo en `.prst`.

### Cómo usar "Guardados", Etiquetas y el Organizador
1. **Traer tus 256 presets de la GP-200:** en *Librería → Guardados*, tocá **Sincronizar GP-200**. Todos tus presets quedan disponibles offline en tu carpeta unificada (`~/Documentos/GP200/saved-presets` en PC).
2. **Etiquetar y filtrar:** tocá **＋ Etiqueta** en cualquier preset para asignarle estilos o crear tus propios tags; luego usá las píldoras superiores (`Todos · Offline · Nube · GP-200 · Pendientes`) y la barra de etiquetas para encontrar al instante lo que buscás.
3. **Editar y subir solo lo que cambió:** abrí un preset, modificalo y guardalo. Cuando conectes la GP-200, Live Studio marca automáticamente con **`● Cambios locales`** y habilita **`Subir a GP-200`** (donde podés probarlo en vivo sin sobrescribir o elegir el slot destino).
4. **Reorganizar bancos y presets:** en *Organizador*, arrastrá cualquier preset, banco o escena — o hacé **clic derecho** (PC) / tocá el menú del preset (Android) para elegir **Intercambiar / Copiar a / Mover a**, seleccionar origen y destino lado a lado y decidir si movés **con o sin Escenas**.

### Cómo cargar NAMs, SnapTones e IRs (y usar TONE3000)
1. Entrá a **NAM / Capturas** o **User IRs**.
2. **Desde archivos locales:** tocá **Importar `.nam` / `.clo` / `.wav`**. Si elegís un `.nam` y estás en Firmware Stock/GP-Snap (o elegís modo SnapTone), el conversor integrado lo convierte automáticamente a `.clo` (podés sumar un Cab IR `.wav` opcional) y lo sube al slot que elijas.
3. **Desde TONE3000:** navegá los tonos en tendencia directamente o pegá tu API Token personal en **Cuenta** para buscar dentro de la app, guardar el archivo en tu biblioteca offline o subirlo en 1 toque a un slot.
4. **Fijar slots para backup:** al subir un NAM/IR/SnapTone desde Live Studio, queda vinculado automáticamente a su slot (**Fijar slot**). Si cargaste algo antes con la app oficial, podés vincular manualmente el archivo a su slot desde la biblioteca para que entre en tu próximo respaldo.

### Cómo hacer Backups y sincronizar con Google Drive
1. Andá a **Librería → Respaldos**.
2. **Respaldo local `.zip`:** tocá **Exportar Rig Completo** para descargar un único `.zip` etiquetado con tu mod (`GT`, `GPF`, `GPS`, `STOCK`) que podés restaurar en cualquier PC o Android.
3. **Sincronización en Google Drive privado:** tocá **Conectar Google Drive**, iniciá sesión con tu cuenta de Google y presioná **Respaldar en la Nube**. Podés ver tu espacio disponible, conservar historial de respaldos y restaurar todo (o elegir qué restaurar: presets, escenas, NAMs, IRs, SnapTones o globales) desde tu PC o desde tu teléfono con la misma cuenta.

### Cómo actualizar o cambiar el firmware de tu GP-200
1. Hacé un **Backup completo** antes de flashear.
2. En PC (USB) o Android (USB-C OTG), entrá a la pestaña **Firmware**.
3. Elegí la tarjeta deseada (**Goaltoday v0.8.4**, **GP Forge v53**, **GP-Snap v1.0.0**, **Stock V1.8.2** o **`.bin` local**).
4. Presioná **Actualizar GP-200**: Live Studio valida la firma SHA-256, pone la pedalera en Modo Update automáticamente y muestra la barra de progreso hasta completar el flasheo y reiniciar. *No desconectes el cable hasta que termine al 100%.*

<details>
<summary><strong>Atajos útiles en PC</strong></summary>
<br/>

**Atajos en escritorio:**
- `Espacio`: Tap Tempo en vivo.
- `Ctrl + K`: Buscador rápido de presets (`01-A`–`64-D`), bloques o modelos.
- `Ctrl + Z` / `Ctrl + Y`: Deshacer / Rehacer cambios.
- `Ctrl + S`: Guardar preset en la GP-200 o en *Guardados*.
- **Doble clic** en cualquier perilla/slider: volver al valor por defecto · **Rueda del mouse**: ajuste fino.
- **Clic derecho** sobre un preset en *Organizador*: abrir ventana de Intercambiar / Copiar / Mover.

</details>

---

## Historial de cambios

### v2.1.0 *(estable · build 128)*
- **Compatibilidad total con los 3 mods + Stock (Actualizador 1-clic en PC y Android USB-C OTG):** soporte completo e instalación 1-clic verificada por SHA-256 para **Goaltoday v0.8.2**, **GP Forge v21**, **GP-Snap v1.0.0** y **Firmware Oficial Valeton V1.8.2** (además de `.bin` locales), con entrada automática a Modo Update y barra de progreso en vivo.
- **Carpeta Unificada "Guardados" + Sincronización inteligente + Etiquetas + Organizador contextual (PC y Android):** presets Offline, Nube y GP-200 en una sola vista sin duplicados, detección exacta de cambios por hash de parámetros y cadena (`✓ En GP-200` vs `● Cambios locales`), subida directa por **USB-OTG** desde Android sin PC, sistema completo de Etiquetas y ventana de Intercambiar/Copiar/Mover (con o sin Escenas) desde clic derecho / menú contextual.
- **Google Drive 100% privado con sesión persistente y paridad total PC ↔ Android:** login **OAuth 2.0 Desktop PKCE** en PC (con `refresh_token` permanente y marca **Live Studio**), historial de 5 copias con etiquetas de mod (`GT`, `GPF`, `GPS`, `STOCK`), barra de almacenamiento usado en Drive, y respaldo/restauración completa de los 256 presets, escenas, 32 slots NAM, 20 User IRs, 10 SnapTones, globales, bibliotecas locales y etiquetas.
- **Ventana nativa sin bordes en PC (Windows, macOS y Linux):** cabecera integrada sin barra blanca de Windows, Editor ajustado al viewport sin recortes, instalador de Windows con detección e instalación/actualización automática de **Microsoft Edge WebView2 Runtime `>= 110`** (con soporte para equipos/VMs sin GPU 3D), y marca unificada **Live Studio** con ícono nativo en GNOME/Linux.
- **Android pulido para Teléfono (`360px`+) y Tablet:** diseño adaptativo con barra lateral (`Side Rail`) en tablets, selector visual de Familia y Efectos en grilla (2 columnas en teléfono, 3 en tablet), arrastre fluido de bloques con auto-scroll en bordes, **sliders verticales en bloques EQ**, TONE3000 funcional en Android, traducciones completas al Español, Inglés y Portugués, y Cloud OTA directo desde CDN sin límites de tasa.
- **Verificación visual y de hardware de punta a punta:** auditado en vivo con GP-200 real + pruebas visuales en 6 resoluciones (PC, teléfono y tablet, modo oscuro y claro), con `0` errores de consola/CORS y paridad total con los protocolos de Goaltoday (`0.8.2`).

### v2.0.0 *(estable)*
- **Conversor nativo offline NAM → SnapTone (`.clo`) y NAM A2 Lite (PC y Android)** con opción de embeber Cab IR `.wav` y subida directa a los 10 slots SnapTone o 32 slots NAM A2 Lite.
- **Control total desde Android por cable USB-C OTG (sin PC):** NAMs, User IRs, TONE3000, Drum Live 1/16, Escenas, Dual Chain, Organizador y Nivelador de Banco.
- **Bóveda Offline, Centro de Compartir universal y Modo Escenario** con afinador real y Candado de Escenario.

<details>
<summary><strong>Ver historial de versiones anteriores (v1.9.0 · v1.8.2)</strong></summary>
<br/>

#### v1.9.0 (build 64)
- Nuevo **Global EQ de 4 bandas** en PC y Android.
- Corrección crítica de conexión en Windows 64-bit y soporte completo de **Dual Chain** en Android.
- Conexión directa por cable **USB-C OTG** mejorada en Android con Ajustes Globales, EQ, Footswitches y Ritmos.

#### v1.8.2 (build 40)
- Soporte completo para **Goaltoday Mod v0.8.1**: editor de ritmos **Drum Live** con guardado directo en la pedalera.
- Correcciones de estabilidad en Windows, copias de seguridad y sesiones largas por USB-C OTG.

</details>

---

## Agradecimientos, comunidad y licencia

> [!NOTE]
> **Agradecimiento especial a Jesús Serra ([Goaltoday](https://github.com/Goaltoday)):** gracias por compartir abiertamente sus protocolos, documentación e ingeniería inversa de la Valeton GP-200 y de sus mods (`MX42 / MX43`). Su aporte generoso a la comunidad hizo posible la integración profunda de Escenas, Dual Chain, Drum Live, NAM A2 Lite, Global EQ, afinador y la compatibilidad precisa con firmwares personalizados dentro de Live Studio.

- **Comunidad de firmwares y ecosistema GP-200:** agradecimiento también a los creadores y colaboradores de **GP Forge**, **GP-Snap (Groove Gurus)**, **tntexplosivesltd**, **dkzT**, **VLTN-Tone-Studio**, **Neural Amp Modeler (NAM)** y **TONE3000**, y a todos los músicos que prueban, reportan ideas y ayudan a mejorar la herramienta.
- **Reportar errores o sugerir funciones:** [Abrir Issue en GitHub](https://github.com/copperchain-labs/Live-Studio/issues/new/choose) · [Ver Issues activos](https://github.com/copperchain-labs/Live-Studio/issues)
- **Apoyar el proyecto (100% gratuito para músicos):** [Gumroad (USD)](https://copperchain.gumroad.com/l/Live-Studio) · [Cafecito (ARS)](https://cafecito.app/copperchain)
- **Licencia:** software privativo gratuito bajo **[Licencia Privativa (All Rights Reserved)](LICENSE)**. *Proyecto independiente, no afiliado ni respaldado por Valeton / Hotone.*

---

## Descargas · Última Release y Canal DEV

| Canal | Versión actual | Windows 10/11 (`.exe`) | macOS *(Apple Silicon / Intel)* | Android (`.apk`) | Linux |
|---|---|---|---|---|---|
| **Estable (Recomendada)** | **v2.1.0** *(build 142)* | [Live-Studio-Windows-Setup.exe](https://github.com/copperchain-labs/Live-Studio/releases/latest/download/Live-Studio-Windows-Setup.exe) | [Apple Silicon (M1+)](https://github.com/copperchain-labs/Live-Studio/releases/latest/download/Live-Studio-macOS-AppleSilicon.dmg) · [Intel](https://github.com/copperchain-labs/Live-Studio/releases/latest/download/Live-Studio-macOS-Intel.dmg) | [Live-Studio-Android.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android.apk) | `curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh \| bash` |
| **DEV (En desarrollo)** | **v2.1.0** *(build 142)* | [Live-Studio-Windows-Setup-dev.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup-dev.exe) | — | [Live-Studio-Android-dev.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android-dev.apk) | `curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh \| bash` |

- **Última Release en GitHub:** [Live Studio v2.1.0 (Releases)](https://github.com/copperchain-labs/Live-Studio/releases/latest)
- **Portal oficial de descargas:** [copperchain-labs.github.io](https://copperchain-labs.github.io/)
