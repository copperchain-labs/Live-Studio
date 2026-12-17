<p align="center">
  <img src="web/icon.svg" alt="Live Studio" width="88" height="88" />
</p>

<h1 align="center">Live Studio</h1>

<p align="center">
  <strong>Editor de escritorio (Windows y Linux) + App Android nativa para la pedalera Valeton GP-200.</strong><br/>
  Compatible con <strong>Firmware Original (Stock)</strong> y los mods comunitarios <strong>Goaltoday (MX42 / MX43)</strong>, <strong>GP Forge</strong>, <strong>GP-Snap (Groove Gurus)</strong>, <strong>tntexplosivesltd</strong> y <strong>dkzT</strong>.
</p>

<p align="center">
  <a href="#descargas--última-release-y-último-build-dev">
    <img src="https://img.shields.io/badge/Descargar-Estable_%C2%B7_DEV-D71921?style=for-the-badge&logo=githubpages&logoColor=white" alt="Descargar Live Studio" />
  </a>
  <a href="https://github.com/copperchain-labs/Live-Studio/releases/latest">
    <img src="https://img.shields.io/badge/Release-v1.9.0-10b981?style=for-the-badge" alt="Release v1.9.0" />
  </a>
  <a href="https://copperchain-labs.github.io/downloads/Live-Studio-Android-dev.apk">
    <img src="https://img.shields.io/badge/DEV-build_89-f59e0b?style=for-the-badge" alt="Build DEV 89" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Licencia-GPL--3.0-2563eb?style=for-the-badge" alt="Licencia GNU GPL v3.0" />
  </a>
  <img src="https://img.shields.io/badge/Plataformas-Windows_%C2%B7_Linux_%C2%B7_Android-0ea5e9?style=for-the-badge" alt="Windows · Linux · Android" />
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
| Edición en vivo de los 11 bloques de efectos (+360 modelos) | Sí | Sí | Sí (+72 extra) | Sí | Sí |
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

### v1.9.0 · build 89 *(canal `dev`)*
- **Reconocimiento de firmware mejorado y compatibilidad total con todos los mods (PC y Android USB-C OTG / Wi-Fi)**: detección con reintento inteligente al conectar la GP-200 para no caer nunca en falso «Stock» si el pedal está ocupado, identificación exacta de generación de **Goaltoday (`v0.8.1+` con Drum Live / `v0.8.0` / `v0.7.x`)**, **GP Forge**, **GP-Snap** (corrigiendo el toggle de escenas por cable USB-C OTG) y **Stock / mods comunitarios** (manteniendo accesibles **SnapTone**, **Conversor NAM → SnapTone** y **TONE3000**).
- **Actualizador de Mod Goaltoday corregido (`v0.8.1` con Drum Live 1/16 siempre disponible)**: reparado el error que podía instalar la versión anterior (`v0.8.0` sin Drum Live) cuando GitHub limitaba las consultas automáticas. Ahora Live Studio detecta e instala siempre la versión más reciente (`Custom0.8.1.html`) preservando tus capturas NAM.
- **Sincronización de Bóveda por tramos + Backup NAM por USB-C OTG + calibración A2 Lite**: «Mi GP-200 Guardada» ahora sincroniza en bloques con barra de progreso real, botón **Cancelar** y limpieza automática de escenas o NAMs borrados; en Android por cable USB-C ya podés respaldar todos tus NAMs en `.zip` y cargar archivos `.nam`, `.clo` y `.wav` guardados en el teléfono en 1 toque; además corregimos la nivelación de ganancia 1:1 al convertir capturas a **NAM A2 Lite**.
- **Modo Claro con acento Negro restaurado + capturas actualizadas**: recuperado el acento **negro sólido** en botones activos y pestañas del Modo Claro en PC y Android (manteniendo **plata cepillado** en Modo Oscuro y los acentos **cobre** y **verde esmeralda**), y renovadas todas las capturas del repositorio y del portal oficial.

### v1.9.0 · build 88 *(canal `dev`)*
- **Editor limpio y Ritmos completo en Global → Ritmos (Android USB-C OTG, Wi-Fi y PC)**: quitado el botón superpuesto de Ritmos de la barra del Editor en Android (recuperando el diseño limpio sin solapes incluso en pantallas angostas y ocultando controles exclusivos de hardware en Modo Offline), corregido el guardado de golpes en el editor **Drum Live 1/16**, agregado selector de **compás y cantidad de compases** en Android (en paridad total con PC) y sumado soporte nativo de **Drum Live 1/16** por cable **USB-C OTG**.
- **Estética Plata con acentos Cobre y Verde esmeralda + chequeo de skins (PC y Android)**: toda la interfaz adopta un acabado **plata cepillado** limpio en modo oscuro y claro, reservando **cobre** para Guardar, posición del preset, Escenario, insignias y Rama B, y **verde esmeralda** para estados vivos (bloques activos, DSP OK, conectado, sincronizado y reproducción), además de corregir los rieles de perillas en skins oscuras bajo modo claro y reparar las reglas de modo claro en PC.
- **Correcciones clave de estabilidad en PC y Android**: reparado el respaldo automático del conversor offline de capturas NAM en celulares Android estrictos, corregido el compartir escenas desde la Bóveda offline en Android, protegido el archivo de la Bóveda contra escrituras simultáneas, limpiados los nombres con `/` o `:` al exportar packs `.zip`, restaurado el slot original al exportar escenas de otros presets y evitado el rebote visual al mover perillas por cable USB-C OTG.

### v1.9.0 · build 87 *(canal `dev`)*
- **Corrección al volver a `BASE` en Escenas (PC y Android USB-C OTG / Wi-Fi)**: ahora volver a `BASE` desde cualquier escena (`A / B / C / D`) reintenta automáticamente si la GP-200 está ocupada y cuenta con respaldo garantizado para que nunca falle en vivo ni en Modo Escenario.
- **Nuevo acabado metálico Aluminio (PC y Android)**: desde Personalización ahora podés alternar al instante entre **Cobre** y **Aluminio** en toda la aplicación (tanto en modo oscuro como en modo claro).
- **Vista Dual Chain mejorada y acceso rápido a Ritmos en Android**: agregado diagrama visual en vivo de rutas paralelas (`PRE` → `Rama A / Rama B` → `POST`) tocando cualquier bloque, botón de acceso rápido **Ritmos** directo en la barra del Editor, lista completa de los 100 patrones siempre disponible y soporte de Drum Live mejorado.

### v1.9.0 · build 86 *(canal `dev`)*
- **Interfaz Android renovada y mucho más armónica (especialmente Modo Offline y Librería)**: rediseñada por completo la barra del Editor Offline (con botón Compartir integrado), unificada la pestaña **Librería → Offline** con encabezados limpios e íconos consistentes entre **Mi GP-200 Guardada** y **Mis Presets Offline**, alineado el encabezado del **Organizador de Bancos** y armonizados los colores de controles, botones activos, deslizadores y tarjetas en toda la app móvil (modo oscuro y claro).

### v1.9.0 · build 85 *(canal `dev`)*
- **Mi GP-200 Guardada (Bóveda Offline en PC y Android)**: sincronizá una vez tus presets, escenas, capturas NAM e IRs de la pedalera y llevalos guardados dentro de la app para poder editarlos y compartirlos (presets, bancos, packs con escenas, capturas e IRs) desde cualquier lugar sin necesidad de tener la GP-200 enchufada.
- **Estética renovada y unificada en toda la app (PC y Android)**: tarjetas, pestañas, botones principales, campos de texto y paneles actualizados con la misma identidad visual limpia de la ventana de Compartir, tanto en modo oscuro como en modo claro.
- **Menú de Compartir más directo**: simplificado a las opciones realmente útiles — **Preset (`.prst`)**, **Pack Preset + Escenas (`.gp200pack.zip`)** y **Banco completo (`.zip`)**, quitando el botón redundante de escenas sueltas.

### v1.9.0 · build 84 *(canal `dev`)*
- **Selector de Compartir renovado y contextual (PC y Android)**: ahora el botón **Compartir** del Editor abre el centro universal con todas las categorías, mientras que los botones de **Librería**, **Offline**, **Capturas** e **IRs** abren directamente enfocados en su propia sección sin pestañas sobrantes, con tarjetas seleccionables, buscador y contador de elementos.

### v1.9.0 · build 83 *(canal `dev`)*
- **Nuevo menú de Compartir completo (PC y Android)**: desde el botón Compartir del Editor ahora podés elegir entre compartir el **preset actual (`.prst`)**, sus **escenas (`.gpscene`)**, el **banco completo** (`A–D` + escenas en `.zip`) o el **pack completo (`.gp200pack.zip`)**.
- **Compartir con selección múltiple en Librería, Capturas e IRs (PC y Android)**: agregado el botón **Compartir** en Librería de Presets, Presets Offline, Capturas (NAM / SnapTone) y Cabinas User IR para tildar varios presets, bancos, escenas, capturas o IRs y exportarlos o enviarlos todos juntos en un solo archivo (funciona por USB en PC, Wi-Fi y directo por cable USB-C OTG en Android).

### v1.9.0 · build 82 *(canal `dev`)*
- **Corrección crítica en PC (Windows y Linux) del Nivelador de Banco y Exportar Pack**: solucionado el error por el cual el Nivelador de Banco y la exportación de packs con escenas podían leer datos de demostración o fallar al guardar el volumen con la GP-200 real conectada; también se amplió el margen de espera al mover bancos completos con escenas.
- **Conversor NAM compatible con todos los celulares Android**: añadido respaldo automático para que la conversión offline de `.nam` a SnapTone (`.clo`) y NAM A2 Lite funcione incluso en teléfonos con restricciones de seguridad internas, además de proteger el conversor durante actualizaciones rápidas y habilitar la conversión automática al instalar capturas desde TONE3000 por Wi-Fi.
- **Sincronización en vivo y avisos más completos en Android**: al pisar escenas o ajustar perillas en la GP-200 conectada por cable USB-C, el celular refleja ahora tanto las escenas como los parámetros; el aviso de NAM o User IR faltante funciona desde el arranque sin abrir antes la pestaña de capturas, y compartir backups o packs grandes es más estable en Android 13–15.

### v1.9.0 · build 81 *(canal `dev`)*
- **Conversor nativo offline NAM → SnapTone GP-200 (`.clo`) y NAM A2 Lite en Android y PC**: convertí cualquier captura `.nam` (estándar o A2) directo desde el celular o la computadora sin depender de internet ni herramientas externas, con opción de embeber un Cab IR `.wav` al crear SnapTone, guardar el archivo o subirlo al instante a los 10 slots **SnapTone** (`AMP 1–5` / `DST 1–5`) o a los 32 slots **NAM A2 Lite** de la GP-200 (por USB-C OTG, Wi-Fi o USB en PC).
- **Instalación automática desde TONE3000**: al elegir una captura de TONE3000 en Android o PC, si elegís un slot SnapTone o bajás una captura estándar para un slot NAM, Live Studio la convierte automáticamente antes de cargarla en la pedalera.
- **Pantalla de inicio más ordenada en Android**: barra de herramientas del Editor simplificada en una sola fila y menú limpio de Compartir (`.prst` / Pack `.zip`) junto al botón de guardar, además de unificar toda la app con íconos propios sin emojis sueltos.

### v1.9.0 · build 80 *(canal `dev`)*
- **Cambio de presets súper fluido en toda la app Android (USB-C OTG y Wi-Fi)**: ahora al tocar rápido `◀ / ▶`, los botones `A / B / C / D` o el cajón de presets (tanto en el Editor como en Modo Escenario), la app salta directo al preset final sin trabarse ni perder toques, con cola ordenada y verificación de respuesta en la GP-200.
- **Corrección completa de estabilidad y funciones en Android**: solucionado el compartir copias de seguridad `.zip` y packs `.gp200pack.zip` por USB-C OTG, compatibilidad para abrir `.gp200pack.zip` desde WhatsApp/Archivos, preservación de capturas NAM al compartir o importar `.prst`, botón Atrás respetando el Candado de Escenario y ventanas abiertas, Nivelador de Banco sin borrar ajustes al audicionar presets, guardado estable en Modo Demo, Deshacer / Rehacer y A/B precisos, auto-scroll en el Organizador y mejoras internas de conexión USB-C, afinador y servicio Wi-Fi en segundo plano.

### v1.9.0 · build 79 *(canal `dev`)*
- **Cambio de Escenas y Presets mucho más rápido en Modo Escenario (Android)**: optimizamos la comunicación al cambiar entre `BASE`, `A / B / C / D` y presets en Modo Escenario (tanto por cable USB-C OTG como por Wi-Fi), reduciendo notablemente la demora en vivo.
- **TONE3000, renombrado NAM, Escenas en Organizador y Backups directo por cable USB-C OTG (sin PC)**: en Android conectado directo a la GP-200 por cable ya podés buscar e instalar amplis NAM A2 Lite e IRs desde TONE3000, renombrar slots NAM, mover Escenas junto con tus presets/bancos al reorganizar y crear copias de seguridad `.zip` del banco actual o de los 256 presets.
- **Nivelador rápido de volumen por Banco (`A · B · C · D`) en PC y Android**: emparejá el volumen de salida de los 4 presets de cualquier banco en una sola pantalla, escuchando cada preset en vivo y guardando los cambios en un toque.
- **Packs completos para compartir (`.gp200pack.zip`)**: exportá y compartí un preset junto con todas sus Escenas en un solo archivo `.zip` listo para pasar por WhatsApp e importar directo en PC o Android.
- **Seguridad y estabilidad en PC y Android**: opción para exigir PIN de 4 dígitos en redes Wi-Fi compartidas, verificación de integridad al descargar actualizaciones en Android, Deshacer / Rehacer y Comparador A/B completos en PC (incluyendo volumen, tempo, nombre y Dual Chain) y mayor estabilidad al desconectar o cerrar la app en Windows 11.

### v1.9.0 · build 78 *(canal `dev`)*
- **Subida directa de NAM e IRs desde el celular por cable USB-C (sin PC)**: ya podés cargar tus archivos `.nam` (NAM A2 Lite) y User IRs `.wav` directo a la memoria de la GP-200 desde Android conectado por cable OTG, además de renombrar o limpiar slots de User IR.
- **Edición rápida y Candado en Modo Escenario (Android)**: mantené presionado cualquier bloque de efecto en Modo Escenario para ajustar sus parámetros en vivo sin salir de la pantalla, y activá el candado de escenario para evitar toques accidentales durante un show.
- **Sincronización en vivo por USB-C, captura de escenas y aviso de cambios sin guardar**: al pisar footswitches en la pedalera conectada por cable, el celular refleja el cambio automáticamente; en Android podés mantener presionado `A / B / C / D` en Modo Escenas para capturar el sonido actual, y tanto en PC como en Android tenés indicador de cambios sin guardar, botón **Revertir**, confirmación antes de sobrescribir la memoria y aviso si un preset usa un NAM o User IR vacío.
- **Correcciones clave de estabilidad en PC y Android**: solucionados los faders del ecualizador gráfico y el aviso de actualizaciones en PC, el Organizador ahora queda completamente oculto en Nube y Backups, arreglados **Deshacer / Rehacer**, **Comparador A/B** y la conexión Wi-Fi en segundo plano en Android, y corregido el guardado de escenas al mover presets o bancos.

### v1.9.0 · build 77 *(canal `dev`)*
- **Cambio de escenas más estable en Modo Escenario**: ahora los toques rápidos entre `BASE` y `A / B / C / D` se procesan en orden sin perder pulsaciones ni volver atrás, con reintento automático si la GP-200 está ocupada.
- **Modo Preset con botones `A / B / C / D` y flechas en Android**: al cambiar a Modo Preset (en Modo Escenario, en el editor principal y en Firmware Stock), `A / B / C / D` cambian los 4 presets del banco actual y `◀ / ▶` pasan de banco en banco; en Modo Escenas cambian escenas y pasan de preset en preset.
- **Afinador instantáneo y mejoras en PC**: corregida la demora al desactivar el afinador de la GP-200 (USB-C OTG y Wi-Fi); en PC, el Organizador ahora aparece solo dentro de **"En tu GP-200"** y al hacer clic en un preset lo escuchás sin salir de la pantalla de organización (doble clic para ir al Editor).
- **Incluye todo lo del build 75**: organizador arrastrando y soltando de presets, bancos y escenas con respaldo automático y Deshacer, importación directa desde WhatsApp/Telegram/Archivos a cada librería, conexión Wi-Fi estable en segundo plano e instalador automático de actualizaciones en Android.

### v1.9.0 · build 70 + Fix Windows *(estable)*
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

| Canal | Versión actual | Windows 10/11 (`.exe`) | Android (`.apk`) | Linux |
|---|---|---|---|---|
| **Estable (Recomendada)** | **v1.9.0** *(build 70 + Fix Windows)* | [Live-Studio-Windows-Setup.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup.exe) | [Live-Studio-Android.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android.apk) | `curl -fsSL https://copperchain-labs.github.io/downloads/install_linux.sh \| bash` |
| **DEV (En desarrollo)** | **v1.9.0** *(build 89)* | [Live-Studio-Windows-Setup-dev.exe](https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup-dev.exe) | [Live-Studio-Android-dev.apk](https://copperchain-labs.github.io/downloads/Live-Studio-Android-dev.apk) | `git clone -b dev https://github.com/copperchain-labs/Live-Studio.git` |

- **Última Release en GitHub:** [Live Studio v1.9.0 (Releases)](https://github.com/copperchain-labs/Live-Studio/releases/latest)
- **Portal oficial de descargas:** [copperchain-labs.github.io](https://copperchain-labs.github.io/)
