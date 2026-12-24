/* Live Studio Unified 3-Language UI Translator (ES / EN / PT) */
(function () {
  const LANG_KEY = "gp200_lang_v1";

  // Canonical Spanish -> [English, Português]
  const DICT = {
    // Topbar & Navigation
    "Editor": ["Editor", "Editor"],
    "Global": ["Global", "Global"],
    "NAM": ["NAM", "NAM"],
    "Librería": ["Library", "Biblioteca"],
    "Studio": ["Studio", "Estúdio"],
    "Offline": ["Offline", "Offline"],
    "OTA": ["OTA", "OTA"],
    "Conectar": ["Connect", "Conectar"],
    "Reconectar": ["Reconnect", "Reconectar"],
    "Desconectado": ["Disconnected", "Desconectado"],
    "Conectando...": ["Connecting...", "Conectando..."],
    "Conectado": ["Connected", "Conectado"],
    "Volver": ["Back", "Voltar"],
    "‹ Volver": ["‹ Back", "‹ Voltar"],

    // Preset & Scenes Bar
    "NOMBRE": ["NAME", "NOME"],
    "Nombre": ["Name", "Nome"],
    "VOL": ["VOL", "VOL"],
    "BPM": ["BPM", "BPM"],
    "TAP": ["TAP", "TAP"],
    "ESCENAS": ["SCENES", "CENAS"],
    "Escenas": ["Scenes", "Cenas"],
    "BASE": ["BASE", "BASE"],
    "Modo Preset": ["Preset Mode", "Modo Preset"],
    "Modo Escenas": ["Scene Mode", "Modo Cenas"],
    "Guardar": ["Save", "Salvar"],
    "Guardar en GP-200": ["Save to GP-200", "Salvar na GP-200"],
    "GUARDAR EN GP-200": ["SAVE TO GP-200", "SALVAR NA GP-200"],
    "Exportar": ["Export", "Exportar"],
    "Importar": ["Import", "Importar"],
    "BORRADOR OFFLINE": ["OFFLINE DRAFT", "RASCUNHO OFFLINE"],
    "Nuevo preset sin guardar": ["Unsaved new preset", "Novo preset não salvo"],
    "MODO OFFLINE · PRESET LOCAL": ["OFFLINE MODE · LOCAL PRESET", "MODO OFFLINE · PRESET LOCAL"],
    "Sin guardar": ["Unsaved", "Não salvo"],
    "Guardado local": ["Saved locally", "Salvo localmente"],
    "En PC": ["On PC", "No PC"],

    // Signal Chain & Inspector
    "CADENA DE SEÑAL": ["SIGNAL CHAIN", "CADEIA DE SINAL"],
    "Cadena de Señal": ["Signal Chain", "Cadeia de Sinal"],
    "Copiar": ["Copy", "Copiar"],
    "COPIAR": ["COPY", "COPIAR"],
    "Pegar": ["Paste", "Colar"],
    "PEGAR": ["PASTE", "COLAR"],
    "Ficha": ["Info", "Ficha"],
    "ACTIVO": ["ACTIVE", "ATIVO"],
    "BYPASS": ["BYPASS", "BYPASS"],
    "ON": ["ON", "ON"],
    "OFF": ["OFF", "OFF"],
    "Seleccioná un bloque": ["Select a block", "Selecione um bloco"],
    "Sin perillas editables": ["No editable knobs", "Sem knobs editáveis"],
    "Este bloque no tiene parámetros editables (o está en NONE).": [
      "This block has no editable parameters (or is set to NONE).",
      "Este bloco não possui parâmetros editáveis (ou está em NONE).",
    ],

    // Firmware v0.8 (Pan A/B, CHAIN + FX Loop, NAM Rename & Backup)
    "Aplicar CHAIN + FX": ["Apply CHAIN + FX", "Aplicar CHAIN + FX"],
    "MODO LOOP": ["LOOP MODE", "MODO LOOP"],
    "Solo CHAIN (FX Loop apagado)": ["CHAIN only (FX Loop off)", "Apenas CHAIN (FX Loop desligado)"],
    "CHAIN + FX Loop · Serie": ["CHAIN + FX Loop · Series", "CHAIN + FX Loop · Série"],
    "CHAIN + FX Loop · Paralelo": ["CHAIN + FX Loop · Parallel", "CHAIN + FX Loop · Paralelo"],
    "↑ SEND (GRUPO / POS.)": ["↑ SEND (GROUP / POS.)", "↑ SEND (GRUPO / POS.)"],
    "↓ RETURN (GRUPO / POS.)": ["↓ RETURN (GROUP / POS.)", "↓ RETURN (GRUPO / POS.)"],
    "Permite usar Dual Chain y el Loop de Efectos físico al mismo tiempo (requiere Dual Chain activo).": [
      "Allows using Dual Chain and the physical FX Loop at the same time (requires Dual Chain enabled).",
      "Permite usar Dual Chain e o FX Loop físico ao mesmo tempo (requer Dual Chain ativo).",
    ],
    "Slots NAM GP-200": ["GP-200 NAM Slots", "Slots NAM GP-200"],
    "Mis NAMs (GP-200 & PC)": ["My NAMs (GP-200 & PC)", "Meus NAMs (GP-200 & PC)"],
    "Cabinas IR (.wav · 01–20)": ["IR Cabinets (.wav · 01–20)", "Gabinetes IR (.wav · 01–20)"],
    "Explorar TONE3000": ["Explore TONE3000", "Explorar TONE3000"],
    "Respaldar GP-200": ["Backup GP-200", "Backup GP-200"],
    "Respaldar todos (.zip)": ["Backup all (.zip)", "Backup de todos (.zip)"],
    "↻ Leer 32 slots": ["↻ Read 32 slots", "↻ Ler 32 slots"],
    "SLOT SELECCIONADO": ["SELECTED SLOT", "SLOT SELECIONADO"],
    "NUEVO NOMBRE (1–16 ASCII)": ["NEW NAME (1–16 ASCII)", "NOVO NOME (1–16 ASCII)"],
    "Renombrar slot": ["Rename slot", "Renomear slot"],
    "Renombrar": ["Rename", "Renomear"],
    "⬇ Exportar .bin": ["⬇ Export .bin", "⬇ Exportar .bin"],
    "Leé los 32 slots instalados, renombrá capturas directo en la pedalera o hacé un respaldo completo (.zip / .bin).": [
      "Read all 32 installed slots, rename captures directly on the pedal or make a complete backup (.zip / .bin).",
      "Leia os 32 slots instalados, renomeie capturas direto na pedaleira ou faça um backup completo (.zip / .bin).",
    ],
    "Tocá «Leer 32 slots» para consultar los modelos NAM cargados en la GP-200.": [
      "Click «Read 32 slots» to inspect the NAM models loaded on the GP-200.",
      "Clique em «Ler 32 slots» para consultar os modelos NAM carregados na GP-200.",
    ],

    // Gear Info
    "FICHA TÉCNICA · EMULACIÓN": ["TECH SHEET · EMULATION", "FICHA TÉCNICA · EMULAÇÃO"],
    "SONORIDAD": ["TONE CHARACTER", "SONORIDADE"],
    "USO IDEAL": ["IDEAL USE", "USO IDEAL"],
    "TIP PRÁCTICO": ["PRO TIP", "DICA PRÁTICA"],

    // Personalization Modal
    "Personalización": ["Personalization", "Personalização"],
    "PERSONALIZACIÓN UNIFICADA": ["UNIFIED PERSONALIZATION", "PERSONALIZAÇÃO UNIFICADA"],
    "Apariencia, Pedales y Perillas": ["Appearance, Pedals & Knobs", "Aparência, Pedais e Knobs"],
    "MODO VISUAL": ["DISPLAY MODE", "MODO VISUAL"],
    "1. MODO VISUAL": ["1. DISPLAY MODE", "1. MODO VISUAL"],
    "Eliminar preset guardado": ["Delete saved preset", "Excluir preset salvo"],
    "Eliminar preset descargado": ["Delete downloaded preset", "Excluir preset baixado"],
    "Eliminar preset": ["Delete preset", "Excluir preset"],
    "Elegí tema, idioma, pedales y perillas — todo se aplica en vivo.": [
      "Choose theme, language, pedals & knobs — changes apply live.",
      "Escolha tema, idioma, pedais e knobs — tudo aplica ao vivo.",
    ],
    "Restablecer": ["Reset", "Redefinir"],
    "TEMA VISUAL": ["VISUAL THEME", "TEMA VISUAL"],
    "COLOR Y AMBIENTE (20 ESTILOS · GLASS)": ["COLOR & MOOD (20 STYLES · GLASS)", "COR E AMBIENTE (20 ESTILOS · GLASS)"],
    "1. COLOR Y AMBIENTE (20 ESTILOS · GLASS)": ["1. COLOR & MOOD (20 STYLES · GLASS)", "1. COR E AMBIENTE (20 ESTILOS · GLASS)"],
    "Oscuro": ["Dark", "Escuro"],
    "Claro": ["Light", "Claro"],
    "1. TEMA VISUAL (20 ESTILOS)": ["1. VISUAL THEME (20 STYLES)", "1. TEMA VISUAL (20 ESTILOS)"],
    "20 ESTILOS · GLASS": ["20 STYLES · GLASS", "20 ESTILOS · GLASS"],
    "IDIOMA": ["LANGUAGE", "IDIOMA"],
    "IDIOMA / LANGUAGE / IDIOMA": ["LANGUAGE", "IDIOMA"],
    "IDIOMA (ES / EN / PT)": ["LANGUAGE (ES / EN / PT)", "IDIOMA (ES / EN / PT)"],
    "ESTILO DE PEDALES": ["PEDAL STYLE", "ESTILO DOS PEDAIS"],
    "2. ESTILO DE PEDALES EN LA CADENA": ["2. PEDAL CHAIN STYLE", "2. ESTILO DOS PEDAIS NA CADEIA"],
    "ESTILO DE PERILLAS (KNOBS)": ["KNOB STYLE", "ESTILO DOS KNOBS"],
    "3. ESTILO DE PERILLAS": ["3. KNOB STYLE", "3. ESTILO DOS KNOBS"],
    "Anillo LED": ["LED Ring", "Anel LED"],
    "Hardware": ["Hardware", "Hardware"],
    "Clásico": ["Classic", "Clássico"],
    "TAMAÑO DE INTERFAZ (ZOOM PC)": ["INTERFACE SIZE (PC ZOOM)", "TAMANHO DA INTERFACE (ZOOM PC)"],
    "Achicar interfaz (Ctrl -)": ["Shrink interface (Ctrl -)", "Diminuir interface (Ctrl -)"],
    "Agrandar interfaz (Ctrl +)": ["Enlarge interface (Ctrl +)", "Aumentar interface (Ctrl +)"],
    "Tamaño normal (Ctrl 0)": ["Normal size (Ctrl 0)", "Tamanho normal (Ctrl 0)"],

    // Global Settings & I/O
    "Ajustes Globales": ["Global Settings", "Ajustes Globais"],
    "AJUSTES GLOBALES": ["GLOBAL SETTINGS", "AJUSTES GLOBAIS"],
    "Entrada y Salida": ["Input & Output", "Entrada e Saída"],
    "ENTRADA Y SALIDA": ["INPUT & OUTPUT", "ENTRADA E SAÍDA"],
    "Volumen Maestro": ["Master Volume", "Volume Master"],
    "Nivel de Entrada": ["Input Level", "Nível de Entrada"],
    "Modo de Entrada": ["Input Mode", "Modo de Entrada"],
    "Monitor USB": ["USB Monitor", "Monitor USB"],
    "EQ Global": ["Global EQ", "EQ Global"],
    "EQ GLOBAL": ["GLOBAL EQ", "EQ GLOBAL"],
    "Caja de Ritmos": ["Drum Machine", "Bateria Eletrônica"],
    "CAJA DE RITMOS": ["DRUM MACHINE", "BATERIA ELETRÔNICA"],
    "Ritmos": ["Drums", "Bateria"],
    "Patrón": ["Pattern", "Padrão"],
    "Volumen": ["Volume", "Volume"],
    "Reproducir": ["Play", "Tocar"],
    "Detener": ["Stop", "Parar"],
    "Sin Cabina": ["No Cab", "Sem Gabinete"],
    "Sin Cabina (L)": ["No Cab (L)", "Sem Gabinete (L)"],
    "Sin Cabina (R)": ["No Cab (R)", "Sem Gabinete (R)"],
    "Pedal de Expresión": ["Expression Pedal", "Pedal de Expressão"],
    "Respaldo Completo": ["Full Backup", "Backup Completo"],
    "Respaldos": ["Backups", "Backups"],
    "Idioma": ["Language", "Idioma"],
    "Cerrar": ["Close", "Fechar"],
    "Cancelar": ["Cancel", "Cancelar"],
    "Aplicar": ["Apply", "Aplicar"],
    "Aceptar": ["OK", "OK"],
    "Eliminar": ["Delete", "Excluir"],
    "Editar": ["Edit", "Editar"],
    "Cargar": ["Load", "Carregar"],
    "Descargar": ["Download", "Baixar"],
    "Subir": ["Upload", "Enviar"],
    "Subir a GP-200": ["Upload to GP-200", "Enviar para GP-200"],
    "Actualizar": ["Refresh", "Atualizar"],

    // NAM / TONE3000 / IRs
    "Capturas e IRs": ["Captures & IRs", "Capturas e IRs"],
    "CAPTURAS E IRS": ["CAPTURES & IRS", "CAPTURAS E IRS"],
    "Buscar": ["Search", "Buscar"],
    "Solo NAM A2 Lite": ["NAM A2 Lite Only", "Apenas NAM A2 Lite"],
    "Todos los modelos": ["All models", "Todos os modelos"],
    "Amplis": ["Amps", "Amps"],
    "Pedales": ["Pedals", "Pedais"],
    "Cabinas / IRs": ["Cabs / IRs", "Gabinetes / IRs"],
    "Elegir destino": ["Choose destination", "Escolher destino"],
    "Subir archivo .nam": ["Upload .nam file", "Enviar arquivo .nam"],
    "Subir archivo .wav": ["Upload .wav file", "Enviar arquivo .wav"],
    "Slots NAM": ["NAM Slots", "Slots NAM"],
    "Slots IR de Usuario": ["User IR Slots", "Slots IR do Usuário"],

    // Offline & Library
    "Librería Offline": ["Offline Library", "Biblioteca Offline"],
    "LIBRERÍA OFFLINE": ["OFFLINE LIBRARY", "BIBLIOTECA OFFLINE"],
    "Mis Presets": ["My Presets", "Meus Presets"],
    "Nuevo preset": ["New preset", "Novo preset"],
    "+ Nuevo preset": ["+ New preset", "+ Novo preset"],
    "Importar .prst": ["Import .prst", "Importar .prst"],
    "Exportar .prst": ["Export .prst", "Exportar .prst"],
    "Sincronizar con PC": ["Sync with PC", "Sincronizar com PC"],
    "Enviar a GP-200": ["Send to GP-200", "Enviar para GP-200"],

    // Connection & OTA
    "CONEXIÓN": ["CONNECTION", "CONEXÃO"],
    "Conexión": ["Connection", "Conexão"],
    "Buscar PC automáticamente": ["Auto-discover PC", "Buscar PC automaticamente"],
    "Conectar por Wi-Fi": ["Connect via Wi-Fi", "Conectar via Wi-Fi"],
    "Conectar por USB": ["Connect via USB", "Conectar via USB"],
    "Usar en Modo Offline": ["Use Offline Mode", "Usar Modo Offline"],
    "Actualización de Live Studio": ["Live Studio Update", "Atualização do Live Studio"],
    "ACTUALIZACIÓN": ["UPDATE", "ATUALIZAÇÃO"],
    "Buscar e instalar actualización": ["Check & install update", "Buscar e instalar atualização"],
    "Buscar actualizaciones": ["Check for updates", "Buscar atualizações"],
    "Versión instalada": ["Installed version", "Versão instalada"],
    "Actualización automática": ["Automatic updates", "Atualização automática"],
    "SELECCIONAR OPCIÓN": ["SELECT OPTION", "SELECIONAR OPÇÃO"],

    // Placeholders
    "Buscar preset (01-A o nombre)...": ["Search preset (01-A or name)...", "Buscar preset (01-A ou nome)..."],
    "Buscar 01-A o nombre del patch...": ["Search 01-A or patch name...", "Buscar 01-A ou nome do patch..."],
    "Buscar amplis, pedales, IRs en TONE3000...": ["Search amps, pedals, IRs on TONE3000...", "Buscar amps, pedais, IRs no TONE3000..."],
    "Buscar...": ["Search...", "Buscar..."],
    "Nombre del preset (1-16)": ["Preset name (1-16)", "Nome do preset (1-16)"],
    "Atajos de teclado": ["Keyboard Shortcuts", "Atalhos de Teclado"],
    "Atajos de Teclado · GP-200 Mod Studio": ["Keyboard Shortcuts · Live Studio", "Atalhos de Teclado · Live Studio"],

    // PC Editor, Dual Chain, DSP, Patch Settings, Shortcuts
    "Sin conectar": ["Not connected", "Desconectado"],
    "Preset anterior": ["Previous preset", "Preset anterior"],
    "Preset siguiente": ["Next preset", "Próximo preset"],
    "Nuevo": ["New", "Novo"],
    "Guardar borrador": ["Save draft", "Salvar rascunho"],
    "Probar en GP-200": ["Audition on GP-200", "Testar na GP-200"],
    "Volver a GP-200": ["Back to GP-200", "Voltar para GP-200"],
    "MONITOR DE DSP · BLOQUE POR BLOQUE": ["DSP MONITOR · BLOCK BY BLOCK", "MONITOR DE DSP · BLOCO POR BLOCO"],
    "DUAL CHAIN · RUTAS PARALELAS": ["DUAL CHAIN · PARALLEL PATHS", "DUAL CHAIN · ROTAS PARALELAS"],
    "Dividí la cadena en dos ramas independientes y mezclalas con alineación de fase.": [
      "Split the signal chain into two independent paths and blend them with phase alignment.",
      "Divida a cadeia em dois caminhos independentes e misture com alinhamento de fase.",
    ],
    "FASE B (Ø)": ["PHASE B (Ø)", "FASE B (Ø)"],
    "Aplicar Dual Chain": ["Apply Dual Chain", "Aplicar Dual Chain"],
    "START (INICIO A)": ["START (PATH A)", "START (INÍCIO A)"],
    "SPLIT (A | B)": ["SPLIT (A | B)", "SPLIT (A | B)"],
    "END (MEZCLA)": ["END (MERGE)", "END (MISTURA)"],
    "BLEND A / B": ["BLEND A / B", "BLEND A / B"],
    "ALIGN (FASE)": ["ALIGN (PHASE)", "ALIGN (FASE)"],
    "MENÚ GLOBAL GP-200": ["GP-200 GLOBAL MENU", "MENU GLOBAL GP-200"],
    "Footswitches & Modos": ["Footswitches & Modes", "Footswitches e Modos"],
    "Entrada / Salida & USB": ["Input / Output & USB", "Entrada / Saída e USB"],
    "Global EQ (4 Bandas)": ["Global EQ (4-Band)", "EQ Global (4 Bandas)"],
    "MIDI & Clock": ["MIDI & Clock", "MIDI e Clock"],
    "EXP Externo & Ritmos": ["External EXP & Drums", "EXP Externo e Bateria"],
    "Releer Global": ["Reload Global", "Recarregar Global"],
    "Pedalera de Footswitches (FS 1 – FS 8)": ["Footswitch Board (FS 1 – FS 8)", "Pedaleira de Footswitches (FS 1 – FS 8)"],
    "Cambiá el modo activo de la GP-200 y personalizá la acción TAP y HOLD de cada pedal.": [
      "Switch the active GP-200 mode and customize TAP and HOLD actions for each footswitch.",
      "Altere o modo ativo da GP-200 e personalize as ações TAP e HOLD de cada footswitch.",
    ],
    "Mis Presets Offline": ["My Offline Presets", "Meus Presets Offline"],
    "Crear desde cero": ["Create from scratch", "Criar do zero"],
    "Clonar sonido actual": ["Clone current tone", "Clonar timbre atual"],
    "Importar .prst / .json": ["Import .prst / .json", "Importar .prst / .json"],
    "Librería de Presets (01-A a 64-D)": ["Preset Library (01-A to 64-D)", "Biblioteca de Presets (01-A a 64-D)"],
    "Hacé clic en cualquier preset para cargarlo en vivo en la GP-200.": [
      "Click any preset to load it live on your GP-200.",
      "Clique em qualquer preset para carregá-lo ao vivo na GP-200.",
    ],
    "Leer rango": ["Read range", "Ler intervalo"],
    "Backup completo (256)": ["Full Backup (256)", "Backup completo (256)"],
    "Ajustes del Preset Activo · CTRL, EXP 1/2, Quick Knobs & FX Loop": [
      "Active Preset Settings · CTRL, EXP 1/2, Quick Knobs & FX Loop",
      "Ajustes do Preset Ativo · CTRL, EXP 1/2, Quick Knobs e FX Loop",
    ],
    "Los cambios se aplican en vivo (y también funcionan en Modo Offline). Recordá guardar el preset.": [
      "Changes apply live (and also work in Offline Mode). Remember to save your preset.",
      "As alterações aplicam ao vivo (e funcionam no Modo Offline). Lembre-se de salvar o preset.",
    ],
    "Aplicar Loop / Pan": ["Apply Loop / Pan", "Aplicar Loop / Pan"],
    "Espacio": ["Space", "Espaço"],
    "Activar / Bypass del bloque seleccionado": ["Toggle / Bypass selected block", "Ativar / Bypass do bloco selecionado"],
    "Cambiar a Escena A, B, C o D": ["Switch to Scene A, B, C or D", "Alternar para Cena A, B, C ou D"],
    "Volver a Escena BASE": ["Return to BASE Scene", "Voltar para Cena BASE"],
    "Preset anterior / siguiente": ["Previous / next preset", "Preset anterior / próximo"],
    "Bloque anterior / siguiente en la cadena": ["Previous / next block in chain", "Bloco anterior / próximo na cadeia"],
    "Tap Tempo (ajusta BPM en vivo)": ["Tap Tempo (live BPM)", "Tap Tempo (ajusta BPM ao vivo)"],
    "Deshacer / Rehacer cambio de tono": ["Undo / Redo tone edit", "Desfazer / Refazer alteração"],
    "Guardar preset (GP-200 o archivo Offline)": ["Save preset (GP-200 or Offline file)", "Salvar preset (GP-200 ou Offline)"],
    "Abrir / cerrar esta ayuda": ["Open / close this help", "Abrir / fechar esta ajuda"],
    "ENTRADA · IN": ["INPUT · IN", "ENTRADA · IN"],
    "SALIDA · OUT": ["OUTPUT · OUT", "SAÍDA · OUT"],
    "Editás tranquilo sin tocar tu pedalera · Guardalo en tu biblioteca o probalo en vivo cuando quieras.": [
      "Edit freely without touching your pedalboard · Save to your library or audition live anytime.",
      "Edite tranquilo sem mexer na pedaleira · Salve na biblioteca ou teste ao vivo quando quiser.",
    ],
    "PERILLAS 1–6": ["KNOBS 1–6", "KNOBS 1–6"],
    "Página anterior": ["Previous page", "Página anterior"],
    "Página siguiente": ["Next page", "Próxima página"],

    // Complete PC & Android UI coverage (Settings, I/O, Global, TONE3000, NAM/IR, Offline, OTA, Firmware, Connection)
    "Nuevo": ["New", "Novo"],
    "＋ Nuevo": ["＋ New", "＋ Novo"],
    "Crear desde cero": ["Create from scratch", "Criar do zero"],
    "＋ Crear desde cero": ["＋ Create from scratch", "＋ Criar do zero"],
    "Clonar actual": ["Clone current", "Clonar atual"],
    "⧉ Clonar actual": ["⧉ Clone current", "⧉ Clonar atual"],
    "Releer Global": ["Reload Global", "Recarregar Global"],
    "↻ Releer Global": ["↻ Reload Global", "↻ Recarregar Global"],
    "Desconectar": ["Disconnect", "Desconectar"],
    "Guardar Key": ["Save Key", "Salvar Key"],
    "Últimos": ["Latest", "Recentes"],
    "Pedalera": ["Pedalboard", "Pedaleira"],
    "Estudio": ["Studio", "Estúdio"],
    "Función": ["Function", "Função"],
    "Música": ["Music", "Música"],
    "Afinador": ["Tuner", "Afinador"],
    "Abrir Patcher": ["Open Patcher", "Abrir Patcher"],
    "Abrir en TONE3000 ↗": ["Open on TONE3000 ↗", "Abrir no TONE3000 ↗"],
    "Guardar .bin": ["Save .bin", "Salvar .bin"],
    "Descargar .bin": ["Download .bin", "Baixar .bin"],
    "⬇ Descargar .bin": ["⬇ Download .bin", "⬇ Baixar .bin"],
    "Cargar .nam": ["Upload .nam", "Carregar .nam"],
    "⬆ Cargar .nam": ["⬆ Upload .nam", "⬆ Carregar .nam"],
    "Cargar .wav": ["Upload .wav", "Carregar .wav"],
    "⬆ Cargar .wav": ["⬆ Upload .wav", "⬆ Carregar .wav"],
    "Subir IR a GP-200": ["Upload IR to GP-200", "Enviar IR para GP-200"],
    "⬆ Subir al slot elegido": ["⬆ Upload to selected slot", "⬆ Enviar ao slot escolhido"],
    "⬇ Cargar en pedalera": ["⬇ Load to pedalboard", "⬇ Carregar na pedaleira"],
    "⬇ Descargar offline": ["⬇ Download offline", "⬇ Baixar offline"],
    "⬇ Exportar .json": ["⬇ Export .json", "⬇ Exportar .json"],
    "⬆ Importar .json": ["⬆ Import .json", "⬆ Importar .json"],
    "⬇ Traer": ["⬇ Pull", "⬇ Importar"],
    "⬇ Buscar e instalar actualización (APK)": ["⬇ Check & install update (APK)", "⬇ Buscar e instalar atualização (APK)"],
    "↻ Buscar USB": ["↻ Scan USB", "↻ Buscar USB"],
    "↻ Buscar en GitHub (requiere Wi-Fi)": ["↻ Check GitHub (requires Wi-Fi)", "↻ Verificar no GitHub (requer Wi-Fi)"],
    "▶ Reproducir Ritmo": ["▶ Play Rhythm", "▶ Tocar Ritmo"],
    "▶ Oír": ["▶ Listen", "▶ Ouvir"],
    "Renombrar slot": ["Rename slot", "Renomear slot"],
    "Color propio:": ["Custom color:", "Cor própria:"],
    "Carpeta local:": ["Local folder:", "Pasta local:"],
    "Guardar como Stock Original": ["Save as Stock Original", "Salvar como Stock Original"],
    "Guardar como Firmware Mod": ["Save as Mod Firmware", "Salvar como Firmware Mod"],
    "Stock Original (volver a fábrica)": ["Stock Original (factory restore)", "Stock Original (voltar de fábrica)"],
    "Guía Segura: Actualizar Mod o Volver a Stock": ["Safe Guide: Update Mod or Restore Stock", "Guia Seguro: Atualizar Mod ou Voltar ao Stock"],
    "Custom Firmware Studio (UI Pantalla + LEDs + TNT)": ["Custom Firmware Studio (LCD UI + LEDs + TNT)", "Custom Firmware Studio (Tela LCD + LEDs + TNT)"],
    "Renderizado directo con los 146 gráficos emWin RLE reales de tu binario. Sin mover punteros y con recálculo automático de checksum.": [
      "Direct rendering using the 146 real emWin RLE graphics from your binary. Zero pointer shifts with automatic checksum recalculation.",
      "Renderização direta com os 146 gráficos emWin RLE reais do seu binário. Sem mover ponteiros e com recálculo automático de checksum.",
    ],
    "1. ESTILO DE BLOQUES DE EFECTOS EN LA PANTALLA": ["1. EFFECT BLOCK STYLE ON LCD", "1. ESTILO DOS BLOCOS DE EFEITOS NA TELA"],
    "2. TEMA VISUAL DE LA PANTALLA LCD": ["2. LCD SCREEN VISUAL THEME", "2. TEMA VISUAL DA TELA LCD"],
    "3. COLOR DEL LED SAVE (MÁSCARA RGB 1–7)": ["3. SAVE LED COLOR (RGB MASK 1–7)", "3. COR DO LED SAVE (MÁSCARA RGB 1–7)"],
    "3. Modo Bootloader": ["3. Bootloader Mode", "3. Modo Bootloader"],
    "Biblioteca de Firmwares (.bin Stock & Mod)": ["Firmware Library (.bin Stock & Mod)", "Biblioteca de Firmwares (.bin Stock & Mod)"],
    "· Verificación SHA-256 automática.": ["· Automatic SHA-256 verification.", "· Verificação SHA-256 automática."],
    ", funciona 100% offline desde acá mismo.": [", works 100% offline right from here.", ", funciona 100% offline direto daqui."],
    "Tocá \"Buscar en GitHub\" para ver la última versión publicada por Goaltoday.": [
      "Tap \"Check GitHub\" to see the latest release published by Goaltoday.",
      "Toque em \"Verificar no GitHub\" para ver a última versão publicada por Goaltoday.",
    ],
    "Respaldá tus 256 presets en": ["Back up your 256 presets in", "Faça backup dos seus 256 presets em"],
    "con un clic.": ["with one click.", "com um clique."],
    "Abrí el patcher": ["Open the patcher", "Abra o patcher"],
    "descargado, cargá tu": ["downloaded, load your", "baixado, carregue seu"],
    "stock v1.8.0/1.8.2 y generá el": ["stock v1.8.0/1.8.2 and generate the", "stock v1.8.0/1.8.2 e gere o"],
    "Desconectá la fuente de 9V. Mantené apretados los": ["Unplug the 9V power supply. Hold down the", "Desconecte a fonte de 9V. Segure os"],
    "2 footswitches centrales superiores + perilla PARA": ["2 upper-center footswitches + PARA knob", "2 footswitches centrais superiores + knob PARA"],
    "y volvé a enchufar la fuente.": ["and plug power back in.", "e reconecte a fonte."],
    "Usá el updater oficial de Valeton (Windows o VM KVM con USB passthrough) y elegí el": [
      "Use the official Valeton updater (Windows or KVM VM with USB passthrough) and choose the",
      "Use o updater oficial da Valeton (Windows ou VM KVM com USB passthrough) e escolha o",
    ],
    "nuevo o el stock original. No desconectes hasta que reinicie.": [
      "new or original stock file. Do not unplug until it reboots.",
      "novo ou stock original. Não desconecte até reiniciar.",
    ],

    // Global, I/O, MIDI, EXP, Drum
    "COMBINACIONES DOBLES (TAP SIMULTÁNEO)": ["DUAL COMBINATIONS (SIMULTANEOUS TAP)", "COMBINAÇÕES DUPLAS (TOQUE SIMULTÂNEO)"],
    "Entrada, Cabina y Pantalla": ["Input, Cabinet & Display", "Entrada, Gabinete e Tela"],
    "Ajustes de nivel de guitarra, simulación de cabina por canal y vista principal de la pantalla LCD.": [
      "Guitar input level, per-channel cab simulation, and main LCD screen view settings.",
      "Ajustes de nível da guitarra, simulação de gabinete por canal e vista principal da tela LCD.",
    ],
    "Controlá la señal Wet/Dry que sale por USB a tu DAW en Linux y el volumen de monitoreo.": [
      "Control the Wet/Dry USB signal sent to your DAW and monitoring volume.",
      "Controle o sinal Wet/Dry enviado por USB ao seu DAW e o volume de monitoramento.",
    ],
    "Global EQ · Paramétrico de 4 Bandas": ["Global EQ · 4-Band Parametric", "Global EQ · Paramétrico de 4 Bandas"],
    "GLOBAL EQ · PARAMÉTRICO 4 BANDAS": ["GLOBAL EQ · 4-BAND PARAMETRIC", "GLOBAL EQ · PARAMÉTRICO 4 BANDAS"],
    "Ecualización global en la salida principal (se aplica a todos los presets).": [
      "Global EQ on the main output (applies to all presets).",
      "Equalização global na saída principal (aplica-se a todos os presets).",
    ],
    "Se aplica a la salida principal de toda la GP-200.": [
      "Applied to the main output across the entire GP-200.",
      "Aplica-se à saída principal de toda a GP-200.",
    ],
    "Configuración MIDI y Clock": ["MIDI & Clock Settings", "Configuração MIDI e Clock"],
    "Canales DIN 5-pin y USB-MIDI. Nota: si elegís Clock externo, el TAP Tempo físico queda sincronizado al reloj entrante.": [
      "DIN 5-pin and USB-MIDI channels. Note: with external Clock enabled, physical TAP Tempo syncs to the incoming clock.",
      "Canais DIN 5-pin e USB-MIDI. Nota: com Clock externo ativado, o TAP Tempo físico sincroniza com o clock recebido.",
    ],
    "Pedal EXP2 / Footswitches Externos": ["EXP2 Pedal / External Footswitches", "Pedal EXP2 / Footswitches Externos"],
    "Configurá el jack TRS trasero EXP2/FS para un pedal de expresión externo o 1–2 switches adicionales.": [
      "Configure the rear EXP2/FS TRS jack for an external expression pedal or 1–2 extra switches.",
      "Configure o jack TRS traseiro EXP2/FS para um pedal de expressão externo ou 1–2 switches extras.",
    ],
    "PATRÓN DE BATERÍA (100 RITMOS)": ["DRUM PATTERN (100 RHYTHMS)", "PADRÃO DE BATERIA (100 RITMOS)"],
    "Patrón de batería": ["Drum pattern", "Padrão de bateria"],
    "Volumen Batería": ["Drum Volume", "Volume da Bateria"],
    "Tempo Batería": ["Drum Tempo", "Tempo da Bateria"],
    "Volumen del Preset": ["Preset Volume", "Volume do Preset"],
    "Master Volume (Global)": ["Master Volume (Global)", "Volume Master (Global)"],
    "Guardar Preset en GP-200": ["Save Preset to GP-200", "Salvar Preset na GP-200"],
    "Guardar preset en GP-200": ["Save preset to GP-200", "Salvar preset na GP-200"],
    "A.GT (Acústica)": ["A.GT (Acoustic)", "A.GT (Violão)"],
    "E.GT (Eléctrica)": ["E.GT (Electric)", "E.GT (Guitarra)"],
    "OFF (con Cab)": ["OFF (with Cab)", "OFF (com Cab)"],
    "ON (sin Cab)": ["ON (No Cab)", "ON (sem Cab)"],
    "CONFIGURACIÓN GLOBAL GP-200": ["GP-200 GLOBAL SETTINGS", "CONFIGURAÇÃO GLOBAL GP-200"],
    "Modo de Footswitches": ["Footswitch Mode", "Modo dos Footswitches"],
    "ENTRADA (IN) & SALIDA (OUT) GLOBAL": ["GLOBAL INPUT (IN) & OUTPUT (OUT)", "ENTRADA (IN) & SAÍDA (OUT) GLOBAL"],
    "PEDALES EXT": ["EXT PEDALS", "PEDAIS EXT"],
    "TALÓN 0%": ["HEEL 0%", "CALCANHAR 0%"],
    "ARCHIVO IMPULSO .WAV": [".WAV IMPULSE FILE", "ARQUIVO IMPULSO .WAV"],
    "CURVA DE FRECUENCIA DEL IR (25 HZ – 20 KHZ)": ["IR FREQUENCY RESPONSE (25 HZ – 20 KHZ)", "CURVA DE FREQUÊNCIA DO IR (25 HZ – 20 KHZ)"],
    "Elegí un .wav para previsualizar su curva": ["Choose a .wav file to preview its curve", "Escolha um .wav para visualizar sua curva"],
    "Seleccioná un slot IR (01–20) y cargá un archivo .wav para ver su curva y subirlo.": [
      "Select an IR slot (01–20) and load a .wav file to preview its curve and upload it.",
      "Selecione um slot IR (01–20) e carregue um arquivo .wav para ver sua curva e enviar.",
    ],
    "Capturas (.nam)": ["Captures (.nam)", "Capturas (.nam)"],
    "TONE3000 · CAPTURAS NAM A2 LITE": ["TONE3000 · NAM A2 LITE CAPTURES", "TONE3000 · CAPTURAS NAM A2 LITE"],
    "Buscá cualquier ampli, pedal o IR en TONE3000 para guardarlo en tus listas.": [
      "Search any amp, pedal or IR on TONE3000 to save it to your lists.",
      "Busque qualquer ampli, pedal ou IR no TONE3000 para salvar nas suas listas.",
    ],
    "Buscá amplis y pedales NAM compatibles con tu GP-200.": [
      "Search NAM amps & pedals compatible with your GP-200.",
      "Busque amplis e pedais NAM compatíveis com sua GP-200.",
    ],
    "Desactivado = todos": ["Off = all", "Desativado = todos"],
    "Tocá": ["Tap", "Toque"],
    "o buscá un ampli arriba (requiere estar conectado a tu PC con TONE3000 autorizado, o tocá": [
      "or search an amp above (requires PC connection with TONE3000 signed in, or tap",
      "ou busque um ampli acima (requer conexão ao PC com TONE3000 autorizado, ou toque",
    ],
    "para explorar directo en el navegador).": ["to browse directly in your browser).", "para explorar direto no navegador)."],
    "¿EN QUÉ BLOQUE CARGAR?": ["WHICH BLOCK TO LOAD INTO?", "EM QUAL BLOCO CARREGAR?"],
    "CARGAR EN LA GP-200": ["LOAD TO GP-200", "CARREGAR NA GP-200"],
    "Slot NAM destino en GP-200": ["Target NAM slot on GP-200", "Slot NAM de destino na GP-200"],

    // Offline, OTA & Connection
    "Armá sonidos sin la pedalera o traelos desde tu celular. Guardados en": [
      "Build tones without the pedalboard or pull them from your phone. Saved in",
      "Monte timbres sem a pedaleira ou traga do celular. Salvos em",
    ],
    "GUARDADOS EN ESTE TELÉFONO": ["SAVED ON THIS PHONE", "SALVOS NESTE CELULAR"],
    "TRAER PRESETS DESDE TU PC": ["PULL PRESETS FROM YOUR PC", "TRAZER PRESETS DO SEU PC"],
    "RESPALDO E IMPORTACIÓN": ["BACKUP & IMPORT", "BACKUP E IMPORTAÇÃO"],
    "MODO OFFLINE (SIN PC NI PEDALERA)": ["OFFLINE MODE (NO PC OR PEDALBOARD)", "MODO OFFLINE (SEM PC NEM PEDALEIRA)"],
    "GP-200 DIRECTO POR CABLE USB-C (SIN PC)": ["GP-200 DIRECT VIA USB-C CABLE (NO PC)", "GP-200 DIRETO POR CABO USB-C (SEM PC)"],
    "CONEXIÓN · GP-200 MOD STUDIO": ["CONNECTION · LIVE STUDIO", "CONEXÃO · LIVE STUDIO"],
    "Elegí cómo querés conectarte": ["Choose how you want to connect", "Escolha como deseja conectar"],
    "Buscar mi PC (Wi-Fi / Hotspot)": ["Find my PC (Wi-Fi / Hotspot)", "Buscar meu PC (Wi-Fi / Hotspot)"],
    "Buscar mi PC": ["Find my PC", "Buscar meu PC"],
    "Buscar PC": ["Find PC", "Buscar PC"],
    "Red Casa": ["Home Wi-Fi", "Rede Casa"],
    "Conexión manual por IP": ["Manual IP connection", "Conexão manual por IP"],
    "Conectar manualmente": ["Connect manually", "Conectar manualmente"],
    "Activá el": ["Turn on", "Ative o"],
    "Hotspot de tu teléfono": ["your phone's Hotspot", "Hotspot do seu celular"],
    "(o usá el mismo Wi-Fi) y tocá": ["(or use the same Wi-Fi) and tap", "(ou use o mesmo Wi-Fi) e toque"],
    "Enchufá un cable": ["Plug a cable", "Conecte um cabo"],
    "directo del teléfono a la Valeton GP-200 para editar presets, cadena, modelos y perillas sin llevar la PC al show.": [
      "straight from your phone to the Valeton GP-200 to edit presets, chain, models & knobs without bringing a PC to the gig.",
      "direto do celular para a Valeton GP-200 para editar presets, cadeia, modelos e knobs sem levar o PC ao show.",
    ],
    "Conectar GP-200 por USB-C": ["Connect GP-200 via USB-C", "Conectar GP-200 via USB-C"],
    "Creá y editá presets completos con los 300+ efectos de la GP-200 donde quieras. Al volver a casa los sincronizás como": [
      "Create and edit complete presets with 300+ GP-200 effects anywhere. Back home, sync them as",
      "Crie e edite presets completos com os 300+ efeitos da GP-200 onde quiser. Ao voltar para casa sincronize como",
    ],
    "reales en tu PC con un toque.": ["files to your PC in one tap.", "reais no seu PC com um toque."],
    "Entrar en Modo Offline": ["Enter Offline Mode", "Entrar no Modo Offline"],
    "Catálogo listo": ["Catalog ready", "Catálogo pronto"],
    "Nueva versión disponible en tu PC": ["New version available on your PC", "Nova versão disponível no seu PC"],
    "ACTUALIZAR APP DESDE TU PC": ["UPDATE APP FROM YOUR PC", "ATUALIZAR APP DO SEU PC"],
    "Actualizá la app directo desde tu PC sin volver a mandar archivos.": [
      "Update the app directly from your PC without transferring files manually.",
      "Atualize o app direto do seu PC sem precisar enviar arquivos de novo.",
    ],
    "Actualizar automáticamente desde mi PC": ["Auto-update from my PC", "Atualizar automaticamente do meu PC"],
    "Actualizar UI (0.5s)": ["Update UI (0.5s)", "Atualizar UI (0.5s)"],
    "Instalar nuevo APK": ["Install new APK", "Instalar novo APK"],
    "ACTUALIZACIÓN EN LA NUBE (SIN PC · GITHUB)": ["CLOUD UPDATE (NO PC · OTA)", "ATUALIZAÇÃO NA NUVEM (SEM PC · OTA)"],
    "Guardá tu repo de GitHub para que la app se actualice sola por 4G/Wi-Fi sin conectarte a la PC.": [
      "Keep cloud updates active so the app updates over Wi-Fi/4G without connecting to your PC.",
      "Mantenha as atualizações na nuvem ativas para o app atualizar por Wi-Fi/4G sem precisar do PC.",
    ],
    "Cada actualización incluye la app y la interfaz completas en una sola APK.": [
      "Each update includes the full app and interface in a single APK.",
      "Cada atualização inclui o app e a interface completos em um único APK.",
    ],
    "Copiá presets offline de tu computadora al teléfono para editarlos fuera de casa.": [
      "Copy offline presets from your computer to your phone to edit them anywhere.",
      "Copie presets offline do seu computador para o celular para editar fora de casa.",
    ],
    "Conectate a tu PC con la GP-200 para editar el Ecualizador Global.": [
      "Connect to your PC with the GP-200 to edit the Global EQ.",
      "Conecte-se ao seu PC com a GP-200 para editar o Equalizador Global.",
    ],
    "Conectate a tu PC con la GP-200 para leer la configuración global.": [
      "Connect to your PC with the GP-200 to read global settings.",
      "Conecte-se ao seu PC com a GP-200 para ler a configuração global.",
    ],
    "Conectate a tu PC con la GP-200 para usar la caja de ritmos.": [
      "Connect to your PC with the GP-200 to use the drum machine.",
      "Conecte-se ao seu PC com a GP-200 para usar a bateria eletrônica.",
    ],
    "Conectate a tu PC para usar ritmos": ["Connect to your PC to use drums", "Conecte-se ao PC para usar ritmos"],
    "Control desde tu Celular · Wi-Fi & Hotspot": ["Control from Your Phone · Wi-Fi & Hotspot", "Controle pelo Celular · Wi-Fi & Hotspot"],
    "Conectá tu Android a esta PC por el Wi-Fi de casa o creando una zona Wi-Fi privada (sin internet ni router).": [
      "Connect your Android phone to this PC over home Wi-Fi or a private Hotspot (no internet or router needed).",
      "Conecte seu Android a este PC pelo Wi-Fi de casa ou criando uma rede Wi-Fi privada (sem internet nem roteador).",
    ],
    "Control Móvil desactivado": ["Mobile Control disabled", "Controle Móvel desativado"],
    "Solo dispositivos en tu red local (Wi-Fi o Hotspot GP-200) con el PIN de 4 dígitos pueden conectarse.": [
      "Only devices on your local network (Wi-Fi or GP-200 Hotspot) can connect.",
      "Apenas dispositivos na sua rede local (Wi-Fi ou Hotspot GP-200) podem se conectar.",
    ],
    "Hotspot GP-200 (Sin Internet)": ["GP-200 Hotspot (No Internet)", "Hotspot GP-200 (Sem Internet)"],
    "ZONA WI-FI DIRECTA DESDE ESTA PC": ["DIRECT WI-FI HOTSPOT FROM THIS PC", "ZONA WI-FI DIRETA DESTE PC"],
    "URL EN TU RED LOCAL": ["URL ON YOUR LOCAL NETWORK", "URL NA SUA REDE LOCAL"],
    "NOMBRE DE RED (SSID)": ["NETWORK NAME (SSID)", "NOME DA REDE (SSID)"],
    "NOMBRE EN PANTALLA GP-200 (1–16 ASCII)": ["GP-200 DISPLAY NAME (1–16 ASCII)", "NOME NA TELA DA GP-200 (1–16 ASCII)"],
    "PIN DE ACCESO (4 DÍGITOS)": ["ACCESS PIN (4 DIGITS)", "PIN DE ACESSO (4 DÍGITOS)"],
    "CONTRASEÑA WI-FI (MÍN. 8 CARACTERES)": ["WI-FI PASSWORD (MIN. 8 CHARS)", "SENHA WI-FI (MÍN. 8 CARACTERES)"],
    "Activar Hotspot GP-200": ["Enable GP-200 Hotspot", "Ativar Hotspot GP-200"],
    "Descargar APK Android": ["Download Android APK", "Baixar APK Android"],
    "Bajar APK Android": ["Download Android APK", "Baixar APK Android"],
    "Abrí": ["Open", "Abra"],
    ", o escaneá el QR. También podés bajar el APK nativo:": [", or scan the QR. You can also download the native APK:", ", ou escaneie o QR. Você também pode baixar o APK nativo:"],
    "Escaneá este QR con la cámara de tu celular Android para unirte al Wi-Fi": ["Scan this QR with your phone camera to join Wi-Fi", "Escaneie este QR com a câmera do celular para entrar no Wi-Fi"],
    "sin internet": ["without internet", "sem internet"],
    "CÓMO USARLO EN VIVO SIN WI-FI NI INTERNET": ["HOW TO USE LIVE WITHOUT WI-FI OR INTERNET", "COMO USAR AO VIVO SEM WI-FI NEM INTERNET"],
    "acá arriba (tu PC emite su propia red Wi-Fi privada en": ["above (your PC creates its own private Wi-Fi network at", "acima (seu PC cria sua própria rede Wi-Fi privada em"],
    "Unite con tu celular escaneando el QR Wi-Fi (si tu teléfono pregunta, tocá": ["Join on your phone by scanning the Wi-Fi QR (if prompted, tap", "Conecte seu celular escaneando o QR Wi-Fi (se perguntar, toque"],
    "Mantener conexión sin internet": ["Keep connection without internet", "Manter conexão sem internet"],
    "en tu celular Android → tocá": ["on your phone → tap", "no seu celular → toque"],
    "· Conectá tu celular Android a": ["· Connect your phone to", "· Conecte seu celular a"],
    "y abrí": ["and open", "e abra"],
    "Copiar comando": ["Copy command", "Copiar comando"],
    "Copiar URL": ["Copy URL", "Copiar URL"],
    "Corré este comando una sola vez en terminal para habilitar tu red local, el Hotspot GP-200 y el autodescubrimiento:": [
      "Run this command once in terminal to allow your local network, GP-200 Hotspot, and auto-discovery:",
      "Execute este comando uma única vez no terminal para liberar sua rede local, o Hotspot GP-200 e a autodescoberta:",
    ],

    // Controls / EXP / Quick Knobs instructions
    "Tocá cualquier footswitch CTRL 1–8 de la pedalera y después hacé clic en los pedales de abajo para asignarlos o quitarlos en vivo.": [
      "Click any CTRL 1–8 footswitch on the pedalboard, then click pedals below to assign or remove them live.",
      "Clique em qualquer footswitch CTRL 1–8 da pedaleira e depois clique nos pedais abaixo para atribuir ou remover ao vivo.",
    ],
    "Elegí el banco de expresión, probá el barrido del pedal y arrastrá las perillas MIN (talón) y MAX (punta) en tiempo real.": [
      "Pick the expression bank, test the pedal sweep, and drag MIN (heel) and MAX (toe) knobs in real time.",
      "Escolha o banco de expressão, teste o curso do pedal e arraste os knobs MIN (calcanhar) e MAX (ponta) em tempo real.",
    ],
    "Tocá una de las 3 perillas físicas bajo la pantalla de la GP-200 y elegí el bloque y parámetro que va a controlar.": [
      "Click one of the 3 physical knobs under the GP-200 screen and choose which block & parameter it controls.",
      "Clique em um dos 3 knobs físicos abaixo da tela da GP-200 e escolha o bloco e parâmetro que ele controla.",
    ],
    "Mové el barrido para ver el valor exacto en cada destino": ["Move the sweep to preview the exact value on each target", "Mova o pedal para ver o valor exato em cada destino"],

    // Tooltips, Placeholders & Buttons
    "Funciona 100% local por USB sin necesidad de internet": ["Works 100% locally over USB with no internet required", "Funciona 100% local por USB sem precisar de internet"],
    "Editor & Escenas": ["Editor & Scenes", "Editor & Cenas"],
    "Global & Footswitches": ["Global & Footswitches", "Global & Footswitches"],
    "Librería & Backups": ["Library & Backups", "Biblioteca & Backups"],
    "Cambiar tema visual del editor": ["Change visual theme", "Alterar tema visual do editor"],
    "Personalizar modo oscuro, estilo Glass, colores, perillas e íconos": ["Customize dark/light mode, Glass colors, knobs & pedals", "Personalizar modo escuro/claro, cores Glass, knobs e pedais"],
    "Releer estado desde la pedalera": ["Reload state from pedalboard", "Recarregar estado da pedaleira"],
    "Escuchá este borrador en vivo en tu GP-200 sin borrar ningún slot": ["Audition this draft live on your GP-200 without overwriting any slot", "Teste este rascunho ao vivo na GP-200 sem apagar nenhum slot"],
    "Elegir preset de la GP-200": ["Choose GP-200 preset", "Escolher preset da GP-200"],
    "Leer los 256 nombres reales desde la GP-200 y guardarlos en caché": ["Read all 256 real preset names from GP-200 and cache them", "Ler todos os 256 nomes reais da GP-200 e salvar em cache"],
    "Enter para aplicar": ["Press Enter to apply", "Pressione Enter para aplicar"],
    "Copiar tono actual al otro banco": ["Copy current tone to the other bank", "Copiar timbre atual para o outro banco"],
    "Descargar preset .prst": ["Download .prst preset", "Baixar preset .prst"],
    "Exportar las 4 escenas (.gpscene)": ["Export all 4 scenes (.gpscene)", "Exportar as 4 cenas (.gpscene)"],
    "Restaurar .gpscene": ["Restore .gpscene", "Restaurar .gpscene"],
    "Ajuste rápido de Entrada (Input Level / Mode / USB Rec)": ["Quick Input settings (Input Level / Mode / USB Rec)", "Ajuste rápido de Entrada (Input Level / Mode / USB Rec)"],
    "Ajuste rápido de Salida (Master Vol / Preset Vol / No CAB / USB Monitor)": ["Quick Output settings (Master Vol / Preset Vol / No CAB / USB Monitor)", "Ajuste rápido de Saída (Master Vol / Preset Vol / No CAB / USB Monitor)"],
    "Click para cambiar familia del bloque": ["Click to change block family", "Clique para mudar a família do bloco"],
    "Click para cambiar el modelo / algoritmo": ["Click to change model / algorithm", "Clique para mudar o modelo / algoritmo"],
    "Copiar este bloque y sus perillas": ["Copy this block and its knobs", "Copiar este bloco e seus knobs"],
    "Pegar bloque copiado aquí": ["Paste copied block here", "Colar bloco copiado aqui"],
    "Mostrar u ocultar ficha técnica y emulación": ["Show or hide gear tech sheet", "Mostrar ou ocultar ficha técnica e emulação"],
    "Click en el pedal para activar / bypass en vivo": ["Click pedal to toggle active / bypass live", "Clique no pedal para ativar / bypass ao vivo"],
    "Cambiar conexión (Wi-Fi / Hotspot / USB GP-200 / Offline)": ["Switch connection (Wi-Fi / Hotspot / USB GP-200 / Offline)", "Mudar conexão (Wi-Fi / Hotspot / USB GP-200 / Offline)"],
    "Modo Preset o Modo Escenas": ["Preset Mode or Scene Mode", "Modo Preset ou Modo Cenas"],
    "Familia del bloque": ["Block family", "Família do bloco"],
    "Mover bloque a la izquierda": ["Move block left", "Mover bloco para a esquerda"],
    "Mover bloque a la derecha": ["Move block right", "Mover bloco para a direita"],
    "Buscar CC o función (ej: tuner, looper, volume)...": ["Search CC or function (e.g. tuner, looper, volume)...", "Buscar CC ou função (ex: tuner, looper, volume)..."],
    "Buscar ampli, pedal o cabina en TONE3000...": ["Search amp, pedal or cab on TONE3000...", "Buscar ampli, pedal ou gabinete no TONE3000..."],
    "Buscar preset offline...": ["Search offline preset...", "Buscar preset offline..."],
    "Buscar en mis presets offline...": ["Search my offline presets...", "Buscar nos meus presets offline..."],
    "Buscar modelo o efecto...": ["Search model or effect...", "Buscar modelo ou efeito..."],
    "Ir a preset (01A–64D), bloque o efecto...": ["Jump to preset (01A–64D), block or effect...", "Ir para preset (01A–64D), bloco ou efeito..."],
    "Actualizar lista": ["Refresh list", "Atualizar lista"],
    "Volver a los valores por defecto": ["Restore factory defaults", "Restaurar padrões de fábrica"],
    "Actualizar redes e IPs": ["Refresh networks & IPs", "Atualizar redes e IPs"],
    "Generar un nuevo PIN de 4 dígitos": ["Generate a new 4-digit PIN", "Gerar um novo PIN de 4 dígitos"],

    // Dynamic toasts, confirms & empty states
    "Apariencia restablecida a fábrica": ["Appearance reset to defaults", "Aparência restaurada de fábrica"],
    "App actualizada automáticamente ✓": ["App updated automatically ✓", "App atualizado automaticamente ✓"],
    "Biblioteca offline vacía": ["Offline library is empty", "Biblioteca offline vazia"],
    "Cadena en bypass": ["Chain bypassed", "Cadeia em bypass"],
    "Conectá la GP-200 para ajustar el nivel de entrada global.": ["Connect GP-200 to adjust global input level.", "Conecte a GP-200 para ajustar o nível de entrada global."],
    "Descargando GP200-Mod-Studio.apk...": ["Downloading Live Studio Android APK...", "Baixando APK do Live Studio Android..."],
    "Descargando GP200-Studio-Offline.html...": ["Downloading offline editor HTML...", "Baixando editor offline HTML..."],
    "Disponible desde el APK de Android": ["Available in the Android APK", "Disponível no APK do Android"],
    "Disponible en el APK nativo de Android": ["Available in the native Android APK", "Disponível no APK nativo do Android"],
    "Elegí un archivo .bin o .zip": ["Choose a .bin or .zip file", "Escolha um arquivo .bin ou .zip"],
    "Elegí un archivo .nam primero": ["Choose a .nam file first", "Escolha um arquivo .nam primeiro"],
    "Elegí un archivo .wav primero": ["Choose a .wav file first", "Escolha um arquivo .wav primeiro"],
    "Eliminado del teléfono": ["Deleted from phone", "Removido do celular"],
    "Error en autorización de TONE3000": ["TONE3000 authorization error", "Erro na autorização do TONE3000"],
    "Error leyendo configuración global:": ["Error reading global settings:", "Erro ao ler configuração global:"],
    "Escenas .gpscene restauradas. Recordá Guardar en GP-200.": [".gpscene scenes restored. Remember to Save to GP-200.", "Cenas .gpscene restauradas. Lembre de Salvar na GP-200."],
    "Escribí el nuevo nombre (1–16 caracteres)": ["Enter the new name (1–16 chars)", "Digite o novo nome (1–16 caracteres)"],
    "Escribí qué ampli o pedal querés buscar": ["Type the amp or pedal you want to search", "Digite qual ampli ou pedal deseja buscar"],
    "Escribí un nombre (1–16 caracteres)": ["Enter a name (1–16 chars)", "Digite um nome (1–16 caracteres)"],
    "Este algoritmo no expone parámetros asignables.": ["This algorithm exposes no assignable parameters.", "Este algoritmo não possui parâmetros atribuíveis."],
    "Este tono no trae modelos Architecture 2 publicados en el feed.": ["This tone has no Architecture 2 models published in the feed.", "Este timbre não possui modelos Architecture 2 publicados no feed."],
    "Falta 1 toque para Modo Desarrollador...": ["1 more tap for Developer Mode...", "Falta 1 toque para o Modo Desenvolvedor..."],
    "Faltan 2 toques para Modo Desarrollador...": ["2 more taps for Developer Mode...", "Faltam 2 toques para o Modo Desenvolvedor..."],
    "GP-200 no detectada · Modo Offline Studio listo para crear o editar presets": [
      "GP-200 not detected · Offline Studio ready to create or edit presets",
      "GP-200 não detectada · Modo Offline Studio pronto para criar ou editar presets",
    ],
    "Global EQ en plano (0 dB)": ["Global EQ set flat (0 dB)", "Global EQ zerado (0 dB)"],
    "Global actualizado": ["Global settings refreshed", "Global atualizado"],
    "JSON inválido": ["Invalid JSON file", "JSON inválido"],
    "La conexión directa por cable USB-C a la GP-200 está disponible en el APK nativo de Android.": [
      "Direct USB-C cable connection to GP-200 is available in the native Android APK.",
      "A conexão direta via cabo USB-C na GP-200 está disponível no APK nativo do Android.",
    ],
    "Leyendo 32 presets desde la GP-200...": ["Reading 32 presets from GP-200...", "Lendo 32 presets da GP-200..."],
    "Leyendo los 256 nombres de presets desde la GP-200 (~8 s)...": ["Reading all 256 preset names from GP-200 (~8 s)...", "Lendo os 256 nomes de presets da GP-200 (~8 s)..."],
    "Leyendo niveles desde la GP-200...": ["Reading levels from GP-200...", "Lendo níveis da GP-200..."],
    "Modo Escenas activado": ["Scene Mode enabled", "Modo Cenas ativado"],
    "Modo Offline activo · Editá y guardá sin PC": ["Offline Mode active · Edit & save without PC", "Modo Offline ativo · Edite e salve sem PC"],
    "Modo de footswitches actualizado": ["Footswitch mode updated", "Modo de footswitches atualizado"],
    "Ninguna pedalera USB-MIDI detectada todavía. Conectá el cable USB-C OTG a la GP-200 y tocá": [
      "No USB-MIDI pedalboard detected yet. Plug a USB-C OTG cable to your GP-200 and tap",
      "Nenhuma pedaleira USB-MIDI detectada ainda. Conecte o cabo USB-C OTG na GP-200 e toque",
    ],
    "No aparecieron resultados. Verificá si conectaste tu cuenta TONE3000 en la PC.": [
      "No results found. Make sure your TONE3000 account is connected on your PC.",
      "Nenhum resultado encontrado. Verifique se sua conta TONE3000 está conectada no PC.",
    ],
    "No hay .prst en tu carpeta offline de la PC.": ["No .prst files found in your PC offline folder.", "Não há arquivos .prst na pasta offline do seu PC."],
    "No hay presets para sincronizar": ["No presets to sync", "Não há presets para sincronizar"],
    "No se detectó PC automáticamente. Verificá que estés en el mismo Wi-Fi o Hotspot.": [
      "PC not detected automatically. Make sure you are on the same Wi-Fi or Hotspot.",
      "PC não detectado automaticamente. Verifique se está no mesmo Wi-Fi ou Hotspot.",
    ],
    "Nombre / Vol / BPM aplicados": ["Name / Vol / BPM applied", "Nome / Vol / BPM aplicados"],
    "Nombre / Vol / BPM aplicados en vivo": ["Name / Vol / BPM applied live", "Nome / Vol / BPM aplicados ao vivo"],
    "Nuevo PIN generado": ["New PIN generated", "Novo PIN gerado"],
    "Preset nuevo listo": ["New preset ready", "Novo preset pronto"],
    "Probá buscando por nombre, ampli o tipo de efecto (ej: AMP, DLY, RVB).": [
      "Try searching by name, amp or effect type (e.g. AMP, DLY, RVB).",
      "Tente buscar por nome, ampli ou tipo de efeito (ex: AMP, DLY, RVB).",
    ],
    "Reseteando Global EQ a plano (0 dB)...": ["Resetting Global EQ to flat (0 dB)...", "Zerando Global EQ para plano (0 dB)..."],
    "Sin coincidencias": ["No matches", "Sem resultados"],
    "Sin interfaz de red activa (conectá Wi-Fi o Bluetooth PAN).": ["No active network interface (connect Wi-Fi or Hotspot).", "Sem interface de rede ativa (conecte Wi-Fi ou Hotspot)."],
    "Sin modelos publicados para este filtro. Probá desactivar \"Solo NAM A2 Lite\".": [
      "No models published for this filter. Try turning off \"NAM A2 Lite Only\".",
      "Sem modelos publicados para este filtro. Tente desativar \"Apenas NAM A2 Lite\".",
    ],
    "Sin parámetros globales adicionales.": ["No additional global parameters.", "Sem parâmetros globais adicionais."],
    "Sin patchers descargados todavía. Buscá actualizaciones arriba para bajar el último Custom0.7.x.html.": [
      "No patchers downloaded yet. Check updates above to download the latest Custom0.7.x.html.",
      "Nenhum patcher baixado ainda. Busque atualizações acima para baixar o último Custom0.7.x.html.",
    ],
    "TAP Tempo · seguí marcando el pulso...": ["TAP Tempo · keep tapping the beat...", "TAP Tempo · continue marcando o pulso..."],
    "Todavía no tenés presets offline": ["You have no offline presets yet", "Você ainda não tem presets offline"],
    "Volviste al modo en vivo con GP-200": ["Back to live mode with GP-200", "Você voltou ao modo ao vivo com a GP-200"],
    "¿Restablecer esta plantilla de Footswitches a fábrica? (Se guarda backup previo automático)": [
      "Reset this Footswitch template to factory defaults? (An automatic backup is saved first)",
      "Restaurar este modelo de Footswitches para fábrica? (Um backup automático é salvo antes)",
    ],
    "— OFF (Sin asignar) —": ["— OFF (Unassigned) —", "— OFF (Não atribuído) —"],
    "✓ Valeton GP-200 conectada automáticamente": ["✓ Valeton GP-200 connected automatically", "✓ Valeton GP-200 conectada automaticamente"],
    ", cloná tu sonido actual o importá un archivo": [", clone your current tone or import a file", ", clone seu timbre atual ou importe um arquivo"],
    ". Esta captura se convertirá automáticamente a": [". This capture will automatically convert to", ". Esta captura será convertida automaticamente para"],
    "para editar aunque la GP-200 no esté enchufada.": ["to edit even when the GP-200 is not plugged in.", "para editar mesmo sem a GP-200 conectada."],
    "El bloque": ["Block", "O bloco"],
    "Español": ["Español", "Español"],
    "Bloque CAB · Slots IR (01–20)": ["CAB Block · IR Slots (01–20)", "Bloco CAB · Slots IR (01–20)"],
    "Bloque NAM (Slots 01–32)": ["NAM Block (Slots 01–32)", "Bloco NAM (Slots 01–32)"],
    "Bloque AMP · SnapTone (1–5)": ["AMP Block · SnapTone (1–5)", "Bloco AMP · SnapTone (1–5)"],
    "Bloque DST · SnapTone (1–5)": ["DST Block · SnapTone (1–5)", "Bloco DST · SnapTone (1–5)"],
    "Compatible nativo NAM A2 Lite 48kHz.": ["Native NAM A2 Lite 48kHz compatible.", "Compatível nativo NAM A2 Lite 48kHz."],
    "Compatible nativo NAM A2 Lite 48kHz en tu GP-200.": ["Native NAM A2 Lite 48kHz compatible on your GP-200.", "Compatível nativo NAM A2 Lite 48kHz na sua GP-200."],
    "Captura de cabina / IR: solo se permite en el apartado de IRs.": ["Cab / IR capture: only allowed in the IR section.", "Captura de gabinete / IR: permitida apenas na seção de IRs."],
    "Captura de cabina / IR: solo se carga en el apartado de IRs.": ["Cab / IR capture: only loads into the IR section.", "Captura de gabinete / IR: só carrega na seção de IRs."],
    "Conversión automática a SnapTone.": ["Automatic SnapTone conversion.", "Conversão automática para SnapTone."],
    "El bloque NAM solo acepta NAM A2 Lite. Se convierte automáticamente a SnapTone.": [
      "The NAM block only accepts NAM A2 Lite. Automatically converts to SnapTone.",
      "O bloco NAM aceita apenas NAM A2 Lite. Converte automaticamente para SnapTone.",
    ],
    "Canal: Estable (main)": ["Channel: Stable (main)", "Canal: Estável (main)"],
    "Canal: Desarrollador (dev)": ["Channel: Developer (dev)", "Canal: Desenvolvedor (dev)"],
    "Consultando servidor OTA en la nube...": ["Checking cloud OTA server...", "Consultando servidor OTA na nuvem..."],
    "No se pudo leer version.json de la nube": ["Could not read cloud version.json", "Não foi possível ler version.json da nuvem"],
    "Modo Desarrollador activado (Canal DEV)": ["Developer Mode enabled (DEV channel)", "Modo Desenvolvedor ativado (Canal DEV)"],
    "Modo Desarrollador desactivado (Canal Estable)": ["Developer Mode disabled (Stable channel)", "Modo Desenvolvedor desativado (Canal Estável)"],
    "Auto-actualización activada": ["Auto-update enabled", "Atualização automática ativada"],
    "Auto-actualización pausada": ["Auto-update paused", "Atualização automática pausada"],
    "Leyendo presets de la PC...": ["Reading presets from PC...", "Lendo presets do PC..."],
    "Descargando e instalando...": ["Downloading & installing...", "Baixando e instalando..."],
    "⬇ Instalar en GP-200": ["⬇ Install on GP-200", "⬇ Instalar na GP-200"],
    "⬇ Cargar": ["⬇ Load", "⬇ Carregar"],

    // === Full v2.0.0 Coverage (PC + Android + Stage + Converter + Organizer + Vault + Firmware + Music) ===
    "Conectando a la GP-200...": ["Connecting to GP-200...", "Conectando à GP-200..."],
    "Entrada": ["Input", "Entrada"],
    "Salida": ["Output", "Saída"],
    "Borrar": ["Clear", "Limpar"],
    "✕ Cancelar": ["✕ Cancel", "✕ Cancelar"],
    "Todo": ["All", "Tudo"],
    "Todos": ["All", "Todos"],
    "Ver": ["Show", "Ver"],
    "Ocultar ▴": ["Hide ▴", "Ocultar ▴"],
    "Ajustes": ["Settings", "Ajustes"],
    "Ajustes ▾": ["Settings ▾", "Ajustes ▾"],
    "Limpiar": ["Clear", "Limpar"],
    "Enviar": ["Send", "Enviar"],
    "Restaurar": ["Restore", "Restaurar"],
    "Probar": ["Test", "Testar"],
    "▶ Probar": ["▶ Test", "▶ Testar"],
    "▶ Probar GP-200": ["▶ Test GP-200", "▶ Testar GP-200"],
    "Grabar": ["Record", "Gravar"],
    "● Grabar": ["● Record", "● Gravar"],
    "Modelo": ["Model", "Modelo"],
    "modelos": ["models", "modelos"],
    "MODELOS": ["MODELS", "MODELOS"],
    "Modelo / Efecto": ["Model / Effect", "Modelo / Efeito"],
    "ACCIÓN": ["ACTION", "AÇÃO"],
    "Sin asignar": ["Unassigned", "Não atribuído"],
    "Sin conexión": ["Offline", "Sem conexão"],
    "Local listo": ["Local ready", "Local pronto"],
    "● MODO UPDATE": ["● UPDATE MODE", "● MODO UPDATE"],
    "Barra de estado": ["Status bar", "Barra de status"],
    "Error:": ["Error:", "Erro:"],
    "Vivo": ["Live", "Ao Vivo"],
    "Nube": ["Cloud", "Nuvem"],
    "Bancos": ["Banks", "Bancos"],
    "Capturas": ["Captures", "Capturas"],
    "Lista": ["List", "Lista"],
    "Lista (auto)": ["List (auto)", "Lista (auto)"],
    "Nombre A–Z": ["Name A–Z", "Nome A–Z"],
    "Comunidad": ["Community", "Comunidade"],
    "En tu GP-200": ["On your GP-200", "Na sua GP-200"],
    "Vacía": ["Empty", "Vazia"],
    "Por Preset": ["Per Preset", "Por Preset"],
    "Serie": ["Series", "Série"],
    "Paralelo": ["Parallel", "Paralelo"],
    "En Serie": ["In Series", "Em Série"],
    "En Paralelo": ["In Parallel", "Em Paralelo"],
    "Acento": ["Accent", "Acento"],
    "Suave": ["Soft", "Suave"],
    "Compás": ["Meter", "Compasso"],
    "Escenario": ["Stage", "Palco"],
    "Conversor": ["Converter", "Conversor"],
    "Modo Escenario": ["Stage Mode", "Modo Palco"],
    "MODO ESCENARIO · LIVE STUDIO": ["STAGE MODE · LIVE STUDIO", "MODO PALCO · LIVE STUDIO"],
    "✕ Salir": ["✕ Exit", "✕ Sair"],
    "✕ Salir del Afinador": ["✕ Exit Tuner", "✕ Sair do Afinador"],
    "Afinador ON": ["Tuner ON", "Afinador ON"],
    "Afinador OFF": ["Tuner OFF", "Afinador OFF"],
    "Activar Afinador": ["Enable Tuner", "Ativar Afinador"],
    "Guardar archivo": ["Save file", "Salvar arquivo"],
    "Guardar Banco": ["Save Bank", "Salvar Banco"],
    "Guardar Flash": ["Save Flash", "Salvar Flash"],
    "Guardar en Flash": ["Save to Flash", "Salvar na Flash"],
    "Guardar en Mod": ["Save to Mod", "Salvar em Mod"],
    "Guardar en Stock": ["Save to Stock", "Salvar em Stock"],
    "Seleccionar todos": ["Select all", "Selecionar todos"],
    "Instalar en GP-200": ["Install on GP-200", "Instalar na GP-200"],
    "Editor local sin pedalera": ["Local editor without pedal", "Editor local sem pedaleira"],
    "Red local · Conectar ›": ["Local network · Connect ›", "Rede local · Conectar ›"],
    "Cadena A": ["Chain A", "Cadeia A"],
    "Cadena B": ["Chain B", "Cadeia B"],
    "Entrada (Pre)": ["Input (Pre)", "Entrada (Pre)"],
    "Salida (Post)": ["Output (Post)", "Saída (Post)"],
    "MEZCLA Y ESTÉREO (A / B)": ["MIX & STEREO (A / B)", "MIX E ESTÉREO (A / B)"],
    "Ø Fase B": ["Ø Phase B", "Ø Fase B"],
    "Ø FASE B": ["Ø PHASE B", "Ø FASE B"],
    "Arrastrá cualquier pedal arriba entre": ["Drag any pedal above between", "Arraste qualquer pedal acima entre"],
    "Tip estéreo: poné un bloque": ["Stereo tip: place a", "Dica estéreo: coloque um bloco"],
    "estéreo real": ["true stereo", "estéreo real"],
    "en la zona": ["block in the", "na zona"],
    "(ej. Reverb o Delay estéreo) para mantener la apertura L/R de Pan A/B.": ["zone (e.g. stereo Reverb or Delay) to preserve Pan A/B L/R width.", "(ex. Reverb ou Delay estéreo) para manter a abertura L/R do Pan A/B."],
    "ALINEACIÓN DE FASE (SAMPLES)": ["PHASE ALIGNMENT (SAMPLES)", "ALINHAMENTO DE FASE (SAMPLES)"],
    "ALINEACIÓN DE FASE": ["PHASE ALIGNMENT", "ALINHAMENTO DE FASE"],
    "PANEO ESTÉREO A / B": ["STEREO PAN A / B", "PAN ESTÉREO A / B"],
    "PLANTILLAS DE RUTEO PARALELO": ["PARALLEL ROUTING TEMPLATES", "MODELOS DE ROTEAMENTO PARALELO"],
    "PUNTOS DE DIVISIÓN (11 BLOQUES)": ["SPLIT POINTS (11 BLOCKS)", "PONTOS DE DIVISÃO (11 BLOCOS)"],
    "OFF · Cadena en serie": ["OFF · Series chain", "OFF · Cadeia em série"],
    "Mod 0.8: Usá un bloque estéreo real después del punto FIN para conservar la separación estéreo.": ["Mod 0.8: Place a true stereo block after the END point to preserve stereo separation.", "Mod 0.8: Use um bloco estéreo real após o ponto FIM para manter a separação estéreo."],
    "↑ SEND (SALIDA AL LOOP EXTERNO)": ["↑ SEND (TO EXTERNAL LOOP)", "↑ SEND (SAÍDA PARA LOOP EXTERNO)"],
    "↓ RETURN (RETORNO DEL LOOP)": ["↓ RETURN (FROM EXTERNAL LOOP)", "↓ RETURN (RETORNO DO LOOP)"],
    "↑ SEND (SALIDA)": ["↑ SEND (OUTPUT)", "↑ SEND (SAÍDA)"],
    "↓ RETURN (RETORNO)": ["↓ RETURN (RETURN)", "↓ RETURN (RETORNO)"],
    "Activá Dual Chain para usar tus pedales físicos en el FX Loop junto con las 2 cadenas paralelas.": ["Enable Dual Chain to use your physical pedals in the FX Loop alongside the 2 parallel chains.", "Ative o Dual Chain para usar seus pedais físicos no FX Loop junto com as 2 cadeias paralelas."],
    "Aplicar FX Loop": ["Apply FX Loop", "Aplicar FX Loop"],
    "Aplicar FX": ["Apply FX", "Aplicar FX"],
    "Ajuste numérico manual de cortes (Start / Split / End)": ["Manual numeric split points (Start / Split / End)", "Ajuste numérico manual de cortes (Start / Split / End)"],
    "Aplicar cortes": ["Apply splits", "Aplicar cortes"],
    "En esta rama (vacía)": ["In this branch (empty)", "Neste ramo (vazio)"],
    "Activá Dual Chain arriba para combinar tus 2 cadenas con el FX Loop físico.": ["Enable Dual Chain above to combine both chains with the physical FX Loop.", "Ative o Dual Chain acima para combinar suas 2 cadeias com o FX Loop físico."],
    "Solo Dual Chain (el FX Loop externo queda desactivado).": ["Dual Chain only (external FX Loop disabled).", "Apenas Dual Chain (FX Loop externo desativado)."],
    "Salida del FX Loop físico (SEND)": ["Physical FX Loop send (SEND)", "Saída do FX Loop físico (SEND)"],
    "Retorno del FX Loop físico (RETURN)": ["Physical FX Loop return (RETURN)", "Retorno do FX Loop físico (RETURN)"],
    "Divide los bloques centrales en dos cadenas paralelas A y B": ["Splits center blocks into two parallel chains A and B", "Divide os blocos centrais em duas cadeias paralelas A e B"],
    "Deja la cadena principal limpia en A y efectos de tiempo en B": ["Keeps main dry/amp chain on A and time effects on B", "Mantém a cadeia principal em A e efeitos de tempo em B"],
    "Centra Pan A y Pan B en 0": ["Center Pan A and Pan B to 0", "Centraliza Pan A e Pan B em 0"],
    "Cerrar panel Dual Chain": ["Close Dual Chain panel", "Fechar painel Dual Chain"],
    "Invertir fase de la Cadena B (útil si notás sonido hueco al mezclar 2 amplis)": ["Invert Chain B phase (useful if blending 2 amps sounds hollow)", "Inverter fase da Cadeia B (útil se o som soar oco ao misturar 2 amps)"],
    "Invertir polaridad de Cadena B": ["Invert Chain B polarity", "Inverter polaridade da Cadeia B"],
    "Click para 50/50": ["Click for 50/50", "Clique para 50/50"],
    "Tocar para 50/50": ["Tap for 50/50", "Toque para 50/50"],
    "Click para centrar (C)": ["Click to center (C)", "Clique para centralizar (C)"],
    "Tocar para centrar": ["Tap to center", "Toque para centralizar"],
    "Click para 0 smp": ["Click for 0 smp", "Clique para 0 smp"],
    "Tocar para 0 smp": ["Tap for 0 smp", "Toque para 0 smp"],
    "Activar o desactivar Dual Chain": ["Enable or disable Dual Chain", "Ativar ou desativar Dual Chain"],
    "Efectos estéreo paralelos (6|8|10)": ["Parallel stereo effects (6|8|10)", "Efeitos estéreo paralelos (6|8|10)"],
    "Split total de punta a punta (0|5|11)": ["Full end-to-end split (0|5|11)", "Split total de ponta a ponta (0|5|11)"],
    "GP-Snap · Escenas y CTRL": ["GP-Snap · Scenes & CTRL", "GP-Snap · Cenas e CTRL"],
    "GP-Snap · Escenas y CTRLs": ["GP-Snap · Scenes & CTRLs", "GP-Snap · Cenas e CTRLs"],
    "Configurá nombres en el LCD, 4 CTRLs por escena y Tap Tempo en vivo vía 0x200C.": ["Configure LCD names, 4 CTRLs per scene, and live Tap Tempo via 0x200C.", "Configure nomes no LCD, 4 CTRLs por cena e Tap Tempo ao vivo via 0x200C."],
    "TAP TEMPO DE GP-SNAP": ["GP-SNAP TAP TEMPO", "TAP TEMPO DO GP-SNAP"],
    "Bloques invitados (Delay/Reverb): 0 activos": ["Guest blocks (Delay/Reverb): 0 active", "Blocos convidados (Delay/Reverb): 0 ativos"],
    "Tip GP-Snap 1.0.0: al tocar una escena desde la PC suena al instante en tu GP-200; para encender los LEDs/LCD de Modo Escena en el pedal hacé doble toque físico en": ["GP-Snap 1.0.0 tip: tapping a scene from PC sounds immediately on your GP-200; to light up Scene Mode LEDs/LCD on the pedal, physically double-tap", "Dica GP-Snap 1.0.0: ao tocar uma cena no PC ela soa na hora na GP-200; para acender os LEDs/LCD do Modo Cena no pedal dê um toque duplo físico em"],
    "Capturar Escena A": ["Capture Scene A", "Capturar Cena A"],
    "Elegí el nombre visible en el LCD de tu GP-200 (1–16 caracteres).": ["Choose the name shown on your GP-200 LCD (1–16 characters).", "Escolha o nome exibido no LCD da sua GP-200 (1–16 caracteres)."],
    "NOMBRE EN EL LCD DE LA PEDALERA": ["PEDAL LCD NAME", "NOME NO LCD DA PEDALEIRA"],
    "● Guardar Escena en GP-Snap": ["● Save Scene to GP-Snap", "● Salvar Cena no GP-Snap"],
    "Editar nombres de escenas, 4 CTRLs por escena y Tap Tempo de GP-Snap": ["Edit scene names, 4 CTRLs per scene and GP-Snap Tap Tempo", "Editar nomes de cenas, 4 CTRLs por cena e Tap Tempo do GP-Snap"],
    "CTRLs de la escena GP-Snap": ["GP-Snap scene CTRLs", "CTRLs da cena GP-Snap"],
    "AJUSTES GP-SNAP (GROOVE GURUS)": ["GP-SNAP SETTINGS (GROOVE GURUS)", "AJUSTES GP-SNAP (GROOVE GURUS)"],
    "Ir a este preset con escenas GP-Snap guardadas": ["Jump to this preset with saved GP-Snap scenes", "Ir para este preset com cenas GP-Snap salvas"],
    "Esto se guardará al pulsar «● Capturar»": ["This will be saved when clicking '● Capture'", "Isso será salvo ao clicar em '● Capturar'"],
    "Ej: CLEAN, CRUNCH, SOLO...": ["e.g. CLEAN, CRUNCH, SOLO...", "Ex.: CLEAN, CRUNCH, SOLO..."],
    "Looper, Afinador & Vivo": ["Looper, Tuner & Live", "Looper, Afinador e Ao Vivo"],
    "MIDI, Clock & Sistema": ["MIDI, Clock & System", "MIDI, Clock e Sistema"],
    "Entrada, Salida, Cabina y Pantalla": ["Input, Output, Cab & Display", "Entrada, Saída, Gabinete e Tela"],
    "ENTRADA (IN), SALIDA (OUT) & PANTALLA": ["INPUT (IN), OUTPUT (OUT) & DISPLAY", "ENTRADA (IN), SAÍDA (OUT) E TELA"],
    "Volumen maestro de salida, impedancia/nivel de guitarra, No CAB por canal (L/R), Auto CAB Match y vista LCD.": ["Master output volume, guitar input level/impedance, per-channel No CAB (L/R), Auto CAB Match, and LCD view.", "Volume master de saída, nível/impedância da guitarra, No CAB por canal (L/R), Auto CAB Match e visão LCD."],
    "VOLUMEN MAESTRO GLOBAL (SALIDA PRINCIPAL)": ["GLOBAL MASTER VOLUME (MAIN OUT)", "VOLUME MASTER GLOBAL (SAÍDA PRINCIPAL)"],
    "Controlá la señal Wet/Dry que sale por USB a tu DAW en PC, el envío AUX a USB y el volumen de monitoreo.": ["Control the Wet/Dry USB signal sent to your DAW, AUX-to-USB routing, and monitoring volume.", "Controle o sinal Wet/Dry que sai via USB para sua DAW, envio AUX para USB e volume de monitoração."],
    "No CAB L": ["No CAB L", "No CAB L"],
    "No CAB R": ["No CAB R", "No CAB R"],
    "Pantalla LCD": ["LCD Display", "Tela LCD"],
    "Wet (Efectos)": ["Wet (Effects)", "Wet (Efeitos)"],
    "ON (Grabar AUX por USB)": ["ON (Record AUX via USB)", "ON (Gravar AUX via USB)"],
    "CURVAS RÁPIDAS": ["QUICK CURVES", "CURVAS RÁPIDAS"],
    "En Vivo FOH": ["Live FOH", "Ao Vivo FOH"],
    "Cortar Mezcla": ["Cut Mix", "Cortar Mix"],
    "Clean / Acústica": ["Clean / Acoustic", "Clean / Acústico"],
    "Clean / Acúst.": ["Clean / Acoust.", "Clean / Acúst."],
    "Solo Freq ·": ["Freq only ·", "Só Freq ·"],
    "Solo Gain · Rueda = Q": ["Gain only · Wheel = Q", "Só Gain · Roda = Q"],
    "Tocá la gráfica para abrir el": ["Tap the graph to open the", "Toque no gráfico para abrir o"],
    "· Arrastrá nodos": ["· Drag nodes", "· Arraste os nós"],
    "Restablecer todas las bandas a 0 dB y cortes en OFF": ["Reset all bands to 0 dB and cuts to OFF", "Redefinir todas as bandas para 0 dB e cortes em OFF"],
    "Limpia graves sub-95Hz, suaviza 280Hz y corta fizz >7.5kHz para consola en vivo": ["Cleans sub-95Hz lows, smooths 280Hz, and tames >7.5kHz fizz for live FOH", "Limpa graves abaixo de 95Hz, suaviza 280Hz e corta fizz >7.5kHz para PA ao vivo"],
    "Calidez extra en graves y agudos domados para monitores FRFR": ["Extra low-end warmth and tamed highs for FRFR monitors", "Mais corpo nos graves e agudos domados para monitores FRFR"],
    "Empuje en medios 1.6 kHz y presencia 3.5 kHz para destacar en banda": ["1.6 kHz midrange push and 3.5 kHz presence to cut through a full band", "Reforço de médios em 1.6 kHz e presença em 3.5 kHz para se destacar na banda"],
    "Limpio cristalino con aire en 6.5 kHz y menos barro en 240 Hz": ["Sparkling clean with 6.5 kHz air and less mud at 240 Hz", "Limpo cristalino com brilho em 6.5 kHz e menos lama em 240 Hz"],
    "Abrir Global EQ en pantalla completa horizontal": ["Open Global EQ in landscape fullscreen", "Abrir Global EQ em tela cheia horizontal"],
    "MIDI In Source está en «DIN Only»": ["MIDI In Source is set to 'DIN Only'", "MIDI In Source está em 'DIN Only'"],
    "— para controlar Afinador, Looper y CTRL desde la PC por USB, pasalo a": ["— to control Tuner, Looper & CTRL from PC over USB, switch it to", "— para controlar Afinador, Looper e CTRL do PC via USB, mude para"],
    "— activá USB-MIDI (Mixed) para que Afinador, Looper y CTRL respondan desde el celu.": ["— enable USB-MIDI (Mixed) so Tuner, Looper & CTRL respond from your phone.", "— ative USB-MIDI (Mixed) para que Afinador, Looper e CTRL respondam pelo celular."],
    "Activar USB-MIDI (Mixed)": ["Enable USB-MIDI (Mixed)", "Ativar USB-MIDI (Mixed)"],
    "Afinador, Tempo & Navegación": ["Tuner, Tempo & Navigation", "Afinador, Tempo e Navegação"],
    "AFINADOR & NAVEGACIÓN (MIDI CC)": ["TUNER & NAVIGATION (MIDI CC)", "AFINADOR E NAVEGAÇÃO (MIDI CC)"],
    "Control directo en vivo sobre la GP-200 vía USB-MIDI CC oficial.": ["Direct live control over your GP-200 via official USB-MIDI CC.", "Controle direto ao vivo da GP-200 via USB-MIDI CC oficial."],
    "AFINADOR HARDWARE (CC 58)": ["HARDWARE TUNER (CC 58)", "AFINADOR HARDWARE (CC 58)"],
    "Aplicar BPM": ["Apply BPM", "Aplicar BPM"],
    "NAVEGACIÓN RÁPIDA DE BANCOS Y PRESETS": ["QUICK BANK & PRESET NAVIGATION", "NAVEGAÇÃO RÁPIDA DE BANCOS E PRESETS"],
    "Grabá, reproducí, invertí y ajustá niveles del Looper integrado.": ["Record, play, reverse, and adjust levels of the built-in Looper.", "Grave, reproduza, inverta e ajuste níveis do Looper integrado."],
    "Borrar Loop": ["Clear Loop", "Limpar Loop"],
    "VELOCIDAD (CC 63)": ["SPEED (CC 63)", "VELOCIDADE (CC 63)"],
    "DIRECCIÓN (CC 64)": ["DIRECTION (CC 64)", "DIREÇÃO (CC 64)"],
    "UBICACIÓN (CC 68)": ["POSITION (CC 68)", "POSIÇÃO (CC 68)"],
    "Pre (Antes FX)": ["Pre (Before FX)", "Pre (Antes dos FX)"],
    "Vol. Grabación (CC 66)": ["Record Vol. (CC 66)", "Vol. Gravação (CC 66)"],
    "Vol. Reproducción (CC 67)": ["Playback Vol. (CC 67)", "Vol. Reprodução (CC 67)"],
    "Vol. Grabación Looper": ["Looper Record Vol.", "Vol. Gravação Looper"],
    "Vol. Reproducción Looper": ["Looper Playback Vol.", "Vol. Reprodução Looper"],
    "Pedal EXP 1, Volumen de Preset & Switches CTRL 1–8": ["EXP 1 Pedal, Preset Volume & CTRL 1–8 Switches", "Pedal EXP 1, Volume do Preset e Switches CTRL 1–8"],
    "Dispará en vivo los 8 CTRL del preset actual o barré el pedal EXP 1 desde la PC.": ["Trigger the current preset's 8 CTRLs live or sweep EXP 1 directly from PC.", "Acione ao vivo os 8 CTRLs do preset atual ou mova o pedal EXP 1 pelo PC."],
    "Volumen Preset (CC 7)": ["Preset Volume (CC 7)", "Volume do Preset (CC 7)"],
    "¿Querés asignar qué parámetros controla EXP1 / EXP2, CTRL o Quick Knobs en el preset actual?": ["Want to assign which parameters EXP1 / EXP2, CTRL, or Quick Knobs control in this preset?", "Quer atribuir quais parâmetros o EXP1 / EXP2, CTRL ou Quick Knobs controlam neste preset?"],
    "Abrir EXP / CTRL del Preset": ["Open Preset EXP / CTRL", "Abrir EXP / CTRL do Preset"],
    "Caja de Ritmos (Drum Machine)": ["Drum Machine", "Bateria Eletrônica (Drum Machine)"],
    "Caja de Ritmos GP-200": ["GP-200 Drum Machine", "Bateria Eletrônica GP-200"],
    "100 patrones de batería + volumen y BPM en vivo": ["100 drum patterns + live volume & BPM", "100 ritmos de bateria + volume e BPM ao vivo"],
    "Conectá tu GP-200 (USB-C o Wi-Fi) para usar la caja de ritmos.": ["Connect your GP-200 (USB-C or Wi-Fi) to use the drum machine.", "Conecte sua GP-200 (USB-C ou Wi-Fi) para usar a bateria."],
    "Editor de Patrón": ["Pattern Editor", "Editor de Ritmo"],
    "Tocá una celda para agregar o quitar un golpe. Los cambios se aplican en vivo a la RAM de la pedalera.": ["Tap a cell to add or remove a hit. Changes apply live to pedal RAM.", "Toque numa célula para adicionar ou remover uma batida. Alterações aplicam ao vivo na RAM do pedal."],
    "Tocá una celda: normal → acento → suave → quitar.": ["Tap a cell: normal → accent → soft → remove.", "Toque numa célula: normal → acento → suave → remover."],
    "Aplicar duración": ["Apply length", "Aplicar duração"],
    "Máx. 4 golpes/paso": ["Max 4 hits/step", "Máx. 4 batidas/passo"],
    "Click cicla: normal → acento → suave → quitar · Los cambios viven en RAM hasta «Guardar en Flash».": ["Click cycles: normal → accent → soft → remove · Changes live in RAM until 'Save to Flash'.", "Clique alterna: normal → acento → suave → remover · Alterações ficam na RAM até 'Salvar na Flash'."],
    "Pulsos por compás": ["Beats per bar", "Tempos por compasso"],
    "Unidad de compás": ["Beat unit", "Unidade de tempo"],
    "Cantidad de compases": ["Number of bars", "Quantidade de compassos"],
    "Sistema & Estado de la GP-200": ["GP-200 System & Status", "Sistema e Status da GP-200"],
    "SISTEMA & CAPACIDADES DEL HARDWARE": ["SYSTEM & HARDWARE CAPABILITIES", "SISTEMA E CAPACIDADES DO HARDWARE"],
    "Información del hardware conectado, capacidades activas del firmware y ajustes exclusivos de la pantalla del pedal.": ["Connected hardware details, active firmware capabilities, and pedal-screen-only settings.", "Informações do hardware conectado, recursos ativos do firmware e ajustes exclusivos da tela do pedal."],
    "Ir a Actualizar FW": ["Go to FW Update", "Ir para Atualizar FW"],
    "CAPACIDADES ACTIVAS (MX42 / FIRMWARE)": ["ACTIVE CAPABILITIES (MX42 / FIRMWARE)", "RECURSOS ATIVOS (MX42 / FIRMWARE)"],
    "Ajustes solo en la pantalla física del pedal:": ["Pedal physical screen settings only:", "Ajustes somente na tela física do pedal:"],
    "Valeton no expone por USB el": ["Valeton does not expose over USB the", "A Valeton não expõe via USB o"],
    "Brillo del LCD": ["LCD Brightness", "Brilho do LCD"],
    ", el": [",", ", o"],
    "Idioma de pantalla": ["Screen Language", "Idioma da tela"],
    ", la": [",", ", a"],
    "Calibración física del pedal EXP": ["Physical EXP pedal calibration", "Calibração física do pedal EXP"],
    "ni los": ["nor", "nem as"],
    "Colores LED de Footswitches": ["Footswitch LED colors", "Cores LED dos Footswitches"],
    "(Mod Goaltoday → menú Global → LED Color). El resto de los parámetros globales de la GP-200 están todos acá arriba.": ["(Goaltoday Mod → Global menu → LED Color). All other GP-200 global parameters are right above.", "(Mod Goaltoday → menu Global → LED Color). Todos os demais parâmetros globais da GP-200 estão logo acima."],
    "Nota: Brillo LCD, Idioma de pantalla, Calibración EXP y Colores LED (Goaltoday) solo se ajustan desde la pantalla física de la GP-200 porque Valeton no los expone por USB-MIDI.": ["Note: LCD Brightness, Screen Language, EXP Calibration & LED Colors (Goaltoday) can only be set on the GP-200 physical screen because Valeton does not expose them over USB-MIDI.", "Nota: Brilho do LCD, Idioma da tela, Calibração EXP e Cores LED (Goaltoday) só podem ser ajustados na tela física da GP-200 pois a Valeton não os expõe via USB-MIDI."],
    "Tabla de Referencia MIDI CC (Interactiva)": ["Interactive MIDI CC Reference Table", "Tabela de Referência MIDI CC (Interativa)"],
    "TABLA INTERACTIVA MIDI CC": ["INTERACTIVE MIDI CC TABLE", "TABELA INTERATIVA MIDI CC"],
    "Buscar CC o función (tuner, looper, vol)...": ["Search CC or function (tuner, looper, vol)...", "Buscar CC ou função (tuner, looper, vol)..."],
    "Conectate a tu PC con la GP-200 para ver y probar todos los MIDI CC.": ["Connect to your PC with GP-200 to view and test all MIDI CCs.", "Conecte ao seu PC com a GP-200 para ver e testar todos os MIDI CCs."],
    "Wait (esperar confirmación)": ["Wait (wait for confirmation)", "Wait (aguardar confirmação)"],
    "Conectate a tu PC con la GP-200 para editar los 8 footswitches.": ["Connect to your PC with GP-200 to edit all 8 footswitches.", "Conecte ao seu PC com a GP-200 para editar os 8 footswitches."],
    "Sin lectura todavía.": ["Not read yet.", "Sem leitura ainda."],
    "CONFIGURACIÓN MIDI & CLOCK": ["MIDI & CLOCK SETTINGS", "CONFIGURAÇÃO MIDI E CLOCK"],
    "Conectate a tu PC con la GP-200 para leer la información del sistema.": ["Connect to your PC with GP-200 to read system information.", "Conecte ao seu PC com a GP-200 para ler as informações do sistema."],
    "NAM (Capturas TONE3000 & 32 Slots)": ["NAM (TONE3000 Captures & 32 Slots)", "NAM (Capturas TONE3000 e 32 Slots)"],
    "IRs (Cabinas TONE3000 & 20 User IRs)": ["IRs (TONE3000 Cabs & 20 User IRs)", "IRs (Gabinetes TONE3000 e 20 User IRs)"],
    "Conversor Nativo NAM → SnapTone (.clo) & NAM A2 Lite": ["Native NAM → SnapTone (.clo) & NAM A2 Lite Converter", "Conversor Nativo NAM → SnapTone (.clo) e NAM A2 Lite"],
    "CONVERSOR NATIVO OFFLINE · WASM SIMD": ["OFFLINE NATIVE CONVERTER · WASM SIMD", "CONVERSOR NATIVO OFFLINE · WASM SIMD"],
    "Convertí cualquier archivo": ["Convert any", "Converta qualquer arquivo"],
    "Convertí cualquier captura": ["Convert any", "Converta qualquer captura"],
    "offline directo en Live Studio (con opción de embeber Cab IR": ["file offline right inside Live Studio (with optional embedded Cab IR", "offline direto no Live Studio (com opção de embutir Cab IR"],
    ") y subilo a los slots": [") and upload it to your slots", ") e envie para os slots"],
    "directo en tu celular (sin PC ni internet) a": ["capture directly on your phone (no PC or internet needed) to", "direto no celular (sem PC nem internet) para"],
    "y subila por USB-C OTG o Wi-Fi.": ["and upload via USB-C OTG or Wi-Fi.", "e envie via USB-C OTG ou Wi-Fi."],
    "✕ Quitar IR": ["✕ Remove IR", "✕ Remover IR"],
    "Seleccioná un archivo": ["Select a", "Selecione um arquivo"],
    "(A1 WaveNet o A2) para convertirlo a SnapTone GP-200 o NAM A2 Lite.": ["file (A1 WaveNet or A2) to convert to GP-200 SnapTone or NAM A2 Lite.", "(A1 WaveNet ou A2) para converter para SnapTone GP-200 ou NAM A2 Lite."],
    "Elegir archivo .nam": ["Choose .nam file", "Escolher arquivo .nam"],
    "Ningún archivo .nam seleccionado todavía.": ["No .nam file selected yet.", "Nenhum arquivo .nam selecionado ainda."],
    "SLOT DESTINO EN GP-200": ["TARGET SLOT ON GP-200", "SLOT DE DESTINO NA GP-200"],
    "Rápido (~12 s)": ["Fast (~12 s)", "Rápido (~12 s)"],
    "Modo Rápido (~15–25 s)": ["Fast Mode (~15–25 s)", "Modo Rápido (~15–25 s)"],
    "NOMBRE EN GP-200": ["NAME ON GP-200", "NOME NA GP-200"],
    "Nombre en GP-200 (ej. JCM800)": ["Name on GP-200 (e.g. JCM800)", "Nome na GP-200 (ex. JCM800)"],
    "Convertir y subir": ["Convert & upload", "Converter e enviar"],
    "Formato de destino": ["Target format", "Formato de destino"],
    "Calidad de destilación": ["Distillation quality", "Qualidade da destilação"],
    "Slots NAM en la GP-200": ["NAM Slots on GP-200", "Slots NAM na GP-200"],
    "MIS AMPLIS NAM EN GP-200 (01–32)": ["MY NAM AMPS ON GP-200 (01–32)", "MEUS AMPS NAM NA GP-200 (01–32)"],
    "Consultando slots NAM cargados en la pedalera...": ["Reading NAM slots loaded on the pedal...", "Consultando slots NAM carregados na pedaleira..."],
    "Los 32 slots internos de la pedalera: subí archivos": ["The pedal's 32 internal slots: upload", "Os 32 slots internos da pedaleira: envie arquivos"],
    ", renombrá directo en el pedal o respaldá todos en": ["files, rename directly on the pedal, or back up all as", ", renomeie direto no pedal ou faça backup de todos em"],
    "⬆ Subir .nam": ["⬆ Upload .nam", "⬆ Enviar .nam"],
    "⬆ Subir aquí": ["⬆ Upload here", "⬆ Enviar aqui"],
    "Mostrar los 32 slots (incluye vacíos)": ["Show all 32 slots (including empty)", "Mostrar os 32 slots (inclui vazios)"],
    "RENOMBRAR EN GP-200 (1–16 ASCII)": ["RENAME ON GP-200 (1–16 ASCII)", "RENOMEAR NA GP-200 (1–16 ASCII)"],
    "Renombrar slot NAM": ["Rename NAM slot", "Renomear slot NAM"],
    "Biblioteca Local de Capturas (.nam en tu PC)": ["Local Capture Library (.nam on your PC)", "Biblioteca Local de Capturas (.nam no PC)"],
    "BIBLIOTECA LOCAL (.NAM / .CLO)": ["LOCAL LIBRARY (.NAM / .CLO)", "BIBLIOTECA LOCAL (.NAM / .CLO)"],
    "BIBLIOTECA .NAM EN TU PC": [".NAM LIBRARY ON YOUR PC", "BIBLIOTECA .NAM NO SEU PC"],
    "BIBLIOTECA EN ESTE TELÉFONO (.NAM / .CLO)": ["LIBRARY ON THIS PHONE (.NAM / .CLO)", "BIBLIOTECA NESTE CELULAR (.NAM / .CLO)"],
    "Capturas guardadas o descargadas de TONE3000 listas para enviar a cualquier slot de tu GP-200.": ["Saved or TONE3000-downloaded captures ready to send to any GP-200 slot.", "Capturas salvas ou baixadas do TONE3000 prontas para enviar a qualquer slot da GP-200."],
    "Capturas descargadas o importadas listas para cargar en tu GP-200.": ["Downloaded or imported captures ready to load onto your GP-200.", "Capturas baixadas ou importadas prontas para carregar na GP-200."],
    "Slots User IR en GP-200 (01–20)": ["User IR Slots on GP-200 (01–20)", "Slots User IR na GP-200 (01–20)"],
    "MIS CABINAS USER IR EN GP-200 (01–20)": ["MY USER IR CABS ON GP-200 (01–20)", "MEUS GABINETES USER IR NA GP-200 (01–20)"],
    "Consultando cabinas IR cargadas en la pedalera...": ["Reading IR cabinets loaded on the pedal...", "Consultando gabinetes IR carregados na pedaleira..."],
    "Tocá un slot para seleccionarlo y cargar, renombrar o limpiar su impulso.": ["Tap a slot to select it and load, rename, or clear its impulse.", "Toque num slot para selecionar e carregar, renomear ou limpar seu impulso."],
    "⬆ Carga rápida .wav": ["⬆ Quick load .wav", "⬆ Carregamento rápido .wav"],
    "⬆ Subir IR (.wav)": ["⬆ Upload IR (.wav)", "⬆ Enviar IR (.wav)"],
    "Mostrar los 20 slots IR (incluye vacíos)": ["Show all 20 IR slots (including empty)", "Mostrar os 20 slots IR (inclui vazios)"],
    "BIBLIOTECA IR (.WAV) EN TU PC": ["IR LIBRARY (.WAV) ON YOUR PC", "BIBLIOTECA IR (.WAV) NO SEU PC"],
    "Impulsos guardados en tu carpeta ir-library.": ["Impulses saved in your ir-library folder.", "Impulsos salvos na sua pasta ir-library."],
    "Cargar & Previsualizar Impulso (.wav)": ["Load & Preview Impulse (.wav)", "Carregar e Visualizar Impulso (.wav)"],
    "Visualizá la respuesta en frecuencia antes de enviarla a la GP-200.": ["Preview the frequency response before sending it to your GP-200.", "Visualize a resposta de frequência antes de enviar para a GP-200."],
    "✕ Limpiar slot": ["✕ Clear slot", "✕ Limpar slot"],
    "Vaciar este slot User IR en la GP-200": ["Clear this User IR slot on GP-200", "Esvaziar este slot User IR na GP-200"],
    "TONE3000 · CAPTURAS NAM A2 LITE & IRs": ["TONE3000 · NAM A2 LITE CAPTURES & IRs", "TONE3000 · CAPTURAS NAM A2 LITE E IRs"],
    "Buscá capturas NAM (A2 Lite compatibles con GP-200) e IRs de la comunidad.": ["Search community NAM captures (GP-200 A2 Lite compatible) and IRs.", "Busque capturas NAM (A2 Lite compatíveis com GP-200) e IRs da comunidade."],
    "Buscá amplis, pedales y cabinas compatibles con tu GP-200.": ["Search amps, pedals, and cabs compatible with your GP-200.", "Busque amps, pedais e gabinetes compatíveis com sua GP-200."],
    "Todo el gear": ["All gear", "Todo o gear"],
    "Solo NAM": ["NAM Only", "Apenas NAM"],
    "Solo Cabinas IR": ["IR Cabs Only", "Apenas Gabinetes IR"],
    "Buscar cabinas IR (.wav) en TONE3000...": ["Search IR cabinets (.wav) on TONE3000...", "Buscar gabinetes IR (.wav) no TONE3000..."],
    "TONE3000 · Cabinas IR": ["TONE3000 · IR Cabinets", "TONE3000 · Gabinetes IR"],
    "Buscar capturas NAM (amplis, pedales) en TONE3000...": ["Search NAM captures (amps, pedals) on TONE3000...", "Buscar capturas NAM (amps, pedais) no TONE3000..."],
    "TONE3000 · Capturas NAM": ["TONE3000 · NAM Captures", "TONE3000 · Capturas NAM"],
    "Seleccionar varias capturas NAM o SnapTone para compartir": ["Select multiple NAM or SnapTone captures to share", "Selecionar várias capturas NAM ou SnapTone para compartilhar"],
    "Respaldar todos los NAM instalados en la GP-200 (.zip)": ["Back up all NAMs installed on GP-200 (.zip)", "Fazer backup de todos os NAMs instalados na GP-200 (.zip)"],
    "Actualizar lista local": ["Refresh local list", "Atualizar lista local"],
    "Seleccionar varios User IRs (.wav) para compartir": ["Select multiple User IRs (.wav) to share", "Selecionar vários User IRs (.wav) para compartilhar"],
    "CABINAS DE FÁBRICA (70) + SLOTS IR": ["FACTORY CABS (70) + IR SLOTS", "GABINETES DE FÁBRICA (70) + SLOTS IR"],
    "AMPLIFICADORES DE FÁBRICA": ["FACTORY AMPLIFIERS", "AMPLIFICADORES DE FÁBRICA"],
    "Ver modelos .nam": ["View .nam models", "Ver modelos .nam"],
    "solo acepta": ["only accepts", "aceita apenas"],
    "Guardá una copia completa de tus presets, escenas, NAMs e IRs para editarlos y compartirlos aunque no tengas la pedalera enchufada.": ["Save a full copy of your presets, scenes, NAMs, and IRs to edit and share even when your pedal isn't plugged in.", "Salve uma cópia completa dos seus presets, cenas, NAMs e IRs para editar e compartilhar mesmo sem a pedaleira conectada."],
    "Llevá tus presets, escenas, NAMs e IRs sin enchufar": ["Take your presets, scenes, NAMs & IRs offline", "Leve seus presets, cenas, NAMs e IRs sem conectar o pedal"],
    "↻ Sincronizar mi GP-200": ["↻ Sync my GP-200", "↻ Sincronizar minha GP-200"],
    "Sincronizar mi GP-200": ["Sync my GP-200", "Sincronizar minha GP-200"],
    "↻ Sincronizar GP-200": ["↻ Sync GP-200", "↻ Sincronizar GP-200"],
    "Sincronizar GP-200": ["Sync GP-200", "Sincronizar GP-200"],
    "Preparando sincronización...": ["Preparing sync...", "Preparando sincronização..."],
    "Sincronizando...": ["Syncing...", "Sincronizando..."],
    "0 pendientes": ["0 pending", "0 pendentes"],
    "⬆ Sincronizar pendientes con tu PC (.prst)": ["⬆ Sync pending with your PC (.prst)", "⬆ Sincronizar pendentes com seu PC (.prst)"],
    "Armá sonidos sin la pedalera o traelos desde tu celular.": ["Build tones without your pedal or bring them in from your phone.", "Monte timbres sem a pedaleira ou traga do seu celular."],
    "Bancos 01–08 (01-A a 08-D)": ["Banks 01–08 (01-A to 08-D)", "Bancos 01–08 (01-A a 08-D)"],
    "Bancos 09–16 (09-A a 16-D)": ["Banks 09–16 (09-A to 16-D)", "Bancos 09–16 (09-A a 16-D)"],
    "Bancos 17–24 (17-A a 24-D)": ["Banks 17–24 (17-A to 24-D)", "Bancos 17–24 (17-A a 24-D)"],
    "Bancos 25–32 (25-A a 32-D)": ["Banks 25–32 (25-A to 32-D)", "Bancos 25–32 (25-A a 32-D)"],
    "Bancos 33–40 (33-A a 40-D)": ["Banks 33–40 (33-A to 40-D)", "Bancos 33–40 (33-A a 40-D)"],
    "Bancos 41–48 (41-A a 48-D)": ["Banks 41–48 (41-A to 48-D)", "Bancos 41–48 (41-A a 48-D)"],
    "Bancos 49–56 (49-A a 56-D)": ["Banks 49–56 (49-A to 56-D)", "Bancos 49–56 (49-A a 56-D)"],
    "Bancos 57–64 (57-A a 64-D)": ["Banks 57–64 (57-A to 64-D)", "Bancos 57–64 (57-A a 64-D)"],
    "Todos los Bancos (01–64)": ["All Banks (01–64)", "Todos os Bancos (01–64)"],
    "Bancos 01–08": ["Banks 01–08", "Bancos 01–08"],
    "Bancos 09–16": ["Banks 09–16", "Bancos 09–16"],
    "Bancos 17–24": ["Banks 17–24", "Bancos 17–24"],
    "Bancos 25–32": ["Banks 25–32", "Bancos 25–32"],
    "Bancos 33–40": ["Banks 33–40", "Bancos 33–40"],
    "Bancos 41–48": ["Banks 41–48", "Bancos 41–48"],
    "Bancos 49–56": ["Banks 49–56", "Bancos 49–56"],
    "Bancos 57–64": ["Banks 57–64", "Bancos 57–64"],
    "Todos (01–64)": ["All (01–64)", "Todos (01–64)"],
    "BANCOS (01–64)": ["BANKS (01–64)", "BANCOS (01–64)"],
    "Solo Presets (256)": ["Presets Only (256)", "Apenas Presets (256)"],
    "Solo Presets": ["Presets Only", "Apenas Presets"],
    "Presets + Escenas": ["Presets + Scenes", "Presets + Cenas"],
    "Backup Presets + Escenas": ["Backup Presets + Scenes", "Backup Presets + Cenas"],
    "Banco OTG": ["OTG Bank", "Banco OTG"],
    "Organizador Drag & Drop · Presets, Bancos y Escenas": ["Drag & Drop Organizer · Presets, Banks & Scenes", "Organizador Drag & Drop · Presets, Bancos e Cenas"],
    "Organizador de Bancos": ["Bank Organizer", "Organizador de Bancos"],
    "Clic en un preset para escucharlo sin salir · Doble clic para abrir en el Editor · Arrastrá cualquier preset, banco o escena (⋮⋮) sobre otro para reorganizar al instante.": ["Click a preset to audition it without leaving · Double-click to open in Editor · Drag any preset, bank, or scene (⋮⋮) onto another to reorder instantly.", "Clique num preset para ouvir sem sair · Duplo clique para abrir no Editor · Arraste qualquer preset, banco ou cena (⋮⋮) sobre outro para reorganizar na hora."],
    "Arrastrá ⋮⋮ para mover presets, bancos o escenas": ["Drag ⋮⋮ to move presets, banks, or scenes", "Arraste ⋮⋮ para mover presets, bancos ou cenas"],
    "Al arrastrar:": ["On drag:", "Ao arrastar:"],
    "⇄ Intercambiar": ["⇄ Swap", "⇄ Trocar"],
    "↕ Mover / Desplazar": ["↕ Move / Shift", "↕ Mover / Deslocar"],
    "↕ Mover": ["↕ Move", "↕ Mover"],
    "Incluir Escenas": ["Include Scenes", "Incluir Cenas"],
    "ESCENAS DEL PRESET ACTUAL (A · B · C · D) · ARRASTRÁ PARA REORDENAR": ["CURRENT PRESET SCENES (A · B · C · D) · DRAG TO REORDER", "CENAS DO PRESET ATUAL (A · B · C · D) · ARRASTE PARA REORDENAR"],
    "ESCENAS DEL PRESET ACTUAL (A · B · C · D)": ["CURRENT PRESET SCENES (A · B · C · D)", "CENAS DO PRESET ATUAL (A · B · C · D)"],
    "Arrastrá una escena sobre otra": ["Drag one scene onto another", "Arraste uma cena sobre outra"],
    "Arrastrá ⋮⋮": ["Drag ⋮⋮", "Arraste ⋮⋮"],
    "Mover entre bancos lejanos (ej. Banco 01 ↔ Banco 50)": ["Move across distant banks (e.g. Bank 01 ↔ Bank 50)", "Mover entre bancos distantes (ex. Banco 01 ↔ Banco 50)"],
    "⇄ Intercambiar con": ["⇄ Swap with", "⇄ Trocar com"],
    "↕ Mover (desplazar) a": ["↕ Move (shift) to", "↕ Mover (deslocar) para"],
    "⧉ Copiar sobre": ["⧉ Copy over", "⧉ Copiar sobre"],
    "Aplicar Preset": ["Apply Preset", "Aplicar Preset"],
    "BANCO A BANCO (4 PRESETS)": ["BANK TO BANK (4 PRESETS)", "BANCO A BANCO (4 PRESETS)"],
    "⇄ Intercambiar bancos": ["⇄ Swap banks", "⇄ Trocar bancos"],
    "↕ Mover banco a": ["↕ Move bank to", "↕ Mover banco para"],
    "⧉ Copiar banco sobre": ["⧉ Copy bank over", "⧉ Copiar banco sobre"],
    "Aplicar Banco": ["Apply Bank", "Aplicar Banco"],
    "Preparando respaldo...": ["Preparing backup...", "Preparando backup..."],
    "Guardando archivos .prst y paquetes .gpscene...": ["Saving .prst files and .gpscene bundles...", "Salvando arquivos .prst e pacotes .gpscene..."],
    "⬇ Guardar .zip...": ["⬇ Save .zip...", "⬇ Salvar .zip..."],
    "NUBE DE PRESETS · COMUNIDAD": ["PRESET CLOUD · COMMUNITY", "NUVEM DE PRESETS · COMUNIDADE"],
    "Todas las fuentes": ["All sources", "Todas as fontes"],
    "Tocá Buscar o explorá los presets gratuitos de la comunidad.": ["Tap Search or browse free community presets.", "Toque em Buscar ou explore os presets gratuitos da comunidade."],
    "DESCARGADOS DE LA NUBE": ["DOWNLOADED FROM CLOUD", "BAIXADOS DA NUVEM"],
    "Presets Descargados de la Nube": ["Presets Downloaded from Cloud", "Presets Baixados da Nuvem"],
    "Guardados localmente en tu biblioteca": ["Saved locally in your library", "Salvos localmente na sua biblioteca"],
    "BACKUPS AUTOMÁTICOS · GP-200": ["AUTOMATIC BACKUPS · GP-200", "BACKUPS AUTOMÁTICOS · GP-200"],
    "Backups Automáticos": ["Automatic Backups", "Backups Automáticos"],
    "Respaldos locales de tus presets y escenas": ["Local backups of your presets & scenes", "Backups locais dos seus presets e cenas"],
    "⬇ Ver presets offline de tu PC": ["⬇ View offline presets on your PC", "⬇ Ver presets offline do seu PC"],
    "⬇ Importar y abrir": ["⬇ Import & open", "⬇ Importar e abrir"],
    "Buscar en tu GP-200 guardada...": ["Search your saved GP-200...", "Buscar na sua GP-200 salva..."],
    "Buscar preset guardado de tu GP-200...": ["Search saved preset from your GP-200...", "Buscar preset salvo da sua GP-200..."],
    "Importar archivo .prst o .json": ["Import .prst or .json file", "Importar arquivo .prst ou .json"],
    "Seleccionar varios presets offline para compartir": ["Select multiple offline presets to share", "Selecionar vários presets offline para compartilhar"],
    "Seleccionar varios presets, bancos o escenas para compartir": ["Select multiple presets, banks, or scenes to share", "Selecionar vários presets, bancos ou cenas para compartilhar"],
    "Compartir presets o bancos": ["Share presets or banks", "Compartilhar presets ou bancos"],
    "Mostrar u ocultar el organizador Drag & Drop": ["Show or hide Drag & Drop organizer", "Mostrar ou ocultar organizador Drag & Drop"],
    "Respaldo rápido solo de archivos .prst": ["Quick backup of .prst files only", "Backup rápido somente de arquivos .prst"],
    "Respalda los 256 presets junto con sus 4 Escenas (.prst + .gpscene + .zip)": ["Backs up all 256 presets along with their 4 Scenes (.prst + .gpscene + .zip)", "Faz backup dos 256 presets junto com suas 4 Cenas (.prst + .gpscene + .zip)"],
    "Deshace el último movimiento de presets, bancos o escenas": ["Undo the last preset, bank, or scene move", "Desfaz o último movimento de presets, bancos ou cenas"],
    "Buscar artista, canción o estilo...": ["Search artist, song, or style...", "Buscar artista, música ou estilo..."],
    "Pegá enlace directo a .prst o .zip...": ["Paste direct link to .prst or .zip...", "Cole o link direto para .prst ou .zip..."],
    "Respaldar el banco actual (4 presets .prst en .zip) por USB-C OTG": ["Back up current bank (4 .prst presets in .zip) over USB-C OTG", "Fazer backup do banco atual (4 presets .prst em .zip) via USB-C OTG"],
    "Filtrar 01-A o nombre...": ["Filter 01-A or name...", "Filtrar 01-A ou nome..."],
    "Filtrar por nombre, banco o slot...": ["Filter by name, bank, or slot...", "Filtrar por nome, banco ou slot..."],
    "Filtrar por nombre o slot...": ["Filter by name or slot...", "Filtrar por nome ou slot..."],
    "Conectá la GP-200 o tocá Leer rango": ["Connect GP-200 or click Read range", "Conecte a GP-200 ou toque em Ler faixa"],
    "Explorar Nube": ["Browse Cloud", "Explorar Nuvem"],
    "Todavía no descargaste presets de la Nube": ["No presets downloaded from Cloud yet", "Você ainda não baixou presets da Nuvem"],
    "Cuando importes cualquier preset desde": ["When you import any preset from", "Quando você importar qualquer preset de"],
    "o por URL, se guarda automáticamente acá en tu biblioteca local para que lo tengas siempre disponible incluso sin internet.": ["or by URL, it is automatically saved here in your local library so it's always available even offline.", "ou por URL, ele é salvo automaticamente aqui na sua biblioteca local para ficar sempre disponível mesmo sem internet."],
    "Sin bloques activos": ["No active blocks", "Sem blocos ativos"],
    "Error cargando descargados": ["Error loading downloads", "Erro ao carregar baixados"],
    "Todavía no hay backups guardados": ["No backups saved yet", "Ainda não há backups salvos"],
    "y se guarda automáticamente acá en tu biblioteca local con su archivo": ["and it is automatically saved here in your local library with its", "e é salvo automaticamente aqui na sua biblioteca local com seu arquivo"],
    "listo para descargar o importar preset por preset.": ["file ready to download or import preset by preset.", "pronto para baixar ou importar preset por preset."],
    "Leyendo presets del backup...": ["Reading backup presets...", "Lendo presets do backup..."],
    "Error cargando backups": ["Error loading backups", "Erro ao carregar backups"],
    "Soltá tu archivo en Live Studio": ["Drop your file into Live Studio", "Solte seu arquivo no Live Studio"],
    "Se detecta automáticamente el tipo y se carga en su sección": ["File type is auto-detected and loaded in the right section", "O tipo é detectado automaticamente e carregado na seção correta"],
    "Buscando Valeton GP-200 por USB...": ["Scanning for Valeton GP-200 over USB...", "Buscando Valeton GP-200 via USB..."],
    "GP-200 SIN DETECTAR": ["GP-200 NOT DETECTED", "GP-200 NÃO DETECTADA"],
    "Volver a detectar GP-200": ["Re-scan for GP-200", "Detectar GP-200 novamente"],
    "32 NAMs A2 Lite, Dual Chain con Pan A/B, Escenas y Drum Live 1/16 conservando tus NAMs.": ["32 NAM A2 Lite slots, Dual Chain with Pan A/B, Scenes, and 1/16 Drum Live while keeping your NAMs.", "32 NAMs A2 Lite, Dual Chain com Pan A/B, Cenas e Drum Live 1/16 preservando seus NAMs."],
    "80 amps/pedales inspirados en Neural DSP (Fortin, Petrucci, Gojira, Asato, Plini, Abasi, Morello, Parallax, Darkglass) + DSP real.": ["80 Neural DSP-inspired amps/pedals (Fortin, Petrucci, Gojira, Asato, Plini, Abasi, Morello, Parallax, Darkglass) + real DSP.", "80 amps/pedais inspirados na Neural DSP (Fortin, Petrucci, Gojira, Asato, Plini, Abasi, Morello, Parallax, Darkglass) + DSP real."],
    "4 Escenas A–D con 4 CTRLs por escena, VU estéreo, bloques invitados y parche GSP1 verificado.": ["4 Scenes A–D with 4 CTRLs per scene, stereo VU, guest blocks, and verified GSP1 patch.", "4 Cenas A–D com 4 CTRLs por cena, VU estéreo, blocos convidados e patch GSP1 verificado."],
    "Descarga e instala el firmware original V1.8.2 de fábrica en tu GP-200.": ["Download and install the original factory V1.8.2 firmware on your GP-200.", "Baixe e instale o firmware original V1.8.2 de fábrica na sua GP-200."],
    "ARCHIVO LOCAL": ["LOCAL FILE", "ARQUIVO LOCAL"],
    "Elegí cualquier .bin local (tntexplosivesltd, dkzT u otros mods), verificá FRMW/SHA-256 e instalalo.": ["Pick any local .bin (tntexplosivesltd, dkzT, or other mods), verify FRMW/SHA-256, and install it.", "Escolha qualquer .bin local (tntexplosivesltd, dkzT ou outros mods), verifique FRMW/SHA-256 e instale."],
    "Conservar mis capturas NAM actuales de la GP-200": ["Keep my current GP-200 NAM captures", "Preservar minhas capturas NAM atuais da GP-200"],
    "Proyecto independiente de Goaltoday · Live Studio descarga directo desde su fuente oficial.": ["Independent project by Goaltoday · Live Studio downloads directly from its official source.", "Projeto independente de Goaltoday · O Live Studio baixa direto da fonte oficial."],
    "GP Forge publica sus .bin gratis en su Discord oficial. Cargalo una vez acá y queda listo para instalar en 1 click.": ["GP Forge publishes free .bin builds on its official Discord. Load it once here and it stays ready for 1-click install.", "O GP Forge publica seus .bin grátis no Discord oficial. Carregue uma vez aqui e fica pronto para instalar em 1 clique."],
    "GP Forge publica sus archivos .bin gratis en su Discord oficial. Descargalo y arrastralo acá una sola vez para tenerlo listo en 1 click.": ["GP Forge publishes free .bin files on its official Discord. Download and drop it here once to keep it ready for 1-click install.", "O GP Forge publica seus arquivos .bin grátis no Discord oficial. Baixe e arraste aqui uma única vez para deixar pronto em 1 clique."],
    "Discord oficial (descargar .bin)": ["Official Discord (download .bin)", "Discord oficial (baixar .bin)"],
    "Cargar / Cambiar .bin": ["Load / Change .bin", "Carregar / Trocar .bin"],
    "Mod comunitario desarrollado por": ["Community mod developed by", "Mod comunitário desenvolvido por"],
    ". Live Studio descarga el parche GSP1 verificado directo desde su repositorio oficial.": [". Live Studio downloads the verified GSP1 patch directly from its official repository.", ". O Live Studio baixa o patch GSP1 verificado direto do repositório oficial."],
    "Firmware original de fábrica de": ["Original factory firmware by", "Firmware original de fábrica da"],
    ". Descargado directamente desde el portal oficial de soporte de Valeton.": [". Downloaded directly from Valeton's official support portal.", ". Baixado diretamente do portal oficial de suporte da Valeton."],
    "Arrastrá tu archivo": ["Drag your", "Arraste seu arquivo"],
    "acá o hacé click para seleccionarlo": ["file here or click to select", "aqui ou clique para selecionar"],
    "Verificación automática FRMW + SHA-256 antes de grabar": ["Automatic FRMW + SHA-256 verification before flashing", "Verificação automática FRMW + SHA-256 antes de gravar"],
    "Preparando actualización...": ["Preparing update...", "Preparando atualização..."],
    "No desconectes la GP-200.": ["Do not disconnect the GP-200.", "Não desconecte a GP-200."],
    "0 / 0 bloques": ["0 / 0 blocks", "0 / 0 blocos"],
    "Biblioteca local de archivos .bin y opciones avanzadas": ["Local .bin file library & advanced options", "Biblioteca local de arquivos .bin e opções avançadas"],
    "Probar Bootloader (solo lectura)": ["Test Bootloader (read-only)", "Testar Bootloader (somente leitura)"],
    "Biblioteca local de imágenes": ["Local image library", "Biblioteca local de imagens"],
    "Sin patchers descargados todavía.": ["No patchers downloaded yet.", "Nenhum patcher baixado ainda."],
    "✓ Imagen lista:": ["✓ Image ready:", "✓ Imagem pronta:"],
    "+ Nueva canción": ["+ New song", "+ Nova música"],
    "Elegí una canción": ["Choose a song", "Escolha uma música"],
    "Editar Canción": ["Edit Song", "Editar Música"],
    "Sincronizado con tu Android": ["Synced with your Android", "Sincronizado com seu Android"],
    "Cargar audio": ["Load audio", "Carregar áudio"],
    "RAÍZ": ["ROOT", "TÔNICA"],
    "VER": ["VIEW", "VER"],
    "GRADOS DE LA ESCALA": ["SCALE DEGREES", "GRAUS DA ESCALA"],
    "PROGRESIONES · TOCÁ PARA OÍR": ["PROGRESSIONS · TAP TO HEAR", "PROGRESSÕES · TOQUE PARA OUVIR"],
    "TOCÁ UNA CUERDA": ["TAP A STRING", "TOQUE NUMA CORDA"],
    "Canciones, Acordes, Quintas, Afinador y Riffs": ["Songs, Chords, Circle of 5ths, Tuner & Riffs", "Músicas, Acordes, Quintas, Afinador e Riffs"],
    "Buscar canción o artista...": ["Search song or artist...", "Buscar música ou artista..."],
    "Vincular esta canción al preset actual de la GP-200": ["Link this song to the current GP-200 preset", "Vincular esta música ao preset atual da GP-200"],
    "Velocidad sin cambiar afinación": ["Speed without changing pitch", "Velocidade sem alterar a afinação"],
    "Entrada de audio (GP-200 USB o micrófono)": ["Audio input (GP-200 USB or microphone)", "Entrada de áudio (GP-200 USB ou microfone)"],
    "Nombre del riff...": ["Riff name...", "Nome do riff..."],
    "Título": ["Title", "Título"],
    "Tono (ej. Am, G)": ["Key (e.g. Am, G)", "Tom (ex. Am, G)"],
    "[Am]Escribí acordes entre corchetes...": ["[Am]Type chords inside brackets...", "[Am]Digite acordes entre colchetes..."],
    "¿Quitar vínculo GP-200?": ["Remove GP-200 link?", "Remover vínculo com GP-200?"],
    "¿Eliminar canción?": ["Delete song?", "Excluir música?"],
    "Sin suficientes acordes": ["Not enough chords", "Acordes insuficientes"],
    "SIN ACCESO AL MIC / USB": ["NO MIC / USB ACCESS", "SEM ACESSO AO MIC / USB"],
    "Sin canciones": ["No songs", "Sem músicas"],
    "Canción vacía. Tocá Editar para agregar letra y acordes.": ["Empty song. Tap Edit to add lyrics and chords.", "Música vazia. Toque em Editar para adicionar letra e acordes."],
    "Sin digitaciones": ["No fingerings", "Sem digitações"],
    "Sin digitaciones con este filtro.": ["No fingerings match this filter.", "Sem digitações para este filtro."],
    "Sin riffs grabados todavía.": ["No riffs recorded yet.", "Nenhum riff gravado ainda."],
    "Live Stage · Cancionero & Banda de Alabanza": ["Live Stage · Songbook & Worship Band", "Live Stage · Cifras e Banda de Louvor"],
    "Temas y Colores · Live Stage": ["Themes & Colors · Live Stage", "Temas e Cores · Live Stage"],
    "Colores de Acordes, Escalas y Círculo": ["Chord, Scale & Circle Colors", "Cores de Acordes, Escalas e Círculo"],
    "2. ESTILO DE PERILLAS": ["2. KNOB STYLE", "2. ESTILO DOS KNOBS"],
    "3. MODO DEMOSTRACIÓN (DEV)": ["3. DEMO MODE (DEV)", "3. MODO DEMONSTRAÇÃO (DEV)"],
    "Apariencia y Perillas": ["Appearance & Knobs", "Aparência e Knobs"],
    "Apariencia, idioma y preferencias": ["Appearance, language & preferences", "Aparência, idioma e preferências"],
    "Personalizar apariencia, idioma, perillas y zoom": ["Customize appearance, language, knobs, and zoom", "Personalizar aparência, idioma, knobs e zoom"],
    "Cambiar entre Modo Oscuro y Modo Claro": ["Switch between Dark and Light Mode", "Alternar entre Modo Escuro e Modo Claro"],
    "Cambiar Modo Oscuro / Claro": ["Toggle Dark / Light Mode", "Alternar Modo Escuro / Claro"],
    "MODO DEMOSTRACIÓN (GP-200 VIRTUAL)": ["DEMO MODE (VIRTUAL GP-200)", "MODO DEMONSTRAÇÃO (GP-200 VIRTUAL)"],
    "Simula una Valeton GP-200 conectada (Goaltoday MX42) para probar todas las funciones sin pedalera.": ["Simulates a connected Valeton GP-200 (Goaltoday MX42) to try every feature without hardware.", "Simula uma Valeton GP-200 conectada (Goaltoday MX42) para testar tudo sem a pedaleira."],
    "Simula una GP-200 conectada sin PC ni cable.": ["Simulates a connected GP-200 without PC or cable.", "Simula uma GP-200 conectada sem PC nem cabo."],
    "Activar Demo": ["Enable Demo", "Ativar Demo"],
    "Atajos de Teclado · Live Studio": ["Keyboard Shortcuts · Live Studio", "Atalhos de Teclado · Live Studio"],
    "Atajos de teclado (?)": ["Keyboard shortcuts (?)", "Atalhos de teclado (?)"],
    "Abrir selector visual de modelos en grilla": ["Open visual grid model picker", "Abrir seletor visual de modelos em grade"],
    "Selector visual de modelos en grilla (tecla G)": ["Visual grid model picker (G key)", "Seletor visual de modelos em grade (tecla G)"],
    "Elegí un modelo · Aplicación inmediata en tu GP-200": ["Pick a model · Applies immediately on your GP-200", "Escolha um modelo · Aplicação imediata na sua GP-200"],
    "Exigir PIN en Wi-Fi compartido": ["Require PIN on shared Wi-Fi", "Exigir PIN em Wi-Fi compartilhado"],
    "Activalo en ensayos, iglesias o bares para que nadie en la misma red pueda tocar tu pedalera sin el PIN de 4 dígitos.": ["Enable this at rehearsals, churches, or gigs so nobody on the same network can touch your pedal without the 4-digit PIN.", "Ative em ensaios, igrejas ou shows para que ninguém na mesma rede mexa na sua pedaleira sem o PIN de 4 dígitos."],
    "CONEXIÓN EN TU RED LOCAL": ["LOCAL NETWORK CONNECTION", "CONEXÃO NA SUA REDE LOCAL"],
    "Dirección oculta · usá QR o Copiar": ["Address hidden · use QR or Copy", "Endereço oculto · use QR ou Copiar"],
    "Mostrar u ocultar dirección local": ["Show or hide local address", "Mostrar ou ocultar endereço local"],
    "Copiar dirección": ["Copy address", "Copiar endereço"],
    "en Android →": ["on Android →", "no Android →"],
    ". Al apagar el Hotspot, tu PC vuelve sola a tu Wi-Fi habitual.": [". When you turn off the Hotspot, your PC automatically reconnects to your regular Wi-Fi.", ". Ao desligar o Hotspot, seu PC volta sozinho ao seu Wi-Fi habitual."],
    "acá arriba (tu PC emite su propia red Wi-Fi privada local).": ["above (your PC creates its own private local Wi-Fi network).", "acima (seu PC cria sua própria rede Wi-Fi privada local)."],
    "Firewall (ufw en Linux):": ["Firewall (ufw on Linux):", "Firewall (ufw no Linux):"],
    "Ver QR App": ["Show App QR", "Ver QR do App"],
    "http://direccion-local-pc:18420": ["http://local-pc-address:18420", "http://endereco-local-pc:18420"],
    "Si Live Studio te sirve en el estudio o en vivo, podés apoyar el desarrollo del proyecto.": ["If Live Studio helps you in the studio or on stage, you can support the project's development.", "Se o Live Studio ajuda você no estúdio ou no palco, você pode apoiar o desenvolvimento do projeto."],
    "APOYÁ EL PROYECTO · COPPERCHAIN": ["SUPPORT THE PROJECT · COPPERCHAIN", "APOIE O PROJETO · COPPERCHAIN"],
    "Live Studio es 100% gratuito y de código abierto (GPL-3.0). Si te sirve en el ensayo o en vivo, podés dar una mano para seguir sumando funciones.": ["Live Studio is 100% free and open source (GPL-3.0). If it helps at rehearsal or live gigs, you can support ongoing development.", "O Live Studio é 100% gratuito e código aberto (GPL-3.0). Se ajuda nos ensaios ou ao vivo, você pode dar uma força para continuarmos evoluindo."],
    "Abrir Live Studio al enchufar GP-200": ["Open Live Studio when GP-200 plugs in", "Abrir Live Studio ao conectar a GP-200"],
    "App predeterminada al conectar USB": ["Default app on USB connection", "App padrão ao conectar USB"],
    "⚙ Ajustes Android": ["⚙ Android Settings", "⚙ Ajustes Android"],
    "La primera vez que enchufes la GP-200, marcá": ["The first time you plug in your GP-200, check", "Na primeira vez que conectar a GP-200, marque"],
    "Usar de forma predeterminada": ["Use by default", "Usar por padrão"],
    "en el aviso de Android y después Live Studio se abrirá y conectará sola.": ["in the Android prompt and Live Studio will auto-open and connect from then on.", "no aviso do Android e depois o Live Studio abrirá e conectará sozinho."],
    "Nivelador de Volumen ·": ["Volume Leveler ·", "Nivelador de Volume ·"],
    "Nivelador de Volumen A-D": ["A–D Volume Leveler", "Nivelador de Volume A-D"],
    "Nivelador rápido de volumen A/B/C/D del banco actual": ["Quick A/B/C/D volume leveler for the current bank", "Nivelador rápido de volume A/B/C/D do banco atual"],
    "Nivelador de volumen A/B/C/D del banco": ["Bank A/B/C/D volume leveler", "Nivelador de volume A/B/C/D do banco"],
    "Emparejá el volumen de los 4 presets del banco al instante (tocá ▶ para escuchar cada uno).": ["Match the volume of all 4 presets in this bank instantly (tap ▶ to audition each one).", "Iguale o volume dos 4 presets do banco na hora (toque em ▶ para ouvir cada um)."],
    "Cada fader ajusta el volumen de salida (0–100) del preset.": ["Each fader adjusts the preset's output volume (0–100).", "Cada fader ajusta o volume de saída (0–100) do preset."],
    "Guardar cambios del banco": ["Save bank changes", "Salvar alterações do banco"],
    "Compartir desde Live Studio": ["Share from Live Studio", "Compartilhar do Live Studio"],
    "Elegí qué exportar o seleccioná varios elementos en un solo archivo.": ["Choose what to export or pick multiple items in a single file.", "Escolha o que exportar ou selecione vários itens em um único arquivo."],
    "Sonido actual o selección múltiple": ["Current tone or multi-select", "Timbre atual ou seleção múltipla"],
    "Archivo individual listo para compartir": ["Single file ready to share", "Arquivo individual pronto para compartilhar"],
    "Archivo individual listo para WhatsApp o Telegram": ["Single file ready for WhatsApp or Telegram", "Arquivo individual pronto para WhatsApp ou Telegram"],
    "Pack Preset + Escenas": ["Preset + Scenes Pack", "Pacote Preset + Cenas"],
    "Pack Preset + Escenas (.gp200pack.zip)": ["Preset + Scenes Pack (.gp200pack.zip)", "Pacote Preset + Cenas (.gp200pack.zip)"],
    "Preset actual con sus 4 escenas (.gp200pack.zip)": ["Current preset with its 4 scenes (.gp200pack.zip)", "Preset atual com suas 4 cenas (.gp200pack.zip)"],
    "Preset actual con sus 4 escenas en un paquete": ["Current preset with its 4 scenes in one package", "Preset atual com suas 4 cenas em um pacote"],
    "Banco completo (.zip)": ["Full Bank (.zip)", "Banco completo (.zip)"],
    "Los 4 presets del banco actual + escenas": ["All 4 presets of current bank + scenes", "Os 4 presets do banco atual + cenas"],
    "Los 4 presets del banco actual + sus escenas": ["All 4 presets of current bank + their scenes", "Os 4 presets do banco atual + suas cenas"],
    "Incluir Escenas (.gpscene) de cada preset": ["Include Scenes (.gpscene) of each preset", "Incluir Cenas (.gpscene) de cada preset"],
    "Selección múltiple (todo Live Studio)": ["Multi-select (all Live Studio)", "Seleção múltipla (todo Live Studio)"],
    "Elegí varios presets, bancos, capturas o IRs": ["Pick multiple presets, banks, captures, or IRs", "Escolha vários presets, bancos, capturas ou IRs"],
    "Compartir selección": ["Share selection", "Compartilhar seleção"],
    "Tildá los elementos que querés enviar": ["Check the items you want to send", "Marque os itens que deseja enviar"],
    "Esta acción eliminará el preset guardado en tu biblioteca y no se puede deshacer.": ["This action will delete the preset saved in your library and cannot be undone.", "Esta ação excluirá o preset salvo na sua biblioteca e não pode ser desfeita."],
    "Esta acción eliminará el preset guardado y no se puede deshacer.": ["This action will delete the saved preset and cannot be undone.", "Esta ação excluirá o preset salvo e não pode ser desfeita."],
    "En vivo: cada cambio suena al instante en tu GP-200 · nada se sobrescribe hasta Guardar": ["Live: every tweak sounds instantly on your GP-200 · nothing is overwritten until Save", "Ao vivo: cada ajuste soa na hora na sua GP-200 · nada é sobrescrito até Salvar"],
    "Estado de conexión USB con la Valeton GP-200": ["USB connection status with Valeton GP-200", "Status da conexão USB com a Valeton GP-200"],
    "Banco anterior": ["Previous bank", "Banco anterior"],
    "Banco siguiente": ["Next bank", "Próximo banco"],
    "Compartir Preset, Banco, Escena o Pack completo": ["Share Preset, Bank, Scene, or Full Pack", "Compartilhar Preset, Banco, Cena ou Pacote"],
    "Exportar Pack completo (.prst + Escenas en .zip)": ["Export Full Pack (.prst + Scenes in .zip)", "Exportar Pacote completo (.prst + Cenas em .zip)"],
    "Descartar cambios sin guardar y volver al preset guardado en la GP-200": ["Discard unsaved changes and revert to the preset saved on GP-200", "Descartar alterações não salvas e voltar ao preset salvo na GP-200"],
    "Descartar cambios sin guardar y volver al preset guardado": ["Discard unsaved changes and revert to saved preset", "Descartar alterações não salvas e voltar ao preset salvo"],
    "Ocultar aviso": ["Dismiss notice", "Ocultar aviso"],
    "Carga de DSP en vivo + PresetAdmission real": ["Live DSP load + real PresetAdmission", "Carga de DSP ao vivo + PresetAdmission real"],
    "Ajustes de Entrada (Input Level / Mode / USB Rec)": ["Input settings (Input Level / Mode / USB Rec)", "Ajustes de Entrada (Input Level / Mode / USB Rec)"],
    "Ajustes de Salida (Master Vol / Preset Vol / No CAB / USB Monitor)": ["Output settings (Master Vol / Preset Vol / No CAB / USB Monitor)", "Ajustes de Saída (Master Vol / Preset Vol / No CAB / USB Monitor)"],
    "Releer desde GP-200": ["Re-read from GP-200", "Reler da GP-200"],
    "Nombre del preset...": ["Preset name...", "Nome do preset..."],
    "Enviar este preset a tu PC": ["Send this preset to your PC", "Enviar este preset para seu PC"],
    "Comparar versión A / B": ["Compare A / B version", "Comparar versão A / B"],
    "Copiar actual al otro banco": ["Copy current to the other bank", "Copiar atual para o outro banco"],
    "Modo Escenario a pantalla completa": ["Fullscreen Stage Mode", "Modo Palco em tela cheia"],
    "Bloquear salida y edición accidental en el escenario": ["Lock exit and accidental edits on stage", "Bloquear saída e edições acidentais no palco"],
    "Cambiar modelo en Editor →": ["Change model in Editor →", "Trocar modelo no Editor →"],
    "Parámetros rápidos del bloque": ["Quick block parameters", "Parâmetros rápidos do bloco"],
    "Arrastrá arriba/abajo o usá la rueda · Doble click = reset": ["Drag up/down or use wheel · Double-click = reset", "Arraste para cima/baixo ou use a roda · Duplo clique = reset"],
    "Pan / FX Loop aplicados en vivo": ["Pan / FX Loop applied live", "Pan / FX Loop aplicados ao vivo"],
    "Conectá la GP-200 por USB para leer la Configuración Global.": ["Connect your GP-200 over USB to read Global Settings.", "Conecte a GP-200 via USB para ler as Configurações Globais."],
    "Máximo 4 golpes simultáneos en el mismo paso.": ["Maximum 4 simultaneous hits on the same step.", "Máximo de 4 batidas simultâneas no mesmo passo."],
    "Esto graba el patrón actual en la memoria Flash de la GP-200 (detené batería y looper antes). No apagues la pedalera hasta que termine. ¿Grabar?": ["This writes the current pattern to GP-200 Flash memory (stop drums & looper first). Do not power off the pedal until done. Write now?", "Isso grava o ritmo atual na memória Flash da GP-200 (pare bateria e looper antes). Não desligue a pedaleira até concluir. Gravar?"],
    "Leyendo NAMs desde la GP-200...": ["Reading NAMs from GP-200...", "Lendo NAMs da GP-200..."],
    "No hay NAMs instalados para respaldar": ["No installed NAMs to back up", "Não há NAMs instalados para backup"],
    "GP-200 desconectada del puerto USB": ["GP-200 disconnected from USB port", "GP-200 desconectada da porta USB"],
    "Elegí dos presets distintos": ["Pick two different presets", "Escolha dois presets diferentes"],
    "Elegí dos bancos distintos (01–64)": ["Pick two different banks (01–64)", "Escolha dois bancos diferentes (01–64)"],
    "Elegí dos bancos distintos": ["Pick two different banks", "Escolha dois bancos diferentes"],
    "Elegí dos escenas distintas (A–D)": ["Pick two different scenes (A–D)", "Escolha duas cenas diferentes (A–D)"],
    "¡Firmware actualizado correctamente en la GP-200!": ["Firmware updated successfully on your GP-200!", "Firmware atualizado com sucesso na GP-200!"],
    "Iniciando backup de 256 presets...": ["Starting 256-preset backup...", "Iniciando backup de 256 presets..."],
    "Dirección copiada al portapapeles": ["Address copied to clipboard", "Endereço copiado para a área de transferência"],
    "No se pudo copiar al portapapeles": ["Could not copy to clipboard", "Não foi possível copiar para a área de transferência"],
    "Comando ufw copiado. Pegalo en tu terminal.": ["ufw command copied. Paste it in your terminal.", "Comando ufw copiado. Cole no seu terminal."],
    "Abrí la sección Firewall para copiarlo": ["Open the Firewall section to copy it", "Abra a seção Firewall para copiar"],
    "Validando DSP y enviando preset offline en vivo a la GP-200...": ["Validating DSP and sending offline preset live to GP-200...", "Validando DSP e enviando preset offline ao vivo para a GP-200..."],
    "El Nivelador de Banco requiere la GP-200 conectada (o Modo Demo).": ["Bank Leveler requires a connected GP-200 (or Demo Mode).", "O Nivelador de Banco exige a GP-200 conectada (ou Modo Demo)."],
    "El Nivelador requiere tu GP-200 conectada (o Modo Demo).": ["Leveler requires your GP-200 connected (or Demo Mode).", "O Nivelador exige sua GP-200 conectada (ou Modo Demo)."],
    "No hay cambios de volumen pendientes en este banco.": ["No pending volume changes in this bank.", "Não há alterações de volume pendentes neste banco."],
    "No hay cambios de volumen pendientes.": ["No pending volume changes.", "Não há alterações de volume pendentes."],
    "✓ Volúmenes del banco guardados en la GP-200": ["✓ Bank volumes saved to GP-200", "✓ Volumes do banco salvos na GP-200"],
    "✓ Volúmenes del banco guardados en GP-200": ["✓ Bank volumes saved to GP-200", "✓ Volumes do banco salvos na GP-200"],
    "Activá Dual Chain primero": ["Enable Dual Chain first", "Ative o Dual Chain primeiro"],
    "Orden de paneles restablecido": ["Panel order reset", "Ordem dos painéis redefinida"],
    "Modo Demostración activado · GP-200 Virtual (MX42)": ["Demo Mode enabled · Virtual GP-200 (MX42)", "Modo Demonstração ativado · GP-200 Virtual (MX42)"],
    "✓ Modo Demostración activo · GP-200 Virtual (MX42)": ["✓ Demo Mode active · Virtual GP-200 (MX42)", "✓ Modo Demonstração ativo · GP-200 Virtual (MX42)"],
    "Modo Demostración desactivado": ["Demo Mode disabled", "Modo Demonstração desativado"],
    "Colores de footswitches restablecidos": ["Footswitch colors reset", "Cores dos footswitches redefinidas"],
    "¿Restablecer todas las bandas del Global EQ a plano (0 dB)? (Mantiene tu Master Volume)": ["Reset all Global EQ bands to flat (0 dB)? (Keeps your Master Volume)", "Redefinir todas as bandas do Global EQ para plano (0 dB)? (Mantém seu Volume Master)"],
    "Elegí un slot NAM ocupado primero": ["Pick an occupied NAM slot first", "Escolha um slot NAM ocupado primeiro"],
    "Escribí un nombre ASCII de 1 a 16 caracteres": ["Enter a 1–16 character ASCII name", "Digite um nome ASCII de 1 a 16 caracteres"],
    "El slot ya tiene ese nombre": ["Slot already has that name", "O slot já tem esse nome"],
    "Elegí un slot NAM ocupado para exportar": ["Pick an occupied NAM slot to export", "Escolha um slot NAM ocupado para exportar"],
    "Desconectado de TONE3000": ["Disconnected from TONE3000", "Desconectado do TONE3000"],
    "Conectá la GP-200 en vivo para respaldar Presets + Escenas.": ["Connect your GP-200 live to back up Presets + Scenes.", "Conecte a GP-200 ao vivo para fazer backup de Presets + Cenas."],
    "¿Respaldar los 256 presets junto con sus 4 Escenas (.prst + .gpscene + .zip)? Tarda ~25 segundos y al terminar vuelve automáticamente a tu preset actual.": ["Back up all 256 presets along with their 4 Scenes (.prst + .gpscene + .zip)? Takes ~25 seconds and automatically returns to your current preset when done.", "Fazer backup dos 256 presets com suas 4 Cenas (.prst + .gpscene + .zip)? Leva ~25 segundos e ao terminar volta automaticamente ao preset atual."],
    "¿Respaldar los 256 presets + Escenas (.prst + .gpscene + .zip)? Tarda ~25 s.": ["Back up all 256 presets + Scenes (.prst + .gpscene + .zip)? Takes ~25 s.", "Fazer backup dos 256 presets + Cenas (.prst + .gpscene + .zip)? Leva ~25 s."],
    "¿Respaldar los 256 presets en tu PC (.prst + .zip)?": ["Back up all 256 presets on your PC (.prst + .zip)?", "Fazer backup dos 256 presets no seu PC (.prst + .zip)?"],
    "Elegí un archivo .bin primero": ["Pick a .bin file first", "Escolha um arquivo .bin primeiro"],
    "Actualización iniciada · No desconectes la GP-200": ["Update started · Do not disconnect GP-200", "Atualização iniciada · Não desconecte a GP-200"],
    "¿Detener la actualización ahora?": ["Stop the update now?", "Parar a atualização agora?"],
    "✓ Tu GP-200 quedó guardada para editar y compartir sin pedalera": ["✓ Your GP-200 was saved for offline editing & sharing", "✓ Sua GP-200 foi salva para editar e compartilhar sem pedaleira"],
    "Sin coincidencias. Tocá": ["No matches. Tap", "Sem resultados. Toque em"],
    "Leyendo los 32 slots NAM desde la GP-200...": ["Reading all 32 NAM slots from GP-200...", "Lendo os 32 slots NAM da GP-200..."],
    "32 slots leídos correctamente. Elegí un slot disponible para cargar una captura .nam A2 Lite.": ["32 slots read successfully. Pick an available slot to load a .nam A2 Lite capture.", "32 slots lidos com sucesso. Escolha um slot disponível para carregar uma captura .nam A2 Lite."],
    "Leyendo todos los modelos NAM instalados en la GP-200... Esperá unos segundos sin desconectar.": ["Reading all NAM models installed on GP-200... Wait a few seconds without unplugging.", "Lendo todos os modelos NAM instalados na GP-200... Aguarde alguns segundos sem desconectar."],
    "No se encontraron modelos NAM cargados en la GP-200.": ["No NAM models found loaded on your GP-200.", "Nenhum modelo NAM carregado encontrado na GP-200."],
    "Error leyendo estado TONE3000:": ["Error reading TONE3000 status:", "Erro ao ler status do TONE3000:"],
    "Se abrió TONE3000 para autorizar / elegir captura NAM Architecture 2. Apenas confirmes, vuelve solo acá.": ["TONE3000 opened to authorize / pick a NAM Architecture 2 capture. Once confirmed, it returns here automatically.", "O TONE3000 foi aberto para autorizar / escolher uma captura NAM Architecture 2. Assim que confirmar, volta automaticamente para cá."],
    "No aparecieron resultados para esa búsqueda. Probá desactivar el filtro": ["No results found for that search. Try turning off the filter", "Nenhum resultado para essa busca. Tente desativar o filtro"],
    "No aparecieron resultados para ese filtro.": ["No results match that filter.", "Nenhum resultado para esse filtro."],
    "Error TONE3000:": ["TONE3000 error:", "Erro no TONE3000:"],
    "Error leyendo User IRs:": ["Error reading User IRs:", "Erro ao ler User IRs:"],
    "Conectá la GP-200 para mover escenas del preset actual": ["Connect GP-200 to reorder current preset scenes", "Conecte a GP-200 para mover cenas do preset atual"],
    "Error consultando GitHub (¿sin conexión?):": ["Error checking GitHub (offline?):", "Erro ao consultar GitHub (sem conexão?):"],
    "Respaldando los 256 presets desde la GP-200 (~15–25 s)...": ["Backing up all 256 presets from GP-200 (~15–25 s)...", "Fazendo backup dos 256 presets da GP-200 (~15–25 s)..."],
    "GP-200 desconectada · Igual podés buscar en TONE3000 y guardar capturas A2 Lite en tu biblioteca local.": ["GP-200 disconnected · You can still browse TONE3000 and save A2 Lite captures to your local library.", "GP-200 desconectada · Você ainda pode buscar no TONE3000 e salvar capturas A2 Lite na sua biblioteca local."],
    "Conectando a la GP-200 por USB-MIDI...": ["Connecting to GP-200 over USB-MIDI...", "Conectando à GP-200 via USB-MIDI..."],
    "Aplicando en GP-200...": ["Applying to GP-200...", "Aplicando na GP-200..."],
    "Analizando .wav y calculando curva de frecuencia...": ["Analyzing .wav and computing frequency curve...", "Analisando .wav e calculando curva de frequência..."],
    "Consultando bootloader en modo solo lectura (F0 7E 48 01 F7)...": ["Querying bootloader in read-only mode (F0 7E 48 01 F7)...", "Consultando bootloader em modo somente leitura (F0 7E 48 01 F7)..."],
    "Cancelando al terminar el bloque actual...": ["Canceling after current block finishes...", "Cancelando ao terminar o bloco atual..."],
    "✓ Sincronización completa (256 presets + escenas + NAMs)": ["✓ Sync complete (256 presets + scenes + NAMs)", "✓ Sincronização concluída (256 presets + cenas + NAMs)"],
    "Conectá tu Valeton GP-200 por USB para leer y editar en vivo los Footswitches, Global EQ, Audio USB y MIDI.": ["Connect your Valeton GP-200 over USB to read and edit Footswitches, Global EQ, USB Audio, and MIDI live.", "Conecte sua Valeton GP-200 via USB para ler e editar ao vivo Footswitches, Global EQ, Áudio USB e MIDI."],
    "Error leyendo presets offline": ["Error reading offline presets", "Erro ao ler presets offline"],
    "y tocá": ["and tap", "e toque em"],
    "y marcá": ["and check", "e marque"],
    "arriba.": ["above.", "acima."],
    "para guardarlos acá.": ["to save them here.", "para salvá-los aqui."],
    "arriba para crear el primero.": ["above to create the first one.", "acima para criar o primeiro."],
    "para llevar toda tu pedalera en el teléfono.": ["to carry your entire pedalboard on your phone.", "para levar toda a sua pedaleira no celular."],
    "Leyendo los 4 presets del banco...": ["Reading all 4 bank presets...", "Lendo os 4 presets do banco..."],
    "No hay elementos disponibles para compartir en esta carpeta.": ["No items available to share in this folder.", "Nenhum item disponível para compartilhar nesta pasta."],
    "Todavía no sincronizaste tu GP-200. Conectala una vez y tocá": ["You haven't synced your GP-200 yet. Plug it in once and click", "Você ainda não sincronizou sua GP-200. Conecte uma vez e toque em"],
    "para guardar tus presets, escenas y NAMs en esta PC y poder editarlos o compartirlos sin pedalera.": ["to save your presets, scenes, and NAMs on this PC so you can edit or share them without the pedal.", "para salvar seus presets, cenas e NAMs neste PC e poder editar ou compartilhar sem a pedaleira."],
    "Conectando con GuitarPatches, MythicFX y Live Studio Cloud...": ["Connecting to GuitarPatches, MythicFX & Live Studio Cloud...", "Conectando ao GuitarPatches, MythicFX e Live Studio Cloud..."],
    "No se pudo leer": ["Could not read", "Não foi possível ler"],
    "Desbloqueá el candado de escenario para salir": ["Unlock the Stage Lock to exit", "Desbloqueie o cadeado de palco para sair"],
    "GP-200 detectada por USB-C · conectando...": ["GP-200 detected over USB-C · connecting...", "GP-200 detectada via USB-C · conectando..."],
    "Conectando GP-200 por USB-C...": ["Connecting GP-200 over USB-C...", "Conectando GP-200 via USB-C..."],
    "Conectando a tu PC...": ["Connecting to your PC...", "Conectando ao seu PC..."],
    "Abrí o conectá un preset primero.": ["Open or connect a preset first.", "Abra ou conecte um preset primeiro."],
    "Conectá tu GP-200 (USB-C OTG o Wi-Fi) para cargar esta captura.": ["Connect your GP-200 (USB-C OTG or Wi-Fi) to load this capture.", "Conecte sua GP-200 (USB-C OTG ou Wi-Fi) para carregar esta captura."],
    "No se pudo leer el archivo local.": ["Could not read local file.", "Não foi possível ler o arquivo local."],
    "Tu firmware no tiene 32 slots NAM A2 Lite: abrí la pestaña Conversor para pasarlo a SnapTone (.clo).": ["Your firmware doesn't have 32 NAM A2 Lite slots: open the Converter tab to convert it to SnapTone (.clo).", "Seu firmware não tem 32 slots NAM A2 Lite: abra a aba Conversor para converter para SnapTone (.clo)."],
    "Conectá tu GP-200 (USB-C OTG o Wi-Fi) para cargar este IR.": ["Connect your GP-200 (USB-C OTG or Wi-Fi) to load this IR.", "Conecte sua GP-200 (USB-C OTG ou Wi-Fi) para carregar este IR."],
    "Conectá tu GP-200 por USB-C OTG o Wi-Fi primero.": ["Connect your GP-200 via USB-C OTG or Wi-Fi first.", "Conecte sua GP-200 via USB-C OTG ou Wi-Fi primeiro."],
    "Destilando a NAM A2 Lite en tu celular (~15–25 s)...": ["Distilling to NAM A2 Lite on your phone (~15–25 s)...", "Destilando para NAM A2 Lite no seu celular (~15–25 s)..."],
    "Conectá tu GP-200 por USB-C OTG, Wi-Fi o activá Modo Demo para organizar.": ["Connect your GP-200 via USB-C OTG, Wi-Fi, or enable Demo Mode to organize.", "Conecte sua GP-200 via USB-C OTG, Wi-Fi ou ative o Modo Demo para organizar."],
    "Conectado a tu PC (GP-200 desenchufada · Sync/TONE3000/OTA activos)": ["Connected to your PC (GP-200 unplugged · Sync/TONE3000/OTA active)", "Conectado ao seu PC (GP-200 desconectada · Sync/TONE3000/OTA ativos)"],
    "Conectá tu GP-200 o activá el Modo Demo primero": ["Connect your GP-200 or enable Demo Mode first", "Conecte sua GP-200 ou ative o Modo Demo primeiro"],
    "Conectá tu GP-200 primero": ["Connect your GP-200 first", "Conecte sua GP-200 primeiro"],
    "✓ Plantilla de footswitches restablecida": ["✓ Footswitch template reset", "✓ Modelo de footswitches redefinido"],
    "Patrón Drum Live actualizado": ["Drum Live pattern updated", "Ritmo Drum Live atualizado"],
    "Grabando patrón en Flash...": ["Writing pattern to Flash...", "Gravando ritmo na Flash..."],
    "✓ Patrón guardado en Flash GP-200": ["✓ Pattern saved to GP-200 Flash", "✓ Ritmo salvo na Flash da GP-200"],
    "Conectá tu GP-200 por cable USB-C OTG para hacer backup directo desde el celular.": ["Connect your GP-200 via USB-C OTG cable to back up directly from your phone.", "Conecte sua GP-200 via cabo USB-C OTG para fazer backup direto pelo celular."],
    "Leyendo 256 presets por USB-C OTG (~45 s)...": ["Reading 256 presets over USB-C OTG (~45 s)...", "Lendo 256 presets via USB-C OTG (~45 s)..."],
    "Conectate a tu PC o por USB-C OTG primero": ["Connect to your PC or via USB-C OTG first", "Conecte ao seu PC ou via USB-C OTG primeiro"],
    "Conectando al Hotspot de tu PC...": ["Connecting to your PC's Hotspot...", "Conectando ao Hotspot do seu PC..."],
    "No se pudo cambiar la preferencia USB": ["Could not change USB preference", "Não foi possível alterar a preferência USB"],
    "✓ Guardado en GP-200": ["✓ Saved to GP-200", "✓ Salvo na GP-200"],
    "Conectá tu GP-200 (USB-C OTG o Wi-Fi) para subir un .nam.": ["Connect your GP-200 (USB-C OTG or Wi-Fi) to upload a .nam.", "Conecte sua GP-200 (USB-C OTG ou Wi-Fi) para enviar um .nam."],
    "Conectá tu GP-200 (USB-C OTG o Wi-Fi) para subir un IR .wav.": ["Connect your GP-200 (USB-C OTG or Wi-Fi) to upload a .wav IR.", "Conecte sua GP-200 (USB-C OTG ou Wi-Fi) para enviar um IR .wav."],
    "Conectá tu GP-200 (USB-C OTG o Wi-Fi) para renombrar un slot NAM.": ["Connect your GP-200 (USB-C OTG or Wi-Fi) to rename a NAM slot.", "Conecte sua GP-200 (USB-C OTG ou Wi-Fi) para renomear um slot NAM."],
    "Nombre inválido (1–16 ASCII).": ["Invalid name (1–16 ASCII).", "Nome inválido (1–16 ASCII)."],
    "Conectá tu GP-200 (USB-C OTG o Wi-Fi) para respaldar los NAM.": ["Connect your GP-200 (USB-C OTG or Wi-Fi) to back up NAMs.", "Conecte sua GP-200 (USB-C OTG ou Wi-Fi) para fazer backup dos NAMs."],
    "No hay capturas NAM instaladas en la GP-200.": ["No NAM captures installed on GP-200.", "Não há capturas NAM instaladas na GP-200."],
    "Leyendo y respaldando todos los NAM de la GP-200...": ["Reading & backing up all NAMs from GP-200...", "Lendo e fazendo backup de todos os NAMs da GP-200..."],
    "No hay NAMs instalados en la GP-200.": ["No NAMs installed on GP-200.", "Não há NAMs instalados na GP-200."],
    "El ruteo avanzado CHAIN + FX Loop solo está disponible conectado a la PC por Wi-Fi.": ["Advanced CHAIN + FX Loop routing is only available when connected to PC over Wi-Fi.", "O roteamento avançado CHAIN + FX Loop só está disponível conectado ao PC via Wi-Fi."],
    "Conectá tu GP-200 para usar ritmos": ["Connect your GP-200 to use drums", "Conecte sua GP-200 para usar ritmos"],
    "Solo en el APK nativo de Android": ["Only in the native Android APK", "Apenas no APK nativo de Android"],
    "Conectate primero a tu PC": ["Connect to your PC first", "Conecte primeiro ao seu PC"],
    "Importando preset desde URL...": ["Importing preset from URL...", "Importando preset da URL..."],
    "✓ Guardado en Descargados y abierto": ["✓ Saved to Downloads & opened", "✓ Salvo em Baixados e aberto"],
    "Conectá a tu PC por Wi-Fi primero": ["Connect to your PC over Wi-Fi first", "Conecte ao seu PC via Wi-Fi primeiro"],
    "No hay preset activo para compartir.": ["No active preset to share.", "Nenhum preset ativo para compartilhar."],
    "Error generando .prst:": ["Error generating .prst:", "Erro ao gerar .prst:"],
    "No se pudo abrir el .prst:": ["Could not open .prst:", "Não foi possível abrir o .prst:"],
    "En Modo Offline usá": ["In Offline Mode use", "No Modo Offline use"],
    "En Modo Demo usá": ["In Demo Mode use", "No Modo Demo use"],
    "Preparando Pack completo (.prst + Escenas)...": ["Preparing Full Pack (.prst + Scenes)...", "Preparando Pacote completo (.prst + Cenas)..."],
    "✓ Pack (.prst + Escenas) listo para compartir": ["✓ Pack (.prst + Scenes) ready to share", "✓ Pacote (.prst + Cenas) pronto para compartilhar"],
    "Motor de conversión NAM no cargado.": ["NAM conversion engine not loaded.", "Motor de conversão NAM não carregado."],
    "Conectá tu GP-200 (USB-C OTG o Wi-Fi) para subir, o tocá": ["Connect your GP-200 (USB-C OTG or Wi-Fi) to upload, or tap", "Conecte sua GP-200 (USB-C OTG ou Wi-Fi) para enviar, ou toque em"],
    "Conectá tu GP-200 para exportar Escenas (.gpscene)": ["Connect your GP-200 to export Scenes (.gpscene)", "Conecte sua GP-200 para exportar Cenas (.gpscene)"],
    "Conectá tu GP-200 para compartir un Banco completo": ["Connect your GP-200 to share a Full Bank", "Conecte sua GP-200 para compartilhar um Banco completo"],
    "Preset no encontrado en la bóveda": ["Preset not found in vault", "Preset não encontrado no cofre"],
    "Conectá tu GP-200 por USB-C o a tu PC por Wi-Fi para sincronizar la Bóveda": ["Connect your GP-200 via USB-C or your PC via Wi-Fi to sync the Vault", "Conecte sua GP-200 via USB-C ou seu PC via Wi-Fi para sincronizar o Cofre"],
    "Conectá la GP-200 para abrir el afinador de la pedalera": ["Connect GP-200 to open the pedal's built-in tuner", "Conecte a GP-200 para abrir o afinador da pedaleira"],
    "Conectá tu GP-200 (USB-C OTG o Wi-Fi) para buscar y cargar capturas directo, o tocá Web.": ["Connect your GP-200 (USB-C OTG or Wi-Fi) to search & load captures directly, or tap Web.", "Conecte sua GP-200 (USB-C OTG ou Wi-Fi) para buscar e carregar capturas direto, ou toque em Web."],
    "Deshaciendo último movimiento...": ["Undoing last move...", "Desfazendo último movimento..."],
    "Conectá Live Studio a tu PC por Wi-Fi para explorar la Nube de Presets.": ["Connect Live Studio to your PC over Wi-Fi to browse the Preset Cloud.", "Conecte o Live Studio ao seu PC via Wi-Fi para explorar a Nuvem de Presets."],
    "El editor paso a paso 1/16 requiere Goaltoday Mod v0.8.1+ (tu firmware actual usa los 100 patrones fijos).": ["The 1/16 step editor requires Goaltoday Mod v0.8.1+ (your current firmware uses the 100 fixed patterns).", "O editor passo a passo 1/16 exige Goaltoday Mod v0.8.1+ (seu firmware atual usa os 100 ritmos fixos)."],
    "Este bloque no tiene parámetros ajustables (podés elegir otro modelo en el Editor).": ["This block has no adjustable parameters (you can pick another model in the Editor).", "Este bloco não tem parâmetros ajustáveis (você pode escolher outro modelo no Editor)."],
    "Sin amplis NAM cargados todavía · Activá «Mostrar los 32 slots» o subí un": ["No NAM amps loaded yet · Enable 'Show all 32 slots' or upload a", "Nenhum amp NAM carregado ainda · Ative 'Mostrar os 32 slots' ou envie um"],
    "Conectate a tu PC por Wi-Fi o abrí archivos": ["Connect to your PC over Wi-Fi or open", "Conecte ao seu PC via Wi-Fi ou abra arquivos"],
    "en Android para ver tu biblioteca local.": ["files on Android to view your local library.", "no Android para ver sua biblioteca local."],
    "Sin archivos locales todavía.": ["No local files yet.", "Nenhum arquivo local ainda."],
    "Sin cabinas User IR cargadas · Activá «Mostrar los 20 slots IR» o subí un": ["No User IR cabs loaded · Enable 'Show all 20 IR slots' or upload a", "Nenhum gabinete User IR carregado · Ative 'Mostrar os 20 slots IR' ou envie um"],
    "Conectate a tu PC por Wi-Fi o importá impulsos": ["Connect to your PC over Wi-Fi or import", "Conecte ao seu PC via Wi-Fi ou importe impulsos"],
    "Carpeta ir-library vacía.": ["ir-library folder is empty.", "Pasta ir-library vazia."],
    "Todavía no descargaste presets de la Nube. Explorá la pestaña": ["You haven't downloaded presets from the Cloud yet. Browse the", "Você ainda não baixou presets da Nuvem. Explore a aba"],
    "Conectá a tu PC por Wi-Fi para ver tus presets descargados de la Nube.": ["Connect to your PC over Wi-Fi to view your Cloud-downloaded presets.", "Conecte ao seu PC via Wi-Fi para ver seus presets baixados da Nuvem."],
    "Conectá a tu PC por Wi-Fi para explorar y descargar tus backups guardados.": ["Connect to your PC over Wi-Fi to browse and download your saved backups.", "Conecte ao seu PC via Wi-Fi para explorar e baixar seus backups salvos."],
    "Todavía no tenés backups guardados. Tocá": ["You don't have saved backups yet. Tap", "Você ainda não tem backups salvos. Toque em"],
    "Ninguna pedalera USB-MIDI detectada todavía. Enchufá el cable OTG y tocá": ["No USB-MIDI pedal detected yet. Plug in your OTG cable and tap", "Nenhuma pedaleira USB-MIDI detectada ainda. Conecte o cabo OTG e toque em"],
    "+ cable USB-A→C, o en la GP-200 probá": ["+ USB-A→C cable, or on your GP-200 try", "+ cabo USB-A→C, ou na GP-200 tente"],
    "Sin parámetros en esta sección.": ["No parameters in this section.", "Sem parâmetros nesta seção."],
    "Conectá tu GP-200 por USB-C o a tu PC por Wi-Fi y tocá": ["Connect your GP-200 via USB-C or your PC via Wi-Fi and tap", "Conecte sua GP-200 via USB-C ou seu PC via Wi-Fi e toque em"],
    "BANCO 01": ["BANK 01", "BANCO 01"],

    // === Final Playwright Audit Polish ===
    "Activá Dual Chain para ajustar Pan A / Pan B": ["Enable Dual Chain to adjust Pan A / Pan B", "Ative o Dual Chain para ajustar Pan A / Pan B"],
    "Activá el interruptor para dividir tu pedalera en dos cadenas paralelas": ["Turn on the switch to split your pedalboard into two parallel chains", "Ative o interruptor para dividir sua pedaleira em duas cadeias paralelas"],
    "Activá Dual Chain primero arriba para usar CHAIN + FX Loop.": ["Enable Dual Chain above first to use CHAIN + FX Loop.", "Ative o Dual Chain acima primeiro para usar CHAIN + FX Loop."],
    "Actualizar a Mod": ["Update to Mod", "Atualizar para Mod"],
    "Actualizar backups": ["Refresh backups", "Atualizar backups"],
    "Al final (después de DLY)": ["At end (after DLY)", "No final (após DLY)"],
    "Al inicio (antes de EQ)": ["At start (before EQ)", "No início (antes de EQ)"],
    "Apagado (al apagar vuelve a tu Wi-Fi habitual)": ["Off (returns to your regular Wi-Fi when turned off)", "Desligado (ao desligar volta ao seu Wi-Fi habitual)"],
    "Buscar artista, canción o estilo (Gilmour, Soda Stereo, Blues)...": ["Search artist, song, or style (Gilmour, Blues, Rock)...", "Buscar artista, música ou estilo (Gilmour, Blues, Rock)..."],
    "Buscar por slot (02-A) o nombre del preset...": ["Search by slot (02-A) or preset name...", "Buscar por slot (02-A) ou nome do preset..."],
    "Canal Entrada DIN": ["DIN Input Channel", "Canal Entrada DIN"],
    "Canal Entrada USB": ["USB Input Channel", "Canal Entrada USB"],
    "Canal Salida DIN": ["DIN Output Channel", "Canal Saída DIN"],
    "Canal Salida USB": ["USB Output Channel", "Canal Saída USB"],
    "Canciones": ["Songs", "Músicas"],
    "Cargar en flasher": ["Load into flasher", "Carregar no flasher"],
    "Click para Activar / Bypass": ["Click to Enable / Bypass", "Clique para Ativar / Bypass"],
    "Con Escenas · Clic para editar offline": ["With Scenes · Click to edit offline", "Com Cenas · Clique para editar offline"],
    "Conexión USB-MIDI": ["USB-MIDI Connection", "Conexão USB-MIDI"],
    "Control Móvil ACTIVO (Wi-Fi)": ["Mobile Control ACTIVE (Wi-Fi)", "Controle Móvel ATIVO (Wi-Fi)"],
    "Descargados Nube": ["Cloud Downloads", "Baixados da Nuvem"],
    "Eliminar preset de la biblioteca": ["Delete preset from library", "Excluir preset da biblioteca"],
    "Encender/Apagar bloque": ["Toggle block On/Off", "Ligar/Desligar bloco"],
    "Entrada MIDI": ["MIDI Input", "Entrada MIDI"],
    "Exportar archivo .prst eligiendo carpeta": ["Export .prst file choosing folder", "Exportar arquivo .prst escolhendo pasta"],
    "Filtrar opciones...": ["Filter options...", "Filtrar opções..."],
    "Firewall ufw ACTIVO en Linux (requiere abrir el puerto 18420):": ["Linux ufw firewall ACTIVE (port 18420 must be opened):", "Firewall ufw ATIVO no Linux (requer abrir a porta 18420):"],
    "GP-Snap · Groove Gurus Mod (Escenas/CTRL detectado)": ["GP-Snap · Groove Gurus Mod (Scenes/CTRL detected)", "GP-Snap · Groove Gurus Mod (Cenas/CTRL detectado)"],
    "Guardar .zip...": ["Save .zip...", "Salvar .zip..."],
    "Importar URL": ["Import URL", "Importar URL"],
    "Importar desde enlace directo .prst / .zip": ["Import from direct .prst / .zip link", "Importar de link direto .prst / .zip"],
    "Listo. Poné tu GP-200 en Modo Update (2 footswitches centrales superiores + PARA al encender).": ["Ready. Put your GP-200 in Update Mode (hold 2 upper-center footswitches + PARA while powering on).", "Pronto. Coloque sua GP-200 em Modo Update (segure os 2 footswitches centrais superiores + PARA ao ligar)."],
    "Nivel de Entrada (dB)": ["Input Level (dB)", "Nível de Entrada (dB)"],
    "Nombre en pantalla GP-200 (máx. 16)": ["GP-200 screen name (max 16)", "Nome na tela GP-200 (máx. 16)"],
    "Pantalla Principal": ["Main Screen", "Tela Principal"],
    "Pegá cualquier URL directa a un archivo .prst o .zip (Preset Forge, Reddit, GitHub)...": ["Paste any direct URL to a .prst or .zip file (Preset Forge, Reddit, GitHub)...", "Cole qualquer URL direta para um arquivo .prst ou .zip (Preset Forge, Reddit, GitHub)..."],
    "Probar ahora mismo en la GP-200 sin sobrescribir ningún slot": ["Audition right now on your GP-200 without overwriting any slot", "Testar agora mesmo na GP-200 sem sobrescrever nenhum slot"],
    "Renombrar este slot NAM en la GP-200": ["Rename this NAM slot on GP-200", "Renomear este slot NAM na GP-200"],
    "Restaurar valor por defecto": ["Restore default value", "Restaurar valor padrão"],
    "Todavía no guardaste presets acá. Tocá": ["You haven't saved presets here yet. Tap", "Você ainda não salvou presets aqui. Toque em"],
    "Ver / Importar presets": ["View / Import presets", "Ver / Importar presets"],
    "Volver ganancia de esta banda a 0 dB": ["Reset this band's gain to 0 dB", "Voltar o ganho desta banda para 0 dB"],
    "— vacío —": ["— empty —", "— vazio —"],
    "● Demo Activo · Salir": ["● Demo Active · Exit", "● Demo Ativo · Sair"],
    "✓ Todo sincronizado · Re-enviar a PC": ["✓ All synced · Re-send to PC", "✓ Tudo sincronizado · Reenviar ao PC"],
    "⬆ Importar backup (.zip)": ["⬆ Import backup (.zip)", "⬆ Importar backup (.zip)"],
    "Importar un archivo .zip de respaldo y restaurar todos sus bancos": [
      "Import a backup .zip file and restore all its banks",
      "Importar um arquivo .zip de backup e restaurar todos os bancos",
    ],
    "Importar un archivo .zip de respaldo y restaurar todos sus bancos en la GP-200": [
      "Import a backup .zip file and restore all its banks to your GP-200",
      "Importar um arquivo .zip de backup e restaurar todos os bancos na GP-200",
    ],
    "⬆ Restaurar .zip": ["⬆ Restore .zip", "⬆ Restaurar .zip"],
    "⬆ Restaurar todos": ["⬆ Restore all", "⬆ Restaurar todos"],
    "Restaurar todos los bancos y presets de este backup en tu GP-200": [
      "Restore all banks and presets from this backup to your GP-200",
      "Restaurar todos os bancos e presets deste backup na sua GP-200",
    ],
    "Restaurar todos los bancos de este backup en la GP-200": [
      "Restore all banks from this backup to your GP-200",
      "Restaurar todos os bancos deste backup na GP-200",
    ],
    "Restaurando bancos en la GP-200...": ["Restoring banks to GP-200...", "Restaurando bancos na GP-200..."],
    "Restaurando bancos...": ["Restoring banks...", "Restaurando bancos..."],
    "Preparando restauración...": ["Preparing restore...", "Preparando restauração..."],
    "Escribiendo presets en Flash...": ["Writing presets to Flash...", "Gravando presets na Flash..."],
    "✓ Restauración completa": ["✓ Restore complete", "✓ Restauração concluída"],
    "Restauración cancelada": ["Restore cancelled", "Restauração cancelada"],
    "Error al restaurar backup": ["Error restoring backup", "Erro ao restaurar backup"],
    "No se pudo iniciar la restauración": ["Could not start restore", "Não foi possível iniciar a restauração"],
    "No se pudo restaurar el backup .zip": ["Could not restore backup .zip", "Não foi possível restaurar o backup .zip"],
    "No se pudo importar el .zip": ["Could not import .zip", "Não foi possível importar o .zip"],
    "✓ Todos los bancos restaurados en la GP-200": ["✓ All banks restored to GP-200", "✓ Todos os bancos restaurados na GP-200"],
    "✓ Backup restaurado en la GP-200": ["✓ Backup restored to GP-200", "✓ Backup restaurado na GP-200"],
    "Conectá tu GP-200 por USB-C OTG o a tu PC por Wi-Fi primero.": [
      "Connect your GP-200 via USB-C OTG or your PC via Wi-Fi first.",
      "Conecte sua GP-200 via USB-C OTG ou seu PC via Wi-Fi primeiro.",
    ],
    "Buscar modelo": ["Search model", "Buscar modelo"],
    "Copiar este bloque": ["Copy this block", "Copiar este bloco"],
    "Pegar bloque copiado": ["Paste copied block", "Colar bloco copiado"],
    "Afinador rápido": ["Quick tuner", "Afinador rápido"],
    "Deshacer, Rehacer, Copiar y Pegar": ["Undo, Redo, Copy & Paste", "Desfazer, Refazer, Copiar e Colar"],
    "Editar ▾": ["Edit ▾", "Editar ▾"],
    "Copiar bloque": ["Copy block", "Copiar bloco"],
    "Pegar bloque": ["Paste block", "Colar bloco"],
    "Favoritos": ["Favorites", "Favoritos"],
    "Favorito": ["Favorite", "Favorito"],
    "MODELOS": ["MODELS", "MODELOS"],
    "Elegir modelo / efecto": ["Choose model / effect", "Escolher modelo / efeito"],
    "Buscar ampli, overdrive, delay...": ["Search amp, overdrive, delay...", "Buscar amp, overdrive, delay..."],
    "Sin modelos que coincidan.": ["No matching models.", "Nenhum modelo encontrado."],
    "Todavía no marcaste presets favoritos con ★.": ["No favorite presets starred with ★ yet.", "Você ainda não marcou presets favoritos com ★."],
    "Sin resultados.": ["No results.", "Sem resultados."],
    "Afinador GP-200 activado": ["GP-200 Tuner ON", "Afinador GP-200 ativado"],
    "Afinador desactivado": ["Tuner OFF", "Afinador desativado"],
    "Afinador disponible en Global": ["Tuner available in Global", "Afinador disponível em Global"],
    "No se pudo pegar el bloque": ["Could not paste block", "Não foi possível colar o bloco"],

    // === Full EN / PT Coverage Audit (Android + PC + Flasher + Share + Songbook + Pro) ===
    // Navigation, Buttons & General Actions
    "Cambiar": ["Change", "Alterar"],
    "Acordes": ["Chords", "Acordes"],
    "Setlists": ["Setlists", "Setlists"],
    "Cuenta": ["Account", "Conta"],
    "Compartir": ["Share", "Compartilhar"],
    "Compartir IRs": ["Share IRs", "Compartilhar IRs"],
    "Compartir NAMs": ["Share NAMs", "Compartilhar NAMs"],
    "Compartir Capturas": ["Share Captures", "Compartilhar Capturas"],
    "Compartir guardados": ["Share saved", "Compartilhar salvos"],
    "Compartir seleccionados": ["Share selected", "Compartilhar selecionados"],
    "Compartir Presets Offline": ["Share Offline Presets", "Compartilhar Presets Offline"],
    "Compartir de Librería": ["Share from Library", "Compartilhar da Biblioteca"],
    "Compartir desde Librería": ["Share from Library", "Compartilhar da Biblioteca"],
    "Compartir preset offline": ["Share offline preset", "Compartilhar preset offline"],
    "Compartir presets guardados": ["Share saved presets", "Compartilhar presets salvos"],
    "Compartir presets offline": ["Share offline presets", "Compartilhar presets offline"],
    "Compartir .prst o Pack completo": ["Share .prst or full Pack", "Compartilhar .prst ou Pack completo"],
    "Centro de Compartir": ["Share Center", "Central de Compartilhamento"],
    "Compartí el sonido actual o armá un paquete seleccionando varios elementos.": [
      "Share your current tone or bundle multiple items into a package.",
      "Compartilhe seu timbre atual ou monte um pacote selecionando vários itens.",
    ],
    "Elegí categoría y tildá lo que quieras enviar": [
      "Pick a category and check the items you want to send",
      "Escolha uma categoria e marque o que deseja enviar",
    ],
    "Elegí 1 o más": ["Pick 1 or more", "Escolha 1 ou mais"],
    "Seleccioná al menos 1 elemento": ["Select at least 1 item", "Selecione pelo menos 1 item"],
    "Seleccioná uno o varios presets offline para exportar juntos.": [
      "Select one or more offline presets to export together.",
      "Selecione um ou mais presets offline para exportar juntos.",
    ],
    "Tildá los presets guardados en este teléfono": [
      "Check the presets saved on this phone",
      "Marque os presets salvos neste celular",
    ],
    "Elegí slots NAM de tu GP-200 o archivos locales .nam y .clo.": [
      "Pick NAM slots from your GP-200 or local .nam and .clo files.",
      "Escolha slots NAM da sua GP-200 ou arquivos locais .nam e .clo.",
    ],
    "Elegí uno o varios impulsos .wav de tu biblioteca local.": [
      "Pick one or more .wav impulses from your local library.",
      "Escolha um ou mais impulsos .wav da sua biblioteca local.",
    ],
    "No se pudo compartir": ["Could not share", "Não foi possível compartilhar"],
    "En Modo Offline usá '↗ .prst' para compartir el borrador.": [
      "In Offline Mode use '↗ .prst' to share the draft.",
      "No Modo Offline use '↗ .prst' para compartilhar o rascunho.",
    ],
    "Confirmar acción": ["Confirm action", "Confirmar ação"],
    "¿Querés continuar?": ["Do you want to continue?", "Deseja continuar?"],
    "Sí": ["Yes", "Sim"],
    "Vacío": ["Empty", "Vazio"],
    "VACÍO": ["EMPTY", "VAZIO"],
    "Slot vacío": ["Empty slot", "Slot vazio"],
    "Sin ampli": ["No amp", "Sem amp"],
    "Sin AMP": ["No AMP", "Sem AMP"],
    "Sin lectura": ["No readout", "Sem leitura"],
    "Sin coincidencias.": ["No matches.", "Sem correspondências."],
    "Sin resultados para esa búsqueda.": ["No results for that search.", "Nenhum resultado para essa busca."],
    "Sin coincidencias. Tocá '↻ 256' para leer todos los nombres de la GP-200.": [
      "No matches. Tap '↻ 256' to read all preset names from your GP-200.",
      "Sem correspondências. Toque em '↻ 256' para ler todos os nomes da GP-200.",
    ],
    "No se encontraron presets para esa búsqueda.": [
      "No presets found for that search.",
      "Nenhum preset encontrado para essa busca.",
    ],
    "No aparecieron resultados para esa búsqueda. Probá desactivar el filtro 'Solo NAM A2 Lite' o usar otro nombre.": [
      "No results found for that search. Try turning off the 'NAM A2 Lite only' filter or using another name.",
      "Nenhum resultado para essa busca. Tente desativar o filtro 'Apenas NAM A2 Lite' ou usar outro nome.",
    ],
    "(apagado = todos)": ["(off = all)", "(desligado = todos)"],
    "Valor por defecto": ["Default value", "Valor padrão"],
    "Mover izquierda": ["Move left", "Mover à esquerda"],
    "Mover derecha": ["Move right", "Mover à direita"],
    "Mapa de cadena": ["Chain map", "Mapa da cadeia"],
    "Niveles del banco": ["Bank levels", "Níveis do banco"],
    "Copiar A a B": ["Copy A to B", "Copiar A para B"],
    "Copiar versión A↔B": ["Copy A↔B version", "Copiar versão A↔B"],
    "Cambiar familia (Universal Block)": ["Change family (Universal Block)", "Alterar família (Universal Block)"],
    "Clic para editar offline": ["Click to edit offline", "Clique para editar offline"],
    "Click para tipear valor exacto": ["Click to type exact value", "Clique para digitar o valor exato"],
    "Arrastrá acá": ["Drag here", "Arraste aqui"],
    "Arrastrá o tocá RAMA A": ["Drag or tap BRANCH A", "Arraste ou toque RAMO A"],
    "Arrastrá o tocá RAMA B": ["Drag or tap BRANCH B", "Arraste ou toque RAMO B"],
    "Ruta A vacía": ["Branch A empty", "Ramo A vazio"],
    "Ruta B vacía": ["Branch B empty", "Ramo B vazio"],
    "Abrir mezclador Dual Chain": ["Open Dual Chain mixer", "Abrir mixer Dual Chain"],
    "Ajustes Dual Chain": ["Dual Chain Settings", "Ajustes Dual Chain"],
    "Dual Chain activado · Arrastrá pedales entre A y B": [
      "Dual Chain enabled · Drag pedals between A and B",
      "Dual Chain ativado · Arraste pedais entre A e B",
    ],
    "Cortes de Dual Chain aplicados": ["Dual Chain splits applied", "Cortes de Dual Chain aplicados"],
    "Fase Cadena B normal": ["Chain B phase normal", "Fase Cadeia B normal"],
    "PAN ESTÉREO": ["STEREO PAN", "PAN ESTÉREO"],
    "Paneo estéreo L100 · R100": ["Stereo pan L100 · R100", "Pan estéreo L100 · R100"],
    "Paneo estéreo L65 · R65": ["Stereo pan L65 · R65", "Pan estéreo L65 · R65"],
    "Requiere Dual Chain activo.": ["Requires Dual Chain active.", "Requer Dual Chain ativo."],
    "Orden SEND/RETURN inválido.": ["Invalid SEND/RETURN order.", "Ordem SEND/RETURN inválida."],
    "Aplicar CHAIN + FX Loop": ["Apply CHAIN + FX Loop", "Aplicar CHAIN + FX Loop"],
    "Tocá «Aplicar CHAIN + FX Loop» para grabarlo en la GP-200.": [
      "Tap «Apply CHAIN + FX Loop» to save it on your GP-200.",
      "Toque em «Aplicar CHAIN + FX Loop» para gravar na GP-200.",
    ],

    // Refresh / Reload Buttons & Tooltips
    "↻ Leer": ["↻ Read", "↻ Ler"],
    "Leyendo...": ["Reading...", "Lendo..."],
    "Leyendo…": ["Reading…", "Lendo…"],
    "Verificando...": ["Verifying...", "Verificando..."],
    "Releer ajustes": ["Reload settings", "Recarregar ajustes"],
    "Releer ajustes globales": ["Reload global settings", "Recarregar ajustes globais"],
    "Releer cabinas IR": ["Reload IR cabinets", "Recarregar gabinetes IR"],
    "Releer footswitches y sistema": ["Reload footswitches & system", "Recarregar footswitches e sistema"],
    "Releer sistema": ["Reload system", "Recarregar sistema"],
    "Actualizar biblioteca IR": ["Refresh IR library", "Atualizar biblioteca IR"],
    "Actualizar biblioteca NAM": ["Refresh NAM library", "Atualizar biblioteca NAM"],
    "Actualizar descargados": ["Refresh downloads", "Atualizar baixados"],
    "Actualizar estado USB": ["Refresh USB status", "Atualizar status USB"],
    "Actualizar respaldos": ["Refresh backups", "Atualizar backups"],

    // Android USB-C OTG Firmware Flasher & PC Firmware Updater
    "Actualizar GP-200": ["Update GP-200", "Atualizar GP-200"],
    "Actualizar Firmware GP-200": ["Update GP-200 Firmware", "Atualizar Firmware GP-200"],
    "Flasheador nativo USB-C OTG (solo Valeton GP-200)": [
      "Native USB-C OTG flasher (Valeton GP-200 only)",
      "Gravador nativo USB-C OTG (apenas Valeton GP-200)",
    ],
    "Firmware Oficial Valeton": ["Official Valeton Firmware", "Firmware Oficial Valeton"],
    "Firmware Oficial Valeton Stock V1.8.2": ["Official Valeton Stock V1.8.2 Firmware", "Firmware Oficial Valeton Stock V1.8.2"],
    "Imagen .bin Personalizada": ["Custom .bin Image", "Imagem .bin Personalizada"],
    ".BIN LOCAL": ["LOCAL .BIN", ".BIN LOCAL"],
    "Archivo .bin Local (GP Forge / GP-Snap / Mod)": [
      "Local .bin File (GP Forge / GP-Snap / Mod)",
      "Arquivo .bin Local (GP Forge / GP-Snap / Mod)",
    ],
    "Elegir archivo .bin de GP-200...": ["Choose GP-200 .bin file...", "Escolher arquivo .bin da GP-200..."],
    "Elegí GP200_GPForge_v21.bin, GP-Snap o cualquier imagen .bin de GP-200 guardada en tu teléfono.": [
      "Pick GP200_GPForge_v21.bin, GP-Snap, or any GP-200 .bin image saved on your phone.",
      "Escolha GP200_GPForge_v21.bin, GP-Snap ou qualquer imagem .bin de GP-200 salva no seu celular.",
    ],
    "Descarga la última versión desde GitHub (32 NAMs, Parametric EQ, Dual Chain y Escenas) conservando tus NAMs.": [
      "Downloads the latest release from GitHub (32 NAMs, Parametric EQ, Dual Chain & Scenes) while keeping your NAMs.",
      "Baixa a versão mais recente do GitHub (32 NAMs, Parametric EQ, Dual Chain e Cenas) preservando seus NAMs.",
    ],
    "Descarga y verifica por SHA-256 el firmware original de fábrica V1.8.2 desde valeton.net.": [
      "Downloads and SHA-256 verifies the original factory V1.8.2 firmware from valeton.net.",
      "Baixa e verifica via SHA-256 o firmware original de fábrica V1.8.2 de valeton.net.",
    ],
    "GitHub oficial · Goaltoday ↗": ["Official GitHub · Goaltoday ↗", "GitHub oficial · Goaltoday ↗"],
    "GitHub oficial · Groove Gurus (GP-Snap) ↗": ["Official GitHub · Groove Gurus (GP-Snap) ↗", "GitHub oficial · Groove Gurus (GP-Snap) ↗"],
    "Sitio oficial · Valeton Firmware ↗": ["Official site · Valeton Firmware ↗", "Site oficial · Valeton Firmware ↗"],
    "• Vuelve al firmware de fábrica oficial de valeton.net": [
      "• Restores official factory firmware from valeton.net",
      "• Volta ao firmware oficial de fábrica de valeton.net",
    ],
    "Todavía no guardaste ningún firmware .bin Mod acá.": [
      "You haven't saved any Mod .bin firmware here yet.",
      "Você ainda não salvou nenhum firmware .bin Mod aqui.",
    ],
    "Todavía no guardaste tu firmware .bin Stock original acá.": [
      "You haven't saved your original Stock .bin firmware here yet.",
      "Você ainda não salvou seu firmware .bin Stock original aqui.",
    ],
    "Ningún archivo .bin verificado todavía.": ["No verified .bin file yet.", "Nenhum arquivo .bin verificado ainda."],
    "la imagen .bin local verificada": ["the verified local .bin image", "a imagem .bin local verificada"],
    "Primero elegí y verificá un archivo .bin de GP-200.": [
      "First choose and verify a GP-200 .bin file.",
      "Primeiro escolha e verifique um arquivo .bin de GP-200.",
    ],
    "Archivo .bin inválido": ["Invalid .bin file", "Arquivo .bin inválido"],
    "No se pudo cargar el archivo .bin recibido": [
      "Could not load received .bin file",
      "Não foi possível carregar o arquivo .bin recebido",
    ],
    "Entrar a Modo Update": ["Enter Update Mode", "Entrar em Modo Update"],
    "Entrando a Modo Update": ["Entering Update Mode", "Entrando em Modo Update"],
    "Enviando señal para pasar la GP-200 a Modo Update...": [
      "Sending signal to reboot GP-200 into Update Mode...",
      "Enviando sinal para colocar a GP-200 em Modo Update...",
    ],
    "Pasando la GP-200 a Modo Update...": [
      "Switching GP-200 to Update Mode...",
      "Colocando a GP-200 em Modo Update...",
    ],
    "✓ En Modo Update": ["✓ In Update Mode", "✓ Em Modo Update"],
    "Esperando Modo Update": ["Waiting for Update Mode", "Aguardando Modo Update"],
    "Esperando Modo Normal": ["Waiting for Normal Mode", "Aguardando Modo Normal"],
    "Esperando bootloader 84EF:002B...": ["Waiting for bootloader 84EF:002B...", "Aguardando bootloader 84EF:002B..."],
    "Esperando reinicio en Modo Normal...": ["Waiting for Normal Mode reboot...", "Aguardando reinício em Modo Normal..."],
    "Verificando Bootloader": ["Checking Bootloader", "Verificando Bootloader"],
    "Verificando bootloader...": ["Checking bootloader...", "Verificando bootloader..."],
    "Verificando cierre...": ["Verifying completion...", "Verificando encerramento..."],
    "✓ Bootloader respondió OK (0 bytes escritos)": [
      "✓ Bootloader responded OK (0 bytes written)",
      "✓ Bootloader respondeu OK (0 bytes gravados)",
    ],
    "No se pudo consultar el bootloader": ["Could not query bootloader", "Não foi possível consultar o bootloader"],
    "No se pudo entrar a Modo Update automáticamente": [
      "Could not enter Update Mode automatically",
      "Não foi possível entrar em Modo Update automaticamente",
    ],
    "Descargando firmware": ["Downloading firmware", "Baixando firmware"],
    "Descargando y preparando firmware...": ["Downloading & preparing firmware...", "Baixando e preparando firmware..."],
    "Preparando archivo...": ["Preparing file...", "Preparando arquivo..."],
    "Preparando sección...": ["Preparing section...", "Preparando seção..."],
    "Respuesta inválida al preparar el archivo.": [
      "Invalid response while preparing file.",
      "Resposta inválida ao preparar o arquivo.",
    ],
    "Sí, actualizar ahora": ["Yes, update now", "Sim, atualizar agora"],
    "No se pudo iniciar la actualización": ["Could not start update", "Não foi possível iniciar a atualização"],
    "Actualización detenida": ["Update stopped", "Atualização interrompida"],
    "Error de actualización": ["Update error", "Erro de atualização"],
    "¡Actualización completada!": ["Update complete!", "Atualização concluída!"],
    "¡Firmware GP-200 actualizado con éxito!": [
      "GP-200 firmware updated successfully!",
      "Firmware da GP-200 atualizado com sucesso!",
    ],
    "✓ ¡Completado!": ["✓ Complete!", "✓ Concluído!"],
    "Batería: —": ["Battery: —", "Bateria: —"],
    "USB-C: verificando...": ["USB-C: checking...", "USB-C: verificando..."],
    "USB-C: Desconectada": ["USB-C: Disconnected", "USB-C: Desconectada"],
    "✓ Permiso USB activo": ["✓ USB permission active", "✓ Permissão USB ativa"],
    "El flasheador USB-OTG solo está disponible dentro de la app Android Live Studio.": [
      "The USB-OTG flasher is only available inside the Live Studio Android app.",
      "O gravador USB-OTG está disponível apenas no app Android Live Studio.",
    ],
    "Solo en APK Android": ["Android APK only", "Apenas no APK Android"],
    "Disponible en la app Android instalada.": [
      "Available in the installed Android app.",
      "Disponível no app Android instalado.",
    ],
    "Timeout esperando al flasheador nativo USB-OTG.": [
      "Timed out waiting for native USB-OTG flasher.",
      "Tempo esgotado aguardando o gravador nativo USB-OTG.",
    ],
    "Respuesta inválida del puente nativo": ["Invalid native bridge response", "Resposta inválida da ponte nativa"],
    "Seguridad: requiere batería ≥ 25% (o cargando), mantiene la pantalla encendida y valida cabecera FRMW + checksum antes de escribir. Si se mueve el cable, encendé la GP-200 manteniendo los 2 footswitches centrales superiores + PARA para entrar a Modo Update y reintentar.": [
      "Safety: requires battery ≥ 25% (or charging), keeps screen awake, and validates FRMW header + checksum before writing. If the cable disconnects, power on the GP-200 holding the 2 upper center footswitches + PARA to enter Update Mode and retry.",
      "Segurança: requer bateria ≥ 25% (ou carregando), mantém a tela acesa e valida o cabeçalho FRMW + checksum antes de gravar. Se o cabo soltar, ligue a GP-200 segurando os 2 footswitches centrais superiores + PARA para entrar em Modo Update e tentar novamente.",
    ],
    "No se detectó la Valeton GP-200 por USB-MIDI (/dev/snd/midiC*D0).": [
      "Valeton GP-200 not detected over USB-MIDI (/dev/snd/midiC*D0).",
      "Valeton GP-200 não detectada via USB-MIDI (/dev/snd/midiC*D0).",
    ],
    "Muchos cables USB-C a USB-C directos que funcionan en PC no activan modo OTG en celulares; usá un": [
      "Many direct USB-C to USB-C cables that work on PC do not trigger OTG mode on phones; use an",
      "Muitos cabos USB-C para USB-C diretos que funcionam no PC não ativam o modo OTG em celulares; use um",
    ],

    // Library, Downloads, Backups & Vault
    "Descargados": ["Downloads", "Baixados"],
    "Filtrar descargados...": ["Filter downloads...", "Filtrar baixados..."],
    "Filtrar presets descargados...": ["Filter downloaded presets...", "Filtrar presets baixados..."],
    "Explorar con banners": ["Browse with banners", "Explorar com banners"],
    "Lista compacta": ["Compact list", "Lista compacta"],
    "Fuente de presets": ["Preset source", "Fonte de presets"],
    "Respaldar Presets": ["Backup Presets", "Fazer Backup de Presets"],
    "Iniciar Backup": ["Start Backup", "Iniciar Backup"],
    "Backup completo por USB-C OTG": ["Full USB-C OTG backup", "Backup completo via USB-C OTG"],
    "Respaldo completado": ["Backup completed", "Backup concluído"],
    "Respaldo finalizado": ["Backup finished", "Backup finalizado"],
    "Respaldo parcial guardado en tu biblioteca local": [
      "Partial backup saved to your local library",
      "Backup parcial salvo na sua biblioteca local",
    ],
    "⬇ Descargar .zip": ["⬇ Download .zip", "⬇ Baixar .zip"],
    "No se pudo guardar el archivo .zip": ["Could not save .zip file", "Não foi possível salvar o arquivo .zip"],
    "No se pudo guardar el .zip": ["Could not save .zip", "Não foi possível salvar o .zip"],
    "No se pudo generar el archivo ZIP de respaldo.": [
      "Could not generate backup ZIP file.",
      "Não foi possível gerar o arquivo ZIP de backup.",
    ],
    "No se pudo generar el archivo.": ["Could not generate file.", "Não foi possível gerar o arquivo."],
    "MI GP-200 GUARDADA SIN ENCHUFAR": ["MY SAVED GP-200 (OFFLINE VAULT)", "MINHA GP-200 SALVA OFFLINE"],
    "Mi GP-200 Guardada en este Teléfono": ["My Saved GP-200 on this Phone", "Minha GP-200 Salva neste Celular"],
    "Consultando Bóveda de la PC...": ["Querying PC Vault...", "Consultando Cofre do PC..."],
    "Error sincronizando Bóveda": ["Vault sync error", "Erro ao sincronizar Cofre"],
    "No se pudo empaquetar desde tu Bóveda.": [
      "Could not package from your Vault.",
      "Não foi possível empacotar a partir do seu Cofre.",
    ],
    "Sincronizá tu GP-200 una vez en Librería → Mi GP-200 Guardada para poder compartir presets sin pedalera.": [
      "Sync your GP-200 once in Library → My Saved GP-200 to share presets without the pedal.",
      "Sincronize sua GP-200 uma vez em Biblioteca → Minha GP-200 Salva para compartilhar presets sem pedaleira.",
    ],
    "Sincronizá tu GP-200 una vez para compartir bancos completos sin pedalera.": [
      "Sync your GP-200 once to share full banks without the pedal.",
      "Sincronize sua GP-200 uma vez para compartilhar bancos completos sem pedaleira.",
    ],
    "Sincronizá tu GP-200 una vez para guardar y compartir tus capturas NAM sin pedalera.": [
      "Sync your GP-200 once to save and share your NAM captures without the pedal.",
      "Sincronize sua GP-200 uma vez para salvar e compartilhar suas capturas NAM sem pedaleira.",
    ],
    "Sincronizá tus IRs desde la PC o subí un .wav en el teléfono para compartirlos sin pedalera.": [
      "Sync your IRs from PC or upload a .wav on your phone to share them without the pedal.",
      "Sincronize seus IRs do PC ou envie um .wav no celular para compartilhá-los sem pedaleira.",
    ],
    "Guardado en teléfono": ["Saved on phone", "Salvo no celular"],
    "Guardado en teléfono · con Escenas": ["Saved on phone · with Scenes", "Salvo no celular · com Cenas"],
    "Con Escenas · Editar offline": ["With Scenes · Edit offline", "Com Cenas · Editar offline"],
    "Guardar en Biblioteca Offline": ["Save to Offline Library", "Salvar na Biblioteca Offline"],
    "Guardar Offline (.prst)": ["Save Offline (.prst)", "Salvar Offline (.prst)"],
    "MODO OFFLINE": ["OFFLINE MODE", "MODO OFFLINE"],
    "Modo Offline Studio activo": ["Offline Studio Mode active", "Modo Estúdio Offline ativo"],
    "Modo Offline Studio · Preset nuevo sin guardar": [
      "Offline Studio Mode · Unsaved new preset",
      "Modo Estúdio Offline · Novo preset não salvo",
    ],
    "Preset nuevo sin guardar": ["Unsaved new preset", "Novo preset não salvo"],
    "Preset clonado a Modo Offline Studio": [
      "Preset cloned to Offline Studio Mode",
      "Preset clonado para o Modo Estúdio Offline",
    ],
    "Archivo .prst individual": ["Single .prst file", "Arquivo .prst individual"],
    "Archivo .prst muy corto.": [".prst file is too short.", "Arquivo .prst muito curto."],
    "El archivo no es un preset .prst válido de GP-200.": [
      "File is not a valid GP-200 .prst preset.",
      "O arquivo não é um preset .prst válido de GP-200.",
    ],
    "No hay preset activo.": ["No active preset.", "Nenhum preset ativo."],
    "No hay elementos disponibles en esta carpeta.": [
      "No items available in this folder.",
      "Nenhum item disponível nesta pasta.",
    ],
    "Todavía no tenés presets guardados en tu biblioteca Offline.": [
      "You don't have any saved presets in your Offline library yet.",
      "Você ainda não tem presets salvos na sua biblioteca Offline.",
    ],
    "Se borrará este preset de tu biblioteca del celular y no se puede deshacer.": [
      "This preset will be permanently deleted from your phone library.",
      "Este preset será excluído permanentemente da biblioteca do seu celular.",
    ],
    "Se borrará este preset de tu biblioteca descargada en la PC y no se puede deshacer.": [
      "This preset will be permanently deleted from your PC downloads folder.",
      "Este preset será excluído permanentemente da pasta de downloads no PC.",
    ],
    "Se borrará este preset descargado de tu carpeta local y no se puede deshacer.": [
      "This downloaded preset will be permanently deleted from your local folder.",
      "Este preset baixado será excluído permanentemente da sua pasta local.",
    ],
    "Se borrará este archivo .prst de tu biblioteca local y no se puede deshacer.": [
      "This .prst file will be permanently deleted from your local library.",
      "Este arquivo .prst será excluído permanentemente da sua biblioteca local.",
    ],
    "de la nube": ["from the cloud", "da nuvem"],
    "este teléfono": ["this phone", "este celular"],
    "tu PC": ["your PC", "seu PC"],
    "1 pendiente PC": ["1 pending PC", "1 pendente PC"],
    "✓ Guardado en PC y cargado en tu GP-200!": [
      "✓ Saved on PC & loaded to your GP-200!",
      "✓ Salvo no PC e carregado na sua GP-200!",
    ],
    "⬆ Conectar y Enviar": ["⬆ Connect & Send", "⬆ Conectar e Enviar"],

    // NAM, SnapTone, IR & TONE3000
    "Elegir .nam": ["Choose .nam", "Escolher .nam"],
    "Elegir reemplazo": ["Choose replacement", "Escolher substituto"],
    "Abrir TONE3000 en navegador": ["Open TONE3000 in browser", "Abrir TONE3000 no navegador"],
    "Abrir web TONE3000": ["Open TONE3000 web", "Abrir site TONE3000"],
    "Este modelo requiere descarga desde la web de TONE3000.": [
      "This model requires downloading from the TONE3000 website.",
      "Este modelo precisa ser baixado pelo site do TONE3000.",
    ],
    "CABINAS DE FÁBRICA (70) + IR SLOTS": ["FACTORY CABS (70) + IR SLOTS", "GABINETES DE FÁBRICA (70) + IR SLOTS"],
    "★ MIS CABINAS CARGADAS (USER IR)": ["★ MY LOADED CABS (USER IR)", "★ MEUS GABINETES CARREGADOS (USER IR)"],
    "Impulsos guardados en tu biblioteca ir-library": [
      "Impulses saved in your ir-library folder",
      "Impulsos salvos na sua pasta ir-library",
    ],
    "No tenés archivos .wav en tu carpeta ir-library todavía.": [
      "You don't have any .wav files in your ir-library folder yet.",
      "Você ainda não tem arquivos .wav na sua pasta ir-library.",
    ],
    "Sin archivos .wav locales todavía. Importá desde Archivos/WhatsApp o bajá desde TONE3000.": [
      "No local .wav files yet. Import from Files/WhatsApp or download from TONE3000.",
      "Nenhum arquivo .wav local ainda. Importe de Arquivos/WhatsApp ou baixe do TONE3000.",
    ],
    "Sin cabinas User IR cargadas todavía. Subí un archivo .wav arriba o desde TONE3000.": [
      "No User IR cabs loaded yet. Upload a .wav file above or from TONE3000.",
      "Nenhum gabinete User IR carregado ainda. Envie um .wav acima ou pelo TONE3000.",
    ],
    "Sin capturas locales todavía. Importá un .nam/.clo desde WhatsApp/Archivos o bajá desde TONE3000.": [
      "No local captures yet. Import a .nam/.clo from Files/WhatsApp or download from TONE3000.",
      "Nenhuma captura local ainda. Importe um .nam/.clo de Arquivos/WhatsApp ou baixe do TONE3000.",
    ],
    "Todavía no tenés capturas NAM cargadas en los 32 slots. Subí una desde tu biblioteca o TONE3000.": [
      "No NAM captures loaded in the 32 slots yet. Upload one from your library or TONE3000.",
      "Você ainda não tem capturas NAM carregadas nos 32 slots. Envie uma da biblioteca ou do TONE3000.",
    ],
    "Tu biblioteca local está vacía. Guardá o descargá capturas .nam acá.": [
      "Your local library is empty. Save or download .nam captures here.",
      "Sua biblioteca local está vazia. Salve ou baixe capturas .nam aqui.",
    ],
    "Slots NAM de tu GP-200 y capturas locales": [
      "Your GP-200 NAM slots & local captures",
      "Slots NAM da sua GP-200 e capturas locais",
    ],
    "Slot destino en la GP-200": ["Target slot on GP-200", "Slot de destino na GP-200"],
    "Elegir un slot de la GP-200 y grabarlo": [
      "Pick a GP-200 slot and flash it",
      "Escolher um slot da GP-200 e gravar",
    ],
    "Subiendo SnapTone a la GP-200...": ["Uploading SnapTone to GP-200...", "Enviando SnapTone para a GP-200..."],
    "Conversión automática a SnapTone en el bloque de distorsión/overdrive.": [
      "Automatic SnapTone conversion for the distortion/overdrive block.",
      "Conversão automática para SnapTone no bloco de distorção/overdrive.",
    ],
    "Conversión automática a SnapTone para usar en bloque AMP/DST.": [
      "Automatic SnapTone conversion for use in AMP/DST blocks.",
      "Conversão automática para SnapTone para usar no bloco AMP/DST.",
    ],
    "No es NAM A2 Lite: el bloque NAM solo acepta A2 Lite. Se convierte automáticamente a SnapTone.": [
      "Not NAM A2 Lite: the NAM block only accepts A2 Lite. Converting automatically to SnapTone.",
      "Não é NAM A2 Lite: o bloco NAM aceita apenas A2 Lite. Convertendo automaticamente para SnapTone.",
    ],
    "Archivo .nam inválido": ["Invalid .nam file", "Arquivo .nam inválido"],
    "Archivo .nam no compatible": ["Unsupported .nam file", "Arquivo .nam incompatível"],
    "Conversor NAM no disponible.": ["NAM converter unavailable.", "Conversor NAM indisponível."],
    "Error en la conversión NAM": ["NAM conversion error", "Erro na conversão NAM"],
    "Error en la conversión": ["Conversion error", "Erro na conversão"],
    "Error convirtiendo archivo NAM": ["Error converting NAM file", "Erro ao converter arquivo NAM"],
    "Error interno en el motor NAM WASM": ["Internal NAM WASM engine error", "Erro interno no motor NAM WASM"],
    "No se pudo leer el archivo": ["Could not read file", "Não foi possível ler o arquivo"],
    "No se pudo leer el archivo IR local.": ["Could not read local IR file.", "Não foi possível ler o arquivo IR local."],
    "Ya descargado": ["Already downloaded", "Já baixado"],

    // Connection, USB, Wi-Fi, Bluetooth & Network
    "Conectá tu GP-200 por cable USB-C OTG.": [
      "Connect your GP-200 via USB-C OTG cable.",
      "Conecte sua GP-200 por cabo USB-C OTG.",
    ],
    "Conectá tu Valeton GP-200 por cable USB-C OTG.": [
      "Connect your Valeton GP-200 via USB-C OTG cable.",
      "Conecte sua Valeton GP-200 por cabo USB-C OTG.",
    ],
    "Conectá tu Valeton GP-200 por USB.": [
      "Connect your Valeton GP-200 over USB.",
      "Conecte sua Valeton GP-200 via USB.",
    ],
    "GP-200 conectada directo por USB-C": ["GP-200 connected directly via USB-C", "GP-200 conectada direto via USB-C"],
    "GP-200 USB desconectada · Modo Offline": ["GP-200 USB disconnected · Offline Mode", "GP-200 USB desconectada · Modo Offline"],
    "· Modo Directo OTG": ["· Direct OTG Mode", "· Modo Direto OTG"],
    "● GP-200 CONECTADA": ["● GP-200 CONNECTED", "● GP-200 CONECTADA"],
    "CONECTADO · NAM A2": ["CONNECTED · NAM A2", "CONECTADO · NAM A2"],
    "USB · SIN CONEXIÓN": ["USB · DISCONNECTED", "USB · DESCONECTADO"],
    "No se detectó la GP-200 por USB": ["GP-200 not detected over USB", "GP-200 não detectada via USB"],
    "No se pudo conectar con la GP-200": ["Could not connect to GP-200", "Não foi possível conectar à GP-200"],
    "Tiempo de espera agotado comunicando con la GP-200.": [
      "Timed out communicating with GP-200.",
      "Tempo esgotado ao comunicar com a GP-200.",
    ],
    "Tiempo agotado esperando respuesta": ["Timed out waiting for response", "Tempo esgotado aguardando resposta"],
    "Conectado a tu PC por Wi-Fi": ["Connected to your PC over Wi-Fi", "Conectado ao seu PC via Wi-Fi"],
    "PC Sin GP-200": ["PC (No GP-200)", "PC (Sem GP-200)"],
    "PC (SIN GP)": ["PC (NO GP)", "PC (SEM GP)"],
    "RED LOCAL · WI-FI": ["LOCAL NETWORK · WI-FI", "REDE LOCAL · WI-FI"],
    "Buscando PC Linux en tu Wi-Fi / Hotspot Android...": [
      "Scanning for PC on your Wi-Fi / Android Hotspot...",
      "Procurando PC no seu Wi-Fi / Hotspot Android...",
    ],
    "Buscando PC Linux en tu Wi-Fi...": ["Scanning for PC on your Wi-Fi...", "Procurando PC no seu Wi-Fi..."],
    "Buscando tu PC en la red local...": ["Scanning for your PC on local network...", "Procurando seu PC na rede local..."],
    "Escaneando red de Hotspot Android buscando tu PC...": [
      "Scanning Android Hotspot network for your PC...",
      "Escaneando rede Hotspot Android procurando seu PC...",
    ],
    "Configurá primero la IP/URL de tu PC en Conectar.": [
      "Configure your PC IP/URL in Connect first.",
      "Configure primeiro o IP/URL do seu PC em Conectar.",
    ],
    "Conectate una vez para cachear efectos": [
      "Connect once to cache effects",
      "Conecte uma vez para salvar efeitos em cache",
    ],
    "Bluetooth desconectado · pasando a Offline": [
      "Bluetooth disconnected · switching to Offline",
      "Bluetooth desconectado · mudando para Offline",
    ],
    "No se pudo conectar por Bluetooth": ["Could not connect via Bluetooth", "Não foi possível conectar via Bluetooth"],
    "Control Móvil activado": ["Mobile Control enabled", "Controle Móvel ativado"],
    "Hotspot GP-200 activo": ["GP-200 Hotspot active", "Hotspot GP-200 ativo"],
    "Sin interfaz de red activa (conectá Wi-Fi o red local).": [
      "No active network interface (connect to Wi-Fi or local network).",
      "Nenhuma interface de rede ativa (conecte-se ao Wi-Fi ou rede local).",
    ],
    "SOLO LINUX": ["LINUX ONLY", "APENAS LINUX"],
    "Firewall de macOS:": ["macOS Firewall:", "Firewall do macOS:"],
    "✓ Live Studio se abrirá al enchufar la GP-200": [
      "✓ Live Studio will auto-open when GP-200 is plugged in",
      "✓ Live Studio abrirá automaticamente ao conectar a GP-200",
    ],
    "Apertura automática al enchufar USB desactivada": [
      "Auto-open on USB plug-in disabled",
      "Abertura automática ao conectar USB desativada",
    ],

    // Tuner, Global, Scenes, Drums & Organize
    "Afinador · ON": ["Tuner · ON", "Afinador · ON"],
    "Afinador abierto en tu GP-200 · Tocá de nuevo para salir": [
      "Tuner open on your GP-200 · Tap again to exit",
      "Afinador aberto na sua GP-200 · Toque novamente para sair",
    ],
    "Afinador cerrado en GP-200": ["Tuner closed on GP-200", "Afinador fechado na GP-200"],
    "Global EQ ACTIVO": ["Global EQ ACTIVE", "Global EQ ATIVO"],
    "Fuente de Clock MIDI": ["MIDI Clock Source", "Fonte de Clock MIDI"],
    "Restablecer footswitches": ["Reset footswitches", "Redefinir footswitches"],
    "Se volverán los 8 footswitches de esta plantilla a los valores de fábrica.": [
      "All 8 footswitches in this template will be reset to factory defaults.",
      "Todos os 8 footswitches deste modelo voltarão aos valores de fábrica.",
    ],
    "Firmware Stock estándar (sin extensiones MX42 activas).": [
      "Standard Stock firmware (no MX42 extensions active).",
      "Firmware Stock padrão (sem extensões MX42 ativas).",
    ],
    "Requiere Goaltoday Custom Firmware v0.8+": [
      "Requires Goaltoday Custom Firmware v0.8+",
      "Requer Goaltoday Custom Firmware v0.8+",
    ],
    "Escena BASE": ["BASE Scene", "Cena BASE"],
    "Escena BASE cargada": ["BASE Scene loaded", "Cena BASE carregada"],
    "Modo Escenas desactivado": ["Scene Mode disabled", "Modo Cenas desativado"],
    "Escena copiada": ["Scene copied", "Cena copiada"],
    "Escena movida": ["Scene moved", "Cena movida"],
    "Escenas intercambiadas": ["Scenes swapped", "Cenas trocadas"],
    "Selección de escena cancelada.": ["Scene selection cancelled.", "Seleção de cena cancelada."],
    "Error guardando escena en GP-Snap": ["Error saving scene on GP-Snap", "Erro ao salvar cena no GP-Snap"],
    "No se pudieron leer las escenas de GP-Snap": [
      "Could not read GP-Snap scenes",
      "Não foi possível ler as cenas do GP-Snap",
    ],
    "Banco copiado": ["Bank copied", "Banco copiado"],
    "Banco movido": ["Bank moved", "Banco movido"],
    "Bancos intercambiados": ["Banks swapped", "Bancos trocados"],
    "Elegí dos bancos distintos.": ["Choose two different banks.", "Escolha dois bancos diferentes."],
    "Elegí dos presets distintos.": ["Choose two different presets.", "Escolha dois presets diferentes."],
    "Máximo 32 presets al desplazar.": ["Maximum 32 presets when shifting.", "Máximo de 32 presets ao deslocar."],
    "Máximo 8 bancos al desplazar.": ["Maximum 8 banks when shifting.", "Máximo de 8 bancos ao deslocar."],
    "Modo Clic→Clic activo: hacé clic en el preset o banco origen y luego en el destino.": [
      "Click→Click mode active: click the source preset or bank, then click the destination.",
      "Modo Clique→Clique ativo: clique no preset ou banco de origem e depois no destino.",
    ],
    "Selección cancelada.": ["Selection cancelled.", "Seleção cancelada."],
    "■ Detener Ritmo": ["■ Stop Beat", "■ Parar Ritmo"],
    "Grabar patrón en Flash": ["Write pattern to Flash", "Gravar ritmo na Flash"],
    "Se grabará este patrón en la memoria Flash de la GP-200. Detené antes la batería y el looper.": [
      "This pattern will be written to GP-200 Flash memory. Stop drums and looper first.",
      "Este ritmo será gravado na memória Flash da GP-200. Pare a bateria e o looper antes.",
    ],
    "Banco de batería guardado y verificado en Flash.": [
      "Drum bank saved and verified in Flash.",
      "Banco de bateria salvo e verificado na Flash.",
    ],
    "El patrón ya coincide con la Flash.": [
      "Pattern already matches Flash memory.",
      "O ritmo já coincide com a Flash.",
    ],
    "Error grabando banco de batería": ["Error writing drum bank", "Erro ao gravar banco de bateria"],
    "No se pudo aplicar el patrón": ["Could not apply pattern", "Não foi possível aplicar o ritmo"],
    "No se pudo leer el patrón.": ["Could not read pattern.", "Não foi possível ler o ritmo."],
    "Sin lectura de Drum Live.": ["No Drum Live readout.", "Sem leitura de Drum Live."],
    "Aplicando duración…": ["Applying length…", "Aplicando duração…"],
    "Error aplicando duración": ["Error applying length", "Erro ao aplicar duração"],

    // Editor Status, Lock, Undo & Appearance
    "Activo en la GP-200.": ["Active on GP-200.", "Ativo na GP-200."],
    "Aplicado en la GP-200": ["Applied on GP-200", "Aplicado na GP-200"],
    "Sincronizado con la GP-200": ["Synced with GP-200", "Sincronizado com a GP-200"],
    "Listo para aplicar en la GP-200.": ["Ready to apply on GP-200.", "Pronto para aplicar na GP-200."],
    "Error cambiando en la GP-200": ["Error updating GP-200", "Erro ao alterar na GP-200"],
    "Error cargando lista": ["Error loading list", "Erro ao carregar lista"],
    "Deshaciendo el último movimiento en la GP-200...": [
      "Undoing last move on GP-200...",
      "Desfazendo o último movimento na GP-200...",
    ],
    "Listo · Respaldo automático guardado. Podés usar ↶ Deshacer si querés revertir.": [
      "Done · Auto-backup saved. You can use ↶ Undo to revert.",
      "Pronto · Backup automático salvo. Você pode usar ↶ Desfazer para reverter.",
    ],
    "Bloquear salida y edición accidental": [
      "Lock exit and accidental edits",
      "Bloquear saída e edição acidental",
    ],
    "Escenario bloqueado · Tocá para desbloquear": [
      "Stage locked · Tap to unlock",
      "Palco bloqueado · Toque para desbloquear",
    ],
    "Cambiar a Modo Claro": ["Switch to Light Mode", "Mudar para Modo Claro"],
    "Cambiar a Modo Oscuro": ["Switch to Dark Mode", "Mudar para Modo Escuro"],
    "Elegí modo oscuro o claro, idioma y perillas — todo se aplica en vivo.": [
      "Pick dark or light mode, language & knobs — changes apply live.",
      "Escolha modo escuro ou claro, idioma e knobs — tudo aplica ao vivo.",
    ],
    "Volumen Preset": ["Preset Volume", "Volume do Preset"],
    "MIN · TALÓN": ["MIN · HEEL", "MÍN · CALCANHAR"],
    "· SOLO FREQ": ["· FREQ ONLY", "· SÓ FREQ"],
    "· SOLO GAIN": ["· GAIN ONLY", "· SÓ GAIN"],
    "Barra de Preset": ["Preset Bar", "Barra de Preset"],
    "Selector, Nombre, Vol, BPM, TAP, A/B, Guardar": [
      "Selector, Name, Vol, BPM, TAP, A/B, Save",
      "Seletor, Nome, Vol, BPM, TAP, A/B, Salvar",
    ],
    "Barra de Escenas": ["Scenes Bar", "Barra de Cenas"],
    "BASE, Escenas A–D, Capturar y .gpscene": [
      "BASE, Scenes A–D, Capture & .gpscene",
      "BASE, Cenas A–D, Capturar e .gpscene",
    ],
    "11 bloques arrastrables, Monitor DSP y Dual Chain": [
      "11 draggable blocks, DSP Monitor & Dual Chain",
      "11 blocos arrastáveis, Monitor DSP e Dual Chain",
    ],
    "Inspector & Perillas": ["Inspector & Knobs", "Inspetor e Knobs"],
    "Pedal grande, Perillas y Ficha Técnica": [
      "Large pedal, Knobs & Tech Sheet",
      "Pedal grande, Knobs e Ficha Técnica",
    ],

    // OTA & Self-Update (Android + PC Native)
    "APK descargada · Tocá para abrir instalador": [
      "APK downloaded · Tap to open installer",
      "APK baixado · Toque para abrir o instalador",
    ],
    "Activá permisos de instalación y tocá Instalar": [
      "Enable install permission and tap Install",
      "Ative a permissão de instalação e toque em Instalar",
    ],
    "¡Interfaz actualizada!": ["Interface updated!", "Interface atualizada!"],
    "Error consultando la nube.": ["Error checking cloud.", "Erro ao consultar a nuvem."],
    "Timeout descargando archivo desde la nube.": [
      "Timed out downloading file from cloud.",
      "Tempo esgotado ao baixar arquivo da nuvem.",
    ],
    "URL inválida": ["Invalid URL", "URL inválida"],
    "URL inválida o no es un .prst de GP-200": [
      "Invalid URL or not a GP-200 .prst file",
      "URL inválida ou não é um .prst de GP-200",
    ],
    "Actualización disponible": ["Update available", "Atualização disponível"],
    "Actualizar Live Studio": ["Update Live Studio", "Atualizar Live Studio"],
    "Actualizar ahora": ["Update now", "Atualizar agora"],
    "Nueva versión de Live Studio": ["New version of Live Studio", "Nova versão do Live Studio"],
    "Más tarde": ["Later", "Mais tarde"],
    "Cerrar (Esc)": ["Close (Esc)", "Fechar (Esc)"],
    "Abrir portal de descargas": ["Open download portal", "Abrir portal de downloads"],
    "Descarga manual desde el portal": ["Manual download from portal", "Download manual pelo portal"],
    "Actualización nativa": ["Native update", "Atualização nativa"],
    "Actualización instantánea · sin reinstalar": [
      "Instant update · no reinstall needed",
      "Atualização instantânea · sem reinstalar",
    ],
    "Actualización directa · Linux": ["Direct update · Linux", "Atualização direta · Linux"],
    "Actualización silenciosa nativa · Windows": [
      "Silent native update · Windows",
      "Atualização silenciosa nativa · Windows",
    ],
    "Actualización automática nativa · macOS": [
      "Automatic native update · macOS",
      "Atualização automática nativa · macOS",
    ],
    "Sin conexión para consultar actualizaciones.": [
      "Offline — unable to check for updates.",
      "Sem conexão para verificar atualizações.",
    ],
    "No se pudo completar la actualización.": [
      "Could not complete update.",
      "Não foi possível concluir a atualização.",
    ],
    "Se perdió la conexión con el servidor local de actualización.": [
      "Lost connection to local update server.",
      "Conexão perdida com o servidor local de atualização.",
    ],
    "Error de conexión local.": ["Local connection error.", "Erro de conexão local."],
    "Error consultando la nube de presets.": [
      "Error querying preset cloud.",
      "Erro ao consultar a nuvem de presets.",
    ],
    "Abrir en el Editor": ["Open in Editor", "Abrir no Editor"],
    "Enviar ahora mismo a tu GP-200 en vivo": [
      "Send right now to your GP-200 live",
      "Enviar agora mesmo para sua GP-200 ao vivo",
    ],
    "Enviar en vivo a tu GP-200 sin sobrescribir": [
      "Send live to your GP-200 without overwriting",
      "Enviar ao vivo para sua GP-200 sem sobrescrever",
    ],
    "Guardar archivo .prst eligiendo carpeta": [
      "Save .prst file choosing folder",
      "Salvar arquivo .prst escolhendo pasta",
    ],
    "Escenas .gpscene": [".gpscene Scenes", "Cenas .gpscene"],
    "Incluye Escenas .gpscene": ["Includes .gpscene Scenes", "Inclui Cenas .gpscene"],
    "Ver publicación original": ["View original post", "Ver publicação original"],
    "Selector visual de modelos": ["Visual model selector", "Seletor visual de modelos"],
    "No se pudo aplicar el modelo": ["Could not apply model", "Não foi possível aplicar o modelo"],
    "No se pudo importar este preset": ["Could not import this preset", "Não foi possível importar este preset"],
    "✓ Preset guardado en Descargados Nube y abierto en el Editor": [
      "✓ Preset saved to Cloud Downloads & opened in Editor",
      "✓ Preset salvo em Baixados da Nuvem e aberto no Editor",
    ],

    // PC Studio / Songbook / Chords
    "Afinador USB / Strobe": ["USB / Strobe Tuner", "Afinador USB / Strobe"],
    "CANCIÓN": ["SONG", "MÚSICA"],
    "Nueva Canción": ["New Song", "Nova Música"],
    "Canción guardada": ["Song saved", "Música salva"],
    "Sin título": ["Untitled", "Sem título"],
    "Diccionario de Acordes": ["Chord Dictionary", "Dicionário de Acordes"],
    "Círculo de Quintas": ["Circle of Fifths", "Círculo de Quintas"],
    "Tríadas": ["Triads", "Tríades"],
    "Conectá la GP-200 para vincular el preset actual": [
      "Connect GP-200 to link the current preset",
      "Conecte a GP-200 para vincular o preset atual",
    ],
    "Tocá una cuerda para escuchar su tono de referencia": [
      "Tap a string to hear its reference pitch",
      "Toque em uma corda para ouvir seu tom de referência",
    ],
    "Grabación no disponible": ["Recording unavailable", "Gravação indisponível"],
    "Error guardando Songbook:": ["Error saving Songbook:", "Erro ao salvar Songbook:"],
    "para empezar.": ["to get started.", "para começar."],

    // Theme & Mood Labels
    "Acústica Índigo": ["Indigo Acoustic", "Acústica Índigo"],
    "Atmósfera Violeta": ["Violet Atmosphere", "Atmosfera Violeta"],
    "Brasas del Vivo": ["Live Embers", "Brasas ao Vivo"],
    "Bruma Nórdica": ["Nordic Mist", "Bruma Nórdica"],
    "Fuego de Altar": ["Altar Fire", "Fogo de Altar"],
    "Horizonte Neón": ["Neon Horizon", "Horizonte Neon"],
    "Menta Eléctrica": ["Electric Mint", "Menta Elétrica"],
    "Noche Carmesí": ["Crimson Night", "Noite Carmesim"],
    "Obsidiana Carmesí": ["Crimson Obsidian", "Obsidiana Carmesim"],
    "Rosa Neón": ["Neon Rose", "Rosa Neon"],
    "Rock Clásico": ["Classic Rock", "Rock Clássico"],

    // === Slot-Mapped Rig Vault & Full Rig Backup/Restore ===
    "⬇ Rig Completo (.zip)": ["⬇ Full Rig (.zip)", "⬇ Rig Completo (.zip)"],
    "⬇ Rig .zip": ["⬇ Rig .zip", "⬇ Rig .zip"],
    "⬆ Importar Rig (.zip)": ["⬆ Import Rig (.zip)", "⬆ Importar Rig (.zip)"],
    "⬆ Importar Rig": ["⬆ Import Rig", "⬆ Importar Rig"],
    "⚡ Restaurar Rig": ["⚡ Restore Rig", "⚡ Restaurar Rig"],
    "Guardar Globales": ["Save Globals", "Salvar Globais"],
    "Guardar Globales y Footswitches": ["Save Globals & Footswitches", "Salvar Globais e Footswitches"],
    "Restaurar Rig Completo en la GP-200": ["Restore Full Rig to GP-200", "Restaurar Rig Completo na GP-200"],
    "Elegí qué secciones de la Bóveda escribir en tu pedalera": [
      "Choose which Vault sections to write to your pedal",
      "Escolha quais seções do Cofre gravar na sua pedaleira",
    ],
    "Globales, EQ y Footswitches": ["Globals, EQ & Footswitches", "Globais, EQ e Footswitches"],
    "User IR por slot (01–20)": ["User IR by slot (01–20)", "User IR por slot (01–20)"],
    "SnapTones por slot (01–10)": ["SnapTones by slot (01–10)", "SnapTones por slot (01–10)"],
    "Capturas NAM (01–32)": ["NAM Captures (01–32)", "Capturas NAM (01–32)"],
    "Presets y Escenas": ["Presets & Scenes", "Presets e Cenas"],
    "Preparando restauración del Rig...": ["Preparing Rig restore...", "Preparando restauração do Rig..."],
    "⚡ Iniciar Restauración": ["⚡ Start Restore", "⚡ Iniciar Restauração"],
    "Bóveda por Slots (User IR 01–20 · SnapTone 01–10 · NAM 01–32)": [
      "Slot Vault (User IR 01–20 · SnapTone 01–10 · NAM 01–32)",
      "Cofre por Slots (User IR 01–20 · SnapTone 01–10 · NAM 01–32)",
    ],
    "Bóveda por Slots (IR · SnapTone · NAM)": [
      "Slot Vault (IR · SnapTone · NAM)",
      "Cofre por Slots (IR · SnapTone · NAM)",
    ],
    "Auto-guardado al subir · Vinculación manual disponible ▾": [
      "Auto-archived on upload · Manual linking available ▾",
      "Salvo automaticamente ao enviar · Vinculação manual disponível ▾",
    ],
    "User IR (01–20)": ["User IR (01–20)", "User IR (01–20)"],
    "SnapTone (01–10)": ["SnapTone (01–10)", "SnapTone (01–10)"],
    "NAM (01–32)": ["NAM (01–32)", "NAM (01–32)"],
    "✓ Verificado": ["✓ Verified", "✓ Verificado"],
    "En Bóveda": ["In Vault", "No Cofre"],
    "Sin archivo": ["No file", "Sem arquivo"],
    "Vincular": ["Link", "Vincular"],
    "Vincular archivo local a este slot": ["Link local file to this slot", "Vincular arquivo local a este slot"],
    "Subir este archivo al slot de la GP-200": ["Upload this file to GP-200 slot", "Enviar este arquivo ao slot da GP-200"],
    "Quitar de la Bóveda": ["Remove from Vault", "Remover do Cofre"],
    "En GP-200 · sin respaldo local": ["On GP-200 · no local backup", "Na GP-200 · sem backup local"],
    "Guardado en Bóveda": ["Saved in Vault", "Salvo no Cofre"],
    "Exportar presets, escenas, NAMs, IRs, SnapTones y Globales en un solo .zip": [
      "Export presets, scenes, NAMs, IRs, SnapTones & Globals into one .zip",
      "Exportar presets, cenas, NAMs, IRs, SnapTones e Globais em um único .zip",
    ],
    "Importar un .zip de Rig Completo a tu Bóveda": [
      "Import a Full Rig .zip into your Vault",
      "Importar um .zip de Rig Completo para seu Cofre",
    ],
    "Restaurar en la GP-200 los elementos guardados en tu Bóveda": [
      "Restore items saved in your Vault to your GP-200",
      "Restaurar na GP-200 os itens salvos no seu Cofre",
    ],
    "Guardar configuración Global, Global EQ y Footswitches actuales en la Bóveda": [
      "Save current Global settings, Global EQ & Footswitches to Vault",
      "Salvar ajustes Globais, Global EQ e Footswitches atuais no Cofre",
    ],
    "✓ Ajustes Globales, EQ y Footswitches guardados en la Bóveda": [
      "✓ Global settings, EQ & Footswitches saved to Vault",
      "✓ Ajustes Globais, EQ e Footswitches salvos no Cofre",
    ],
    "✓ Ajustes Globales y Footswitches guardados": [
      "✓ Global settings & Footswitches saved",
      "✓ Ajustes Globais e Footswitches salvos",
    ],
    "Exportando Rig Completo (.zip)...": ["Exporting Full Rig (.zip)...", "Exportando Rig Completo (.zip)..."],
    "Importando Rig Completo a la Bóveda...": ["Importing Full Rig to Vault...", "Importando Rig Completo no Cofre..."],
    "¿Restaurar las secciones seleccionadas desde la Bóveda en tu GP-200? Esto sobrescribirá esos slots en la pedalera.": [
      "Restore the selected sections from your Vault to your GP-200? This will overwrite those slots on the pedal.",
      "Restaurar as seções selecionadas do Cofre na sua GP-200? Isso sobrescreverá esses slots na pedaleira.",
    ],
    "✓ Restauración del Rig completada": ["✓ Rig restore complete", "✓ Restauração do Rig concluída"],
    "Restaurando Ajustes Globales, EQ y Footswitches...": [
      "Restoring Global settings, EQ & Footswitches...",
      "Restaurando Ajustes Globais, EQ e Footswitches...",
    ],
    "Restaurando presets y escenas...": ["Restoring presets & scenes...", "Restaurando presets e cenas..."],
    "Formato de archivo no válido para este slot.": [
      "Invalid file format for this slot.",
      "Formato de arquivo inválido para este slot.",
    ],
    "Archivo no encontrado en Bóveda": ["File not found in Vault", "Arquivo não encontrado no Cofre"],
    "Bóveda vacía": ["Vault is empty", "Cofre vazio"],

    // === Google Drive Personal Cloud Sync ===
    "Nube Personal · Google Drive": ["Personal Cloud · Google Drive", "Nuvem Pessoal · Google Drive"],
    "☁ Conectar Google Drive": ["☁ Connect Google Drive", "☁ Conectar Google Drive"],
    "☁↑ Subir a Drive": ["☁↑ Upload to Drive", "☁↑ Enviar ao Drive"],
    "☁↓ Traer de Drive": ["☁↓ Pull from Drive", "☁↓ Baixar do Drive"],
    "Salir": ["Sign out", "Sair"],
    "Sin Client ID": ["No Client ID", "Sem Client ID"],
    "Configurar OAuth Client ID de Google Drive": [
      "Configure Google Drive OAuth Client ID",
      "Configurar OAuth Client ID do Google Drive",
    ],
    "Subir Rig Completo desde tu Bóveda a Google Drive": [
      "Upload Full Rig from your Vault to Google Drive",
      "Enviar Rig Completo do Cofre para o Google Drive",
    ],
    "Descargar Rig Completo desde Google Drive a tu Bóveda": [
      "Download Full Rig from Google Drive into your Vault",
      "Baixar Rig Completo do Google Drive para seu Cofre",
    ],
    "Sincronizá tu Rig Completo (presets, escenas, NAMs, IRs, SnapTones y Globales) en tu propio Google Drive.": [
      "Sync your Full Rig (presets, scenes, NAMs, IRs, SnapTones & Globals) privately to your own Google Drive.",
      "Sincronize seu Rig Completo (presets, cenas, NAMs, IRs, SnapTones e Globais) no seu próprio Google Drive.",
    ],
    "Sincronizá tu Rig Completo en tu propio Google Drive (PC ↔ Android).": [
      "Sync your Full Rig privately to your own Google Drive (PC ↔ Android).",
      "Sincronize seu Rig Completo no seu próprio Google Drive (PC ↔ Android).",
    ],
    "Conectado a tu Google Drive · Tocá «Subir a Drive» para guardar tu primer Rig Completo.": [
      "Connected to your Google Drive · Click «Upload to Drive» to save your first Full Rig.",
      "Conectado ao seu Google Drive · Clique em «Enviar ao Drive» para salvar seu primeiro Rig Completo.",
    ],
    "Conectado a tu Google Drive · Tocá «Subir a Drive» para guardar tu Rig Completo.": [
      "Connected to your Google Drive · Tap «Upload to Drive» to save your Full Rig.",
      "Conectado ao seu Google Drive · Toque em «Enviar ao Drive» para salvar seu Rig Completo.",
    ],
    "✓ Configuración de Google Drive guardada": [
      "✓ Google Drive settings saved",
      "✓ Configurações do Google Drive salvas",
    ],
    "Subiendo Rig Completo a Google Drive...": [
      "Uploading Full Rig to Google Drive...",
      "Enviando Rig Completo para o Google Drive...",
    ],
    "Descargando Rig Completo desde Google Drive...": [
      "Downloading Full Rig from Google Drive...",
      "Baixando Rig Completo do Google Drive...",
    ],
    "Desconectado de Google Drive": ["Disconnected from Google Drive", "Desconectado do Google Drive"],
    "✓ Conectado a Google Drive": ["✓ Connected to Google Drive", "✓ Conectado ao Google Drive"],
    "Error conectando Google Drive": ["Error connecting Google Drive", "Erro ao conectar Google Drive"],
    "Client Secret (opcional)": ["Client Secret (optional)", "Client Secret (opcional)"],
    "Google OAuth Client ID (.apps.googleusercontent.com)": [
      "Google OAuth Client ID (.apps.googleusercontent.com)",
      "Google OAuth Client ID (.apps.googleusercontent.com)",
    ],
    "Rig Completo & Bóveda por Slots": ["Full Rig & Slot Vault", "Rig Completo e Cofre por Slots"],
    "Exportá, importá o restaurá tu GP-200 completa": [
      "Export, import, or restore your entire GP-200",
      "Exporte, importe ou restaure sua GP-200 completa",
    ],
    "Configurar": ["Configure", "Configurar"],
    "Respaldos en la Nube": ["Cloud Backups", "Backups na Nuvem"],
    "Guardá tu GP-200 completa en tu Google Drive sin gastar espacio del teléfono.": [
      "Back up your entire GP-200 to your Google Drive without using phone storage.",
      "Salve toda a sua GP-200 no seu Google Drive sem gastar espaço do celular.",
    ],
    "☁ Nuevo Backup en Nube": ["☁ New Cloud Backup", "☁ Novo Backup na Nuvem"],
    "☁↓ Último": ["☁↓ Latest", "☁↓ Último"],
    "Liberar copias locales del teléfono al terminar": [
      "Free local phone copies after upload",
      "Liberar cópias locais do celular ao concluir",
    ],
    "Almacenamiento de Google Drive": ["Google Drive storage", "Armazenamento do Google Drive"],
    "HISTORIAL EN LA NUBE": ["CLOUD HISTORY", "HISTÓRICO NA NUVEM"],
    "LIVE STUDIO · CENTRO DE RESPALDOS": ["LIVE STUDIO · BACKUP CENTER", "LIVE STUDIO · CENTRAL DE BACKUPS"],
    "Respaldos y Nube": ["Backups & Cloud", "Backups e Nuvem"],
    "Protegé y restaurá tus 256 presets, escenas, NAMs, User IRs, SnapTones y configuración global desde un solo lugar.": [
      "Back up and restore all 256 presets, scenes, NAMs, User IRs, SnapTones, and global settings in one place.",
      "Proteja e restaure seus 256 presets, cenas, NAMs, User IRs, SnapTones e ajustes globais em um só lugar.",
    ],
    "Opciones puntuales:": ["Quick options:", "Opções pontuais:"],
    "Respaldar GP-200": ["Back up GP-200", "Fazer backup da GP-200"],
    "⬆ Importar .zip": ["⬆ Import .zip", "⬆ Importar .zip"],
    "⋯ Más": ["⋯ More", "⋯ Mais"],
    "＋ Offline": ["＋ Offline", "＋ Offline"],
    "⬇ Offline": ["⬇ Offline", "⬇ Offline"],
    "＋ Guardar .nam offline": ["＋ Save .nam offline", "＋ Salvar .nam offline"],
    "＋ Guardar IR offline": ["＋ Save IR offline", "＋ Salvar IR offline"],
    "BIBLIOTECA OFFLINE (.NAM / .CLO)": ["OFFLINE LIBRARY (.NAM / .CLO)", "BIBLIOTECA OFFLINE (.NAM / .CLO)"],
    "BIBLIOTECA OFFLINE IR (.WAV)": ["OFFLINE IR LIBRARY (.WAV)", "BIBLIOTECA OFFLINE IR (.WAV)"],
    "Cabinas IR (.wav)": ["Cab IRs (.wav)", "Gabinetes IR (.wav)"],
    "Presets Guardados": ["Saved Presets", "Presets Salvos"],
    "Guardados": ["Saved", "Salvos"],
    "Sin subir": ["Pending upload", "Sem enviar"],
    "＋ Etiqueta": ["＋ Tag", "＋ Etiqueta"],
    "Etiquetas": ["Tags", "Etiquetas"],
    "Etiquetas del Preset": ["Preset Tags", "Etiquetas do Preset"],
    "Guardar etiquetas": ["Save tags", "Salvar etiquetas"],
    "Todas las etiquetas": ["All tags", "Todas as etiquetas"],
    "Organizador de Presets y Bancos": ["Preset & Bank Organizer", "Organizador de Presets e Bancos"],
    "Subir Preset a GP-200": ["Upload Preset to GP-200", "Enviar Preset à GP-200"],
    "⬆ Subir a GP-200": ["⬆ Upload to GP-200", "⬆ Enviar à GP-200"],
    "Incluir Escenas (A–D)": ["Include Scenes (A–D)", "Incluir Cenas (A–D)"],
    "Todo tu rig (256 presets, escenas, NAMs, User IRs, SnapTones y globales) en un solo lugar.": [
      "Your entire rig (256 presets, scenes, NAMs, User IRs, SnapTones & globals) in one place.",
      "Todo o seu rig (256 presets, cenas, NAMs, User IRs, SnapTones e globais) em um só lugar.",
    ],
    "Importar Rig a Bóveda (.zip)": ["Import Rig to Vault (.zip)", "Importar Rig ao Cofre (.zip)"],
    "Nube · Google Drive": ["Cloud · Google Drive", "Nuvem · Google Drive"],
    "Historial Local": ["Local History", "Histórico Local"],
    "Backups guardados en esta PC listos para restaurar completos o preset por preset.": [
      "Backups stored on this PC ready to restore in full or preset by preset.",
      "Backups salvos neste PC prontos para restaurar completos ou preset por preset.",
    ],
    "Bóveda por Slots": ["Slot Vault", "Cofre por Slots"],
    "Guardada Offline": ["Saved Offline", "Salvo Offline"],
    "Explorar": ["Browse", "Explorar"],
    "Restaurar": ["Restore", "Restaurar"],
    "Scenes (Mod)": ["Scenes (Mod)", "Scenes (Mod)"],
    "Más reciente": ["Latest", "Mais recente"],
    "Mod Personalizado": ["Custom Mod", "Mod Personalizado"],
    "Respaldos en la Nube · Google Drive": ["Cloud Backups · Google Drive", "Backups na Nuvem · Google Drive"],
    "Guardá tu GP-200 en tu Google Drive sin ocupar espacio del teléfono.": ["Save your GP-200 to Google Drive without using phone storage.", "Salve sua GP-200 no Google Drive sem ocupar espaço no celular."],
    "Bóveda por Slots": ["Slot Vault", "Cofre por Slots"],
    "Respaldos Locales (.zip)": ["Local Backups (.zip)", "Backups Locais (.zip)"],
    "Conectado a Google Drive": ["Connected to Google Drive", "Conectado ao Google Drive"],
    "1. Imagen": ["1. Image", "1. Imagem"],
    "2. Update": ["2. Update", "2. Update"],
    "3. Flash": ["3. Flash", "3. Flash"],
    "4. Reinicio": ["4. Reboot", "4. Reinício"],
    "Validando imagen FRMW": ["Validating FRMW image", "Validando imagem FRMW"],
    "✓ ¡Actualización completada!": ["✓ Update completed!", "✓ Atualização concluída!"],
    "✕ Error al actualizar": ["✕ Update failed", "✕ Erro ao atualizar"],
    "Opciones avanzadas de Bootloader": ["Advanced Bootloader Options", "Opções avançadas do Bootloader"],
    "Entrar a Modo Update manualmente": ["Enter Update Mode manually", "Entrar no Modo Update manualmente"],
    "✓ Ya está en Modo Update": ["✓ Already in Update Mode", "✓ Já está no Modo Update"],
    "⚡ Restaurar": ["⚡ Restore", "⚡ Restaurar"],
    "Eliminar de Drive": ["Delete from Drive", "Excluir do Drive"],
    "¿Eliminar este backup de tu Google Drive?": [
      "Delete this backup from your Google Drive?",
      "Excluir este backup do seu Google Drive?",
    ],
    "Backup eliminado de Google Drive": ["Backup deleted from Google Drive", "Backup excluído do Google Drive"],
    "Todavía no hay copias en tu Google Drive.": ["No backups in your Google Drive yet.", "Ainda não há cópias no seu Google Drive."],
    "Respaldos Locales y Archivo .zip (Offline)": ["Local Backups & .zip Archive (Offline)", "Backups Locais e Arquivo .zip (Offline)"],
    "Sin internet ▾": ["Offline ▾", "Offline ▾"],
    "BACKUPS LOCALES DE PRESETS": ["LOCAL PRESET BACKUPS", "BACKUPS LOCAIS DE PRESETS"],
    "Preparando backup...": ["Preparing backup...", "Preparando backup..."],
    "Preparando backup completo...": ["Preparing full backup...", "Preparando backup completo..."],
    "Iniciando backup en la nube...": ["Starting cloud backup...", "Iniciando backup na nuvem..."],
    "Actualizar historial y cuota": ["Refresh history & quota", "Atualizar histórico e cota"],
    "Actualizar historial y espacio de Drive...": ["Refreshing Drive history & storage...", "Atualizando histórico e espaço do Drive..."],
    "Actualizar historial y cuota de Google Drive...": ["Refreshing Google Drive history & quota...", "Atualizando histórico e cota do Google Drive..."],
    "Ilimitado": ["Unlimited", "Ilimitado"],
    "Conectado · Tocá «Nuevo Backup en Nube» para crear tu primer respaldo completo.": [
      "Connected · Tap «New Cloud Backup» to create your first full backup.",
      "Conectado · Toque em «Novo Backup na Nuvem» para criar seu primeiro backup completo.",
    ],
    "Conectado a tu Google Drive · Tocá «Nuevo Backup en Nube» para guardar tu primer Rig Completo.": [
      "Connected to your Google Drive · Click «New Cloud Backup» to save your first Full Rig.",
      "Conectado ao seu Google Drive · Clique em «Novo Backup na Nuvem» para salvar seu primeiro Rig Completo.",
    ],
  };

  // Build normalized lookup (whitespace-normalized lowercase Spanish -> entry) + reverse lookup
  const normKey = (s) => String(s || "").replace(/\s+/g, " ").trim().toLowerCase();
  const EXACT = new Map();
  const REV_TO_ES = new Map();
  Object.entries(DICT).forEach(([es, pair]) => {
    const entry = { es, en: pair[0], pt: pair[1] };
    EXACT.set(normKey(es), entry);
    if (pair[0]) REV_TO_ES.set(normKey(pair[0]), es);
    if (pair[1]) REV_TO_ES.set(normKey(pair[1]), es);
  });

  const PREFIX_RE = /^([●○↺↻⬇⬆✕‹›+＋▶⧉✓·⇄↕⚙★☆⚠⚡↑↓←→↔⋮•—–«»\s]*)(.*?)(\s*[▾▴→←↗›…]?)$/;

  function translateString(raw, lang) {
    if (!raw || typeof raw !== "string") return raw;
    if (lang === "es") return raw;
    const idx = lang === "en" ? "en" : "pt";

    // Preserve surrounding whitespace
    const lead = raw.match(/^\s*/)[0];
    const trail = raw.match(/\s*$/)[0];
    const core = raw.replace(/\s+/g, " ").trim();
    if (!core) return raw;

    // 1. Direct exact match (whitespace-normalized)
    const hit = EXACT.get(core.toLowerCase());
    if (hit) return lead + hit[idx] + trail;

    // 2. Prefix/suffix symbol match (e.g. "● ACTIVO", "↺ Restablecer", "Ficha ▾", "⇄ Intercambiar")
    const pm = core.match(PREFIX_RE);
    if (pm && pm[2]) {
      const innerHit = EXACT.get(pm[2].trim().toLowerCase());
      if (innerHit) return lead + pm[1] + innerHit[idx] + pm[3] + trail;
    }

    // 3. Dynamic template & phrase patterns
    let out = core;
    if (lang === "en") {
      out = out
        .replace(/^PÁGINA (\d+) DE (\d+) · PERILLAS (\d+)[–-](\d+) DE (\d+)$/i, "PAGE $1 OF $2 · KNOBS $3–$4 OF $5")
        .replace(/^PÁG (\d+)\/(\d+)$/i, "PAGE $1/$2")
        .replace(/^PÁG (\d+)$/i, "PG $1")
        .replace(/^ESCENA ([A-D])$/i, "SCENE $1")
        .replace(/^Escena ([A-D])$/i, "Scene $1")
        .replace(/^Capturar Escena ([A-D])$/i, "Capture Scene $1")
        .replace(/^BANCO (\d+)$/i, "BANK $1")
        .replace(/^Banco (\d+)$/i, "Bank $1")
        .replace(/^Nivelador de Volumen · BANCO (\d+)$/i, "Volume Leveler · BANK $1")
        .replace(/^Bloques invitados \(Delay\/Reverb\): (\d+) activos?$/i, "Guest blocks (Delay/Reverb): $1 active")
        .replace(/^(\d+) \/ (\d+) bloques$/i, "$1 / $2 blocks")
        .replace(/^(\d+) pendientes?$/i, "$1 pending")
        .replace(/^(\d+) pendientes PC$/i, "$1 pending PC")
        .replace(/^NAM (\d+) · Vacío$/i, "NAM $1 · Empty")
        .replace(/^IR (\d+) · Vacío$/i, "IR $1 · Empty")
        .replace(/^Patrón (\d+) · (.+) · (\d+) compás\(es\) · (\d+) golpes$/i, "Pattern $1 · $2 · $3 bar(s) · $4 hits")
        .replace(/^(\d+) captura\(s\) listas para flashear en 1 toque\.$/i, "$1 capture(s) ready to flash in 1 tap.")
        .replace(/^(\d+) efectos listos sin conexión$/i, "$1 effects ready offline")
        .replace(/^(\d+) cabina\(s\) User IR cargadas en tu GP-200\.$/i, "$1 User IR cab(s) loaded on your GP-200.")
        .replace(/^(\d+) ampli\(s\)\/pedal\(es\) NAM cargados en tu GP-200\.$/i, "$1 NAM amp(s)/pedal(s) loaded on your GP-200.")
        .replace(/^★ (\d+) con Escenas$/i, "★ $1 with Scenes")
        .replace(/^GP Forge Custom Mod \(MX42 \+ (\d+) efectos GPF1\)$/i, "GP Forge Custom Mod (MX42 + $1 GPF1 effects)")
        .replace(/^GP-200 conectada por USB \(([^)]+)\) · Elegí un \.bin y tocá «Actualizar Firmware»\.$/i, "GP-200 connected over USB ($1) · Pick a .bin and click 'Update Firmware'.")
        .replace(/^Color visual del aro LED \((.+)\) — click para cambiar$/i, (_, m) => `Visual LED ring color (${m.replace(/función/gi, "function")}) — click to change`)
        .replace(/^Última copia: (.+) · (\d+) presets con escenas · Disponible aunque la GP-200 esté desenchufada\.$/i, "Last backup: $1 · $2 presets with scenes · Available even when GP-200 is unplugged.")
        .replace(/^⬆ Restaurar todos \((\d+)\)$/i, "⬆ Restore all ($1)")
        .replace(/^Restaurando bancos(?: en la GP-200)?\.\.\. (\d+)\/(\d+) \((\d+)%\)$/i, "Restoring banks to GP-200... $1/$2 ($3%)")
        .replace(/^✓ Restaurados (\d+)\/(\d+) presets(.*)$/i, (_, a, b, r) => `✓ Restored ${a}/${b} presets${r.replace(/con Escenas/gi, "with Scenes")}`)
        .replace(/^✓ Backup importado \((\d+) presets\)$/i, "✓ Backup imported ($1 presets)")
        .replace(/^¿Restaurar todos los bancos de este backup \((\d+) presets(.*)\) en tu GP-200\? Esto sobrescribirá esos slots en la pedalera\.$/i, (_, n, r) => `Restore all banks from this backup (${n} presets${r.replace(/con Escenas/gi, "with Scenes")}) to your GP-200? This will overwrite those slots on the pedal.`)
        .replace(/^¿Importar y restaurar todos los bancos de "(.+)" en tu GP-200\? Esto sobrescribirá los slots incluidos en el backup\.$/i, 'Import and restore all banks from "$1" to your GP-200? This will overwrite the slots included in the backup.')
        .replace(/^Sincronizando Banco (\S+) → Banco (\S+)\.\.\.$/i, "Syncing Bank $1 → Bank $2...")
        .replace(/^✓ Banco (\S+) → Banco (\S+) listo$/i, "✓ Bank $1 → Bank $2 ready")
        .replace(/^Slot físico (\S+) · Arrastrá perillas · Doble click = Reset$/i, "Physical slot $1 · Drag knobs · Double-click = Reset")
        .replace(/^Margen libre:\s*/i, "Headroom: ")
        .replace(/^Capturar sonido actual en Escena ([A-D])$/i, "Capture current tone to Scene $1")
        .replace(/^Versión instalada:\s*/i, "Installed version: ")
        .replace(/^Actualizaciones automáticas/i, "Automatic updates")
        .replace(/^Guardado en GP-200/i, "Saved to GP-200")
        .replace(/^Guardado en PC:\s*/i, "Saved on PC: ")
        .replace(/^Clonado:\s*/i, "Cloned: ")
        .replace(/^Traído:\s*/i, "Pulled: ")
        .replace(/^Exportados (\d+) presets? \((\.json)\)$/i, "Exported $1 preset(s) ($2)")
        .replace(/^Importados (\d+) preset\(s\)$/i, "Imported $1 preset(s)")
        .replace(/^Nueva v(\S+) \(build (\d+) > (\d+)\) · Descargando APK\.\.\.$/i, "New v$1 (build $2 > $3) · Downloading APK...")
        .replace(/^✓ Al día: v(\S+) \(build (\d+) · nube (\d+) en (\S+)\)\.$/i, "✓ Up to date: v$1 (build $2 · cloud $3 on $4).")
        .replace(/^Error consultando nube:\s*/i, "Cloud check error: ")
        .replace(/^Descargando y cargando en (.+)\.\.\.$/i, "Downloading & loading into $1...")
        .replace(/^✓ Listo '(.+)' en (.+)!$/i, "✓ Ready '$1' in $2!")
        .replace(/^✓ Instalado en (.+): (.+)$/i, "✓ Installed in $1: $2")
        .replace(/^Cargando capturas de "(.+)"\.\.\.$/i, "Loading captures for \"$1\"...")
        .replace(/^Cargando\.\.\.$/i, "Loading...")
        .replace(/^Cargando /i, "Loading ")
        .replace(/^Leyendo /i, "Reading ")
        .replace(/^Guardando /i, "Saving ")
        .replace(/^Conectando /i, "Connecting ")
        .replace(/^Sincronizando /i, "Syncing ")
        .replace(/^Intercambiando /i, "Swapping ")
        .replace(/^Moviendo /i, "Moving ")
        .replace(/^Copiando /i, "Copying ")
        .replace(/^Error al /i, "Error ")
        .replace(/^(\d+) presets?$/i, "$1 presets")
        .replace(/^(\d+) modelos?$/i, "$1 models")
        .replace(/^(\d+) resultados?$/i, "$1 results")
        .replace(/^No se detectó la Valeton GP-200 por USB-MIDI en (Windows|macOS) \(([^)]+)\)\.(.*)$/i, "Valeton GP-200 not detected over USB-MIDI on $1 ($2).$3")
        .replace(/^(\d+) archivos?$/i, "$1 files")
        .replace(/^(\d+) bloques? activos?$/i, "$1 active blocks")
        .replace(/^En vivo: (\d+)% · Margen libre: (\d+)% · Si prendés los (\d+): (\d+)%$/i, "Live: $1% · Headroom: $2% · All $3 on: $4%")
        .replace(/^Nuevo preset offline · "(.+)" \(sin guardar\)$/i, 'New offline preset · "$1" (unsaved)')
        .replace(/^Modo Offline Studio · (.+)$/i, "Offline Studio Mode · $1")
        .replace(/^Compartir \((\d+)\)$/i, "Share ($1)")
        .replace(/^Exportar \/ Compartir \((\d+)\)$/i, "Export / Share ($1)")
        .replace(/^Batería: (.+?)( \(mín 25%\))?$/i, (_, lv, min) => `Battery: ${lv}${min ? " (min 25%)" : ""}`)
        .replace(/^Bloque copiado: (.+)$/i, "Block copied: $1")
        .replace(/^Bloque pegado: (.+)$/i, "Block pasted: $1")
        .replace(/^Guardar en (.+)$/i, "Save to $1")
        .replace(/^Guardado en (.+) \(backup previo automático hecho\)$/i, "Saved to $1 (auto backup created)")
        .replace(/^Guardado en (.+) \((\d+) presets con Escenas activas\)$/i, "Saved in $1 ($2 presets with active Scenes)")
        .replace(/^Guardado en (.+) · Listo para exportar \.zip$/i, "Saved in $1 · Ready to export .zip")
        .replace(/^Guardado en el teléfono, error al enviar a PC: (.+)$/i, "Saved on phone, failed to send to PC: $1")
        .replace(/^Revertido al guardado \((.+)\)$/i, "Reverted to saved ($1)")
        .replace(/^Tono copiado de (.+) → (.+)$/i, "Tone copied from $1 → $2")
        .replace(/^Comparando [Bb]anco (.+)$/i, "Comparing Bank $1")
        .replace(/^Banco (\S+) inicializado con tu tono actual\. Editá y volvé a pulsar A\/B para comparar\.$/i, "Bank $1 initialized with your current tone. Edit and press A/B again to compare.")
        .replace(/^Alineación: (.+)$/i, "Alignment: $1")
        .replace(/^Backup listo: (\d+) presets \((\d+) con Escenas\)$/i, "Backup ready: $1 presets ($2 with Scenes)")
        .replace(/^Respaldo completo: (\d+) presets \+ (\d+) con Escenas$/i, "Full backup: $1 presets + $2 with Scenes")
        .replace(/^Respaldo completo: (\d+) presets$/i, "Full backup: $1 presets")
        .replace(/^Respaldando Banco (\S+) por USB-C OTG\.\.\.$/i, "Backing up Bank $1 over USB-C OTG...")
        .replace(/^Empaquetando (\d+) banco\(s\)\.\.\.$/i, "Packaging $1 bank(s)...")
        .replace(/^Empaquetando Banco (\S+)\.\.\.$/i, "Packaging Bank $1...")
        .replace(/^Exportando Banco (\S+) \(\.zip\)\.\.\.$/i, "Exporting Bank $1 (.zip)...")
        .replace(/^Exportando escenas de (\d+) preset\(s\)\.\.\.$/i, "Exporting scenes for $1 preset(s)...")
        .replace(/^Enviando "(.+)" a la GP-200\.\.\.$/i, 'Sending "$1" to GP-200...')
        .replace(/^Enviando '(.+)' en vivo a la GP-200\.\.\.$/i, "Sending '$1' live to GP-200...")
        .replace(/^Enviando (.+)\.\.\.$/i, "Sending $1...")
        .replace(/^Verificando (.+)\.\.\.$/i, "Verifying $1...")
        .replace(/^Preparando sección (\d+\/\d+)$/i, "Preparing section $1")
        .replace(/^Cargando página (\d+)\.\.\.$/i, "Loading page $1...")
        .replace(/^Sin conexión \((.+)\)$/i, "Offline ($1)")
        .replace(/^Conectate a tu PC primero \((.+)\)$/i, "Connect to your PC first ($1)")
        .replace(/^PC no accesible \((.+)\)\. Presets seguros en el celu\.$/i, "PC unreachable ($1). Presets are safe on your phone.")
        .replace(/^PC leyendo GP-200: (.+)\.\.\.$/i, "PC reading GP-200: $1...")
        .replace(/^USB-C · Presets (.+) \(con escenas\)\.\.\.$/i, "USB-C · Presets $1 (with scenes)...")
        .replace(/^Copiando presets al teléfono: (.+)\.\.\.$/i, "Copying presets to phone: $1...")
        .replace(/^Leyendo y empaquetando (\d+) NAM\(s\) desde tu GP-200 por USB-C\.\.\.$/i, "Reading & packaging $1 NAM(s) from your GP-200 over USB-C...")
        .replace(/^Sincronización detenida \((.+)\)$/i, (_, rest) => `Sync stopped (${rest.replace(/presets guardados en Bóveda/gi, "presets saved to Vault").replace(/presets guardados/gi, "presets saved")})`)
        .replace(/^Copia del (.+) · (\d+) con escenas$/i, "Backup from $1 · $2 with scenes")
        .replace(/^(\d+) archivo\(s\) IR \.wav en (este teléfono|tu PC)\.$/i, (_, n, src) => `${n} IR .wav file(s) on ${src === "este teléfono" ? "this phone" : "your PC"}.`)
        .replace(/^NAM (\d+) vacío$/i, "NAM $1 empty")
        .replace(/^NAM (\d+) · vacío$/i, "NAM $1 · empty")
        .replace(/^User IR (\d+) vacío$/i, "User IR $1 empty")
        .replace(/^Subiendo SnapTone '(.+)' al slot (\d+)\.\.\.$/i, "Uploading SnapTone '$1' to slot $2...")
        .replace(/^Subiendo '(.+)' desde biblioteca al slot NAM (\d+)\.\.\. No desconectes la GP-200\.$/i, "Uploading '$1' from library to NAM slot $2... Do not disconnect GP-200.")
        .replace(/^Validando A2 Lite, respaldando slot (\d+) y subiendo '(.+)'\.\.\. No desconectes la GP-200\.$/i, "Validating A2 Lite, backing up slot $1 & uploading '$2'... Do not disconnect GP-200.")
        .replace(/^Respaldando y renombrando (.+) a «(.+)»\.\.\. No desconectes la GP-200\.$/i, "Backing up & renaming $1 to '$2'... Do not disconnect GP-200.")
        .replace(/^¿En qué slot NAM \(1[–-]32\) querés (?:cargar|subir) "(.+)"\?$/i, 'Which NAM slot (1–32) should "$1" be loaded into?')
        .replace(/^¿En qué slot NAM \(1[–-]32\) subir "(.+)"\?$/i, 'Which NAM slot (1–32) should "$1" be uploaded to?')
        .replace(/^¿En qué slot SnapTone \(1[–-]5 AMP, 6[–-]10 DST\) cargar "(.+)"\?$/i, 'Which SnapTone slot (1–5 AMP, 6–10 DST) should "$1" be loaded into?')
        .replace(/^Nuevo nombre para NAM (\d+) \(1[–-]16 caracteres ASCII\):$/i, "New name for NAM $1 (1–16 ASCII characters):")
        .replace(/^Se sobrescribirá el preset "(.+)" en la memoria Flash de tu GP-200\.$/i, 'This will overwrite preset "$1" in your GP-200 Flash memory.')
        .replace(/^Acortar a (\d+) compás\(es\) eliminará (\d+) golpe\(s\) fuera del nuevo final\. ¿Continuar\?$/i, "Shortening to $1 bar(s) will remove $2 hit(s) past the new end. Continue?")
        .replace(/^Nueva v(\S+) \(build (\d+) > (\d+)\) · Descargando última versión\.\.\.$/i, "New v$1 (build $2 > $3) · Downloading latest version...")
        .replace(/^Actualizando automáticamente a UI (\S+)\.\.\.$/i, "Auto-updating UI to $1...")
        .replace(/^Actualización automática iniciada \((.+)\)$/i, "Automatic update started ($1)")
        .replace(/^Listo para actualizar: (.+)$/i, "Ready to update: $1")
        .replace(/^GP-200 en Modo Update \(([^)]+)\) · Lista para escribir firmware\.$/i, "GP-200 in Update Mode ($1) · Ready to flash firmware.")
        .replace(/^Conectada · (.+)$/i, "Connected · $1")
        .replace(/^Control Móvil ACTIVO \((.+)\)$/i, "Mobile Control ACTIVE ($1)")
        .replace(/^Escena ([A-D]) capturada\. Recordá pulsar "Guardar en GP-200"\.$/i, 'Scene $1 captured. Remember to press "Save to GP-200".')
        .replace(/^Escena ([A-D]) borrada$/i, "Scene $1 cleared")
        .replace(/^Aplicando Escena (.+) → (.+)\.\.\.$/i, "Applying Scene $1 → $2...")
        .replace(/^Listo · Escena (.+) → (.+) aplicada\. Podés usar ↶ Deshacer\.$/i, "Done · Scene $1 → $2 applied. You can use ↶ Undo.")
        .replace(/^FS (\d+) \((.+)\) no tiene función asignada$/i, "FS $1 ($2) has no assigned function")
        .replace(/^FS (\d+) · Afinador (ON|OFF)$/i, "FS $1 · Tuner $2")
        .replace(/^FS (\d+) · Batería (PLAY|STOP)$/i, "FS $1 · Drums $2")
        .replace(/^FS (\d+) · Ritmo #(\d+)$/i, "FS $1 · Beat #$2")
        .replace(/^Parámetro (\d+)$/i, "Parameter $1")
        .replace(/^Acción (\d+)$/i, "Action $1")
        .replace(/^Cab IR '(.+)' listo para embeber en SnapTone$/i, "Cab IR '$1' ready to embed in SnapTone")
        .replace(/^Stock Oficial Valeton \((.+)\)$/i, (_, v) => `Official Valeton Stock (${v === "último" ? "latest" : v})`)
        .replace(/^Slot (\S+): (.+) \(solo lectura \/ exportación\)$/i, "Slot $1: $2 (read-only / export)")
        .replace(/^(\d+)% · (\d+)\/(\d+) \(([^)]+)\) · (\d+) con Escenas$/i, "$1% · $2/$3 ($4) · $5 with Scenes")
        .replace(/^\(\+ (\d+) con Escenas\)$/i, "(+ $1 with Scenes)")
        .replace(/^(\d+) \/ (\d+) copias$/i, "$1 / $2 copies")
        .replace(/^(.+) libres$/i, "$1 free")
        .replace(/^Usado total: (.+) de (.+) en tu Google Drive$/i, "Total used: $1 of $2 on your Google Drive")
        .replace(/^(\d+) backup\(s\) (?:guardados )?en tu Google Drive \(máx\. (\d+) con rotación automática\)\.$/i, "$1 backup(s) saved in your Google Drive (max $2 with auto-rotation).")
        .replace(/^Subiendo a Google Drive\.\.\. (.+)$/i, "Uploading to Google Drive... $1")
        .replace(/^(\d+) presets · ★ (\d+) Escenas(.*)$/i, "$1 presets · ★ $2 Scenes$3")
        .replace(/^· ★ (\d+) Escenas$/i, "· ★ $1 Scenes")
        .replace(/^Banco (\d+) \((\d+-[A-D]) a (\d+-[A-D]) \+ (?:sus )?escenas\)$/i, "Bank $1 ($2 to $3 + scenes)")
        .replace(/^2\. ELEGÍ EL PARÁMETRO DE (.+)$/i, "2. PICK PARAMETER FOR $1")
        .replace(/^Al inicio \(antes de (.+)\)$/i, "At start (before $1)")
        .replace(/^Al final \(después de (.+)\)$/i, "At end (after $1)")
        .replace(/^(Intercambiado|Movido|Copiado): Banco (\S+) → Banco (\S+) \((\d+) presets(.*)\)$/i, (_, v, a, b, n, rest) => {
          const vm = { intercambiado: "Swapped", movido: "Moved", copiado: "Copied" }[v.toLowerCase()] || v;
          return `${vm}: Bank ${a} → Bank ${b} (${n} presets${rest.replace(/escenas/gi, "scenes")})`;
        });
    } else if (lang === "pt") {
      out = out
        .replace(/^PÁGINA (\d+) DE (\d+) · PERILLAS (\d+)[–-](\d+) DE (\d+)$/i, "PÁGINA $1 DE $2 · KNOBS $3–$4 DE $5")
        .replace(/^PÁG (\d+)\/(\d+)$/i, "PÁG $1/$2")
        .replace(/^ESCENA ([A-D])$/i, "CENA $1")
        .replace(/^Escena ([A-D])$/i, "Cena $1")
        .replace(/^Capturar Escena ([A-D])$/i, "Capturar Cena $1")
        .replace(/^Nivelador de Volumen · BANCO (\d+)$/i, "Nivelador de Volume · BANCO $1")
        .replace(/^Bloques invitados \(Delay\/Reverb\): (\d+) activos?$/i, "Blocos convidados (Delay/Reverb): $1 ativos")
        .replace(/^(\d+) \/ (\d+) bloques$/i, "$1 / $2 blocos")
        .replace(/^(\d+) pendientes?$/i, "$1 pendentes")
        .replace(/^(\d+) pendientes PC$/i, "$1 pendentes PC")
        .replace(/^NAM (\d+) · Vacío$/i, "NAM $1 · Vazio")
        .replace(/^IR (\d+) · Vacío$/i, "IR $1 · Vazio")
        .replace(/^Patrón (\d+) · (.+) · (\d+) compás\(es\) · (\d+) golpes$/i, "Ritmo $1 · $2 · $3 compasso(s) · $4 batidas")
        .replace(/^(\d+) captura\(s\) listas para flashear en 1 toque\.$/i, "$1 captura(s) pronta(s) para enviar em 1 toque.")
        .replace(/^(\d+) efectos listos sin conexión$/i, "$1 efeitos prontos offline")
        .replace(/^(\d+) cabina\(s\) User IR cargadas en tu GP-200\.$/i, "$1 gabinete(s) User IR carregado(s) na sua GP-200.")
        .replace(/^(\d+) ampli\(s\)\/pedal\(es\) NAM cargados en tu GP-200\.$/i, "$1 amp(s)/pedal(is) NAM carregado(s) na sua GP-200.")
        .replace(/^★ (\d+) con Escenas$/i, "★ $1 com Cenas")
        .replace(/^GP Forge Custom Mod \(MX42 \+ (\d+) efectos GPF1\)$/i, "GP Forge Custom Mod (MX42 + $1 efeitos GPF1)")
        .replace(/^GP-200 conectada por USB \(([^)]+)\) · Elegí un \.bin y tocá «Actualizar Firmware»\.$/i, "GP-200 conectada via USB ($1) · Escolha um .bin e clique em 'Atualizar Firmware'.")
        .replace(/^Color visual del aro LED \((.+)\) — click para cambiar$/i, (_, m) => `Cor visual do anel LED (${m.replace(/función/gi, "função")}) — clique para mudar`)
        .replace(/^Última copia: (.+) · (\d+) presets con escenas · Disponible aunque la GP-200 esté desenchufada\.$/i, "Última cópia: $1 · $2 presets com cenas · Disponível mesmo com a GP-200 desconectada.")
        .replace(/^⬆ Restaurar todos \((\d+)\)$/i, "⬆ Restaurar todos ($1)")
        .replace(/^Restaurando bancos en la GP-200\.\.\. (\d+)\/(\d+) \((\d+)%\)$/i, "Restaurando bancos na GP-200... $1/$2 ($3%)")
        .replace(/^✓ Restaurados (\d+)\/(\d+) presets(.*)$/i, (_, a, b, r) => `✓ Restaurados ${a}/${b} presets${r.replace(/con Escenas/gi, "com Cenas")}`)
        .replace(/^✓ Backup importado \((\d+) presets\)$/i, "✓ Backup importado ($1 presets)")
        .replace(/^¿Restaurar todos los bancos de este backup \((\d+) presets(.*)\) en tu GP-200\? Esto sobrescribirá esos slots en la pedalera\.$/i, (_, n, r) => `Restaurar todos os bancos deste backup (${n} presets${r.replace(/con Escenas/gi, "com Cenas")}) na sua GP-200? Isso sobrescreverá esses slots na pedaleira.`)
        .replace(/^¿Importar y restaurar todos los bancos de "(.+)" en tu GP-200\? Esto sobrescribirá los slots incluidos en el backup\.$/i, 'Importar e restaurar todos os bancos de "$1" na sua GP-200? Isso sobrescreverá os slots incluídos no backup.')
        .replace(/^Sincronizando Banco (\S+) → Banco (\S+)\.\.\.$/i, "Sincronizando Banco $1 → Banco $2...")
        .replace(/^✓ Banco (\S+) → Banco (\S+) listo$/i, "✓ Banco $1 → Banco $2 pronto")
        .replace(/^Slot físico (\S+) · Arrastrá perillas · Doble click = Reset$/i, "Slot físico $1 · Arraste knobs · Duplo clique = Reset")
        .replace(/^Margen libre:\s*/i, "Margem livre: ")
        .replace(/^Capturar sonido actual en Escena ([A-D])$/i, "Capturar timbre atual na Cena $1")
        .replace(/^Versión instalada:\s*/i, "Versão instalada: ")
        .replace(/^Actualizaciones automáticas/i, "Atualizações automáticas")
        .replace(/^Guardado en GP-200/i, "Salvo na GP-200")
        .replace(/^Guardado en PC:\s*/i, "Salvo no PC: ")
        .replace(/^Clonado:\s*/i, "Clonado: ")
        .replace(/^Traído:\s*/i, "Importado: ")
        .replace(/^Exportados (\d+) presets? \((\.json)\)$/i, "Exportados $1 preset(s) ($2)")
        .replace(/^Importados (\d+) preset\(s\)$/i, "Importados $1 preset(s)")
        .replace(/^Nueva v(\S+) \(build (\d+) > (\d+)\) · Descargando APK\.\.\.$/i, "Nova v$1 (build $2 > $3) · Baixando APK...")
        .replace(/^✓ Al día: v(\S+) \(build (\d+) · nube (\d+) en (\S+)\)\.$/i, "✓ Atualizado: v$1 (build $2 · nuvem $3 em $4).")
        .replace(/^Error consultando nube:\s*/i, "Erro ao consultar nuvem: ")
        .replace(/^Descargando y cargando en (.+)\.\.\.$/i, "Baixando e carregando em $1...")
        .replace(/^✓ Listo '(.+)' en (.+)!$/i, "✓ Pronto '$1' em $2!")
        .replace(/^✓ Instalado en (.+): (.+)$/i, "✓ Instalado em $1: $2")
        .replace(/^Cargando capturas de "(.+)"\.\.\.$/i, "Carregando capturas de \"$1\"...")
        .replace(/^Cargando\.\.\.$/i, "Carregando...")
        .replace(/^Cargando /i, "Carregando ")
        .replace(/^Leyendo /i, "Lendo ")
        .replace(/^Guardando /i, "Salvando ")
        .replace(/^Intercambiando /i, "Trocando ")
        .replace(/^Error al /i, "Erro ao ")
        .replace(/^No se detectó la Valeton GP-200 por USB-MIDI en (Windows|macOS) \(([^)]+)\)\.(.*)$/i, "Valeton GP-200 não detectada via USB-MIDI no $1 ($2).$3")
        .replace(/^(\d+) archivos?$/i, "$1 arquivos")
        .replace(/^(\d+) bloques? activos?$/i, "$1 blocos ativos")
        .replace(/^En vivo: (\d+)% · Margen libre: (\d+)% · Si prendés los (\d+): (\d+)%$/i, "Ao vivo: $1% · Margem livre: $2% · Todos $3 ligados: $4%")
        .replace(/^Nuevo preset offline · "(.+)" \(sin guardar\)$/i, 'Novo preset offline · "$1" (não salvo)')
        .replace(/^Modo Offline Studio · (.+)$/i, "Modo Estúdio Offline · $1")
        .replace(/^Compartir \((\d+)\)$/i, "Compartilhar ($1)")
        .replace(/^Exportar \/ Compartir \((\d+)\)$/i, "Exportar / Compartilhar ($1)")
        .replace(/^Batería: (.+?)( \(mín 25%\))?$/i, (_, lv, min) => `Bateria: ${lv}${min ? " (mín 25%)" : ""}`)
        .replace(/^Bloque copiado: (.+)$/i, "Bloco copiado: $1")
        .replace(/^Bloque pegado: (.+)$/i, "Bloco colado: $1")
        .replace(/^Guardar en (.+)$/i, "Salvar em $1")
        .replace(/^Guardado en (.+) \(backup previo automático hecho\)$/i, "Salvo em $1 (backup automático criado)")
        .replace(/^Guardado en (.+) \((\d+) presets con Escenas activas\)$/i, "Salvo em $1 ($2 presets com Cenas ativas)")
        .replace(/^Guardado en (.+) · Listo para exportar \.zip$/i, "Salvo em $1 · Pronto para exportar .zip")
        .replace(/^Guardado en el teléfono, error al enviar a PC: (.+)$/i, "Salvo no celular, erro ao enviar ao PC: $1")
        .replace(/^Revertido al guardado \((.+)\)$/i, "Revertido para o salvo ($1)")
        .replace(/^Tono copiado de (.+) → (.+)$/i, "Timbre copiado de $1 → $2")
        .replace(/^Alineación: (.+)$/i, "Alinhamento: $1")
        .replace(/^Backup listo: (\d+) presets \((\d+) con Escenas\)$/i, "Backup pronto: $1 presets ($2 com Cenas)")
        .replace(/^Respaldo completo: (\d+) presets \+ (\d+) con Escenas$/i, "Backup completo: $1 presets + $2 com Cenas")
        .replace(/^Respaldo completo: (\d+) presets$/i, "Backup completo: $1 presets")
        .replace(/^Respaldando Banco (\S+) por USB-C OTG\.\.\.$/i, "Fazendo backup do Banco $1 via USB-C OTG...")
        .replace(/^Empaquetando (\d+) banco\(s\)\.\.\.$/i, "Empacotando $1 banco(s)...")
        .replace(/^Empaquetando Banco (\S+)\.\.\.$/i, "Empacotando Banco $1...")
        .replace(/^Exportando Banco (\S+) \(\.zip\)\.\.\.$/i, "Exportando Banco $1 (.zip)...")
        .replace(/^Exportando escenas de (\d+) preset\(s\)\.\.\.$/i, "Exportando cenas de $1 preset(s)...")
        .replace(/^Enviando "(.+)" a la GP-200\.\.\.$/i, 'Enviando "$1" para a GP-200...')
        .replace(/^Enviando '(.+)' en vivo a la GP-200\.\.\.$/i, "Enviando '$1' ao vivo para a GP-200...")
        .replace(/^Preparando sección (\d+\/\d+)$/i, "Preparando seção $1")
        .replace(/^Cargando página (\d+)\.\.\.$/i, "Carregando página $1...")
        .replace(/^Sin conexión \((.+)\)$/i, "Sem conexão ($1)")
        .replace(/^Conectate a tu PC primero \((.+)\)$/i, "Conecte-se ao seu PC primeiro ($1)")
        .replace(/^PC no accesible \((.+)\)\. Presets seguros en el celu\.$/i, "PC inacessível ($1). Presets seguros no celular.")
        .replace(/^PC leyendo GP-200: (.+)\.\.\.$/i, "PC lendo GP-200: $1...")
        .replace(/^USB-C · Presets (.+) \(con escenas\)\.\.\.$/i, "USB-C · Presets $1 (com cenas)...")
        .replace(/^Copiando presets al teléfono: (.+)\.\.\.$/i, "Copiando presets para o celular: $1...")
        .replace(/^Leyendo y empaquetando (\d+) NAM\(s\) desde tu GP-200 por USB-C\.\.\.$/i, "Lendo e empacotando $1 NAM(s) da sua GP-200 via USB-C...")
        .replace(/^Sincronización detenida \((.+)\)$/i, (_, rest) => `Sincronização interrompida (${rest.replace(/presets guardados en Bóveda/gi, "presets salvos no Cofre").replace(/presets guardados/gi, "presets salvos")})`)
        .replace(/^Copia del (.+) · (\d+) con escenas$/i, "Cópia de $1 · $2 com cenas")
        .replace(/^(\d+) archivo\(s\) IR \.wav en (este teléfono|tu PC)\.$/i, (_, n, src) => `${n} arquivo(s) IR .wav em ${src === "este teléfono" ? "este celular" : "seu PC"}.`)
        .replace(/^NAM (\d+) vacío$/i, "NAM $1 vazio")
        .replace(/^NAM (\d+) · vacío$/i, "NAM $1 · vazio")
        .replace(/^User IR (\d+) vacío$/i, "User IR $1 vazio")
        .replace(/^Subiendo SnapTone '(.+)' al slot (\d+)\.\.\.$/i, "Enviando SnapTone '$1' para o slot $2...")
        .replace(/^Subiendo '(.+)' desde biblioteca al slot NAM (\d+)\.\.\. No desconectes la GP-200\.$/i, "Enviando '$1' da biblioteca para o slot NAM $2... Não desconecte a GP-200.")
        .replace(/^Validando A2 Lite, respaldando slot (\d+) y subiendo '(.+)'\.\.\. No desconectes la GP-200\.$/i, "Validando A2 Lite, salvando slot $1 e enviando '$2'... Não desconecte a GP-200.")
        .replace(/^Respaldando y renombrando (.+) a «(.+)»\.\.\. No desconectes la GP-200\.$/i, "Salvando e renomeando $1 para '$2'... Não desconecte a GP-200.")
        .replace(/^¿En qué slot NAM \(1[–-]32\) querés (?:cargar|subir) "(.+)"\?$/i, 'Em qual slot NAM (1–32) deseja carregar "$1"?')
        .replace(/^¿En qué slot NAM \(1[–-]32\) subir "(.+)"\?$/i, 'Em qual slot NAM (1–32) deseja enviar "$1"?')
        .replace(/^¿En qué slot SnapTone \(1[–-]5 AMP, 6[–-]10 DST\) cargar "(.+)"\?$/i, 'Em qual slot SnapTone (1–5 AMP, 6–10 DST) deseja carregar "$1"?')
        .replace(/^Nuevo nombre para NAM (\d+) \(1[–-]16 caracteres ASCII\):$/i, "Novo nome para NAM $1 (1–16 caracteres ASCII):")
        .replace(/^Se sobrescribirá el preset "(.+)" en la memoria Flash de tu GP-200\.$/i, 'O preset "$1" será sobrescrito na memória Flash da sua GP-200.')
        .replace(/^Acortar a (\d+) compás\(es\) eliminará (\d+) golpe\(s\) fuera del nuevo final\. ¿Continuar\?$/i, "Encurtar para $1 compasso(s) removerá $2 batida(s) após o novo fim. Continuar?")
        .replace(/^Nueva v(\S+) \(build (\d+) > (\d+)\) · Descargando última versión\.\.\.$/i, "Nova v$1 (build $2 > $3) · Baixando última versão...")
        .replace(/^Actualizando automáticamente a UI (\S+)\.\.\.$/i, "Atualizando automaticamente a UI para $1...")
        .replace(/^Actualización automática iniciada \((.+)\)$/i, "Atualização automática iniciada ($1)")
        .replace(/^Listo para actualizar: (.+)$/i, "Pronto para atualizar: $1")
        .replace(/^GP-200 en Modo Update \(([^)]+)\) · Lista para escribir firmware\.$/i, "GP-200 em Modo Update ($1) · Pronta para gravar firmware.")
        .replace(/^Control Móvil ACTIVO \((.+)\)$/i, "Controle Móvel ATIVO ($1)")
        .replace(/^Escena ([A-D]) capturada\. Recordá pulsar "Guardar en GP-200"\.$/i, 'Cena $1 capturada. Lembre-se de clicar em "Salvar na GP-200".')
        .replace(/^Escena ([A-D]) borrada$/i, "Cena $1 apagada")
        .replace(/^Aplicando Escena (.+) → (.+)\.\.\.$/i, "Aplicando Cena $1 → $2...")
        .replace(/^Listo · Escena (.+) → (.+) aplicada\. Podés usar ↶ Deshacer\.$/i, "Pronto · Cena $1 → $2 aplicada. Você pode usar ↶ Desfazer.")
        .replace(/^FS (\d+) \((.+)\) no tiene función asignada$/i, "FS $1 ($2) não tem função atribuída")
        .replace(/^FS (\d+) · Batería (PLAY|STOP)$/i, "FS $1 · Bateria $2")
        .replace(/^Parámetro (\d+)$/i, "Parâmetro $1")
        .replace(/^Acción (\d+)$/i, "Ação $1")
        .replace(/^Cab IR '(.+)' listo para embeber en SnapTone$/i, "Cab IR '$1' pronto para embutir no SnapTone")
        .replace(/^(\d+)% · (\d+)\/(\d+) \(([^)]+)\) · (\d+) con Escenas$/i, "$1% · $2/$3 ($4) · $5 com Cenas")
        .replace(/^\(\+ (\d+) con Escenas\)$/i, "(+ $1 com Cenas)")
        .replace(/^(\d+) \/ (\d+) copias$/i, "$1 / $2 cópias")
        .replace(/^(.+) libres$/i, "$1 livres")
        .replace(/^Usado total: (.+) de (.+) en tu Google Drive$/i, "Uso total: $1 de $2 no seu Google Drive")
        .replace(/^(\d+) backup\(s\) (?:guardados )?en tu Google Drive \(máx\. (\d+) con rotación automática\)\.$/i, "$1 backup(s) salvos no seu Google Drive (máx. $2 com rotação automática).")
        .replace(/^Subiendo a Google Drive\.\.\. (.+)$/i, "Enviando ao Google Drive... $1")
        .replace(/^(\d+) presets · ★ (\d+) Escenas(.*)$/i, "$1 presets · ★ $2 Cenas$3")
        .replace(/^· ★ (\d+) Escenas$/i, "· ★ $1 Cenas")
        .replace(/^2\. ELEGÍ EL PARÁMETRO DE (.+)$/i, "2. ESCOLHA O PARÂMETRO DE $1")
        .replace(/^Al inicio \(antes de (.+)\)$/i, "No início (antes de $1)")
        .replace(/^Al final \(después de (.+)\)$/i, "No final (após $1)")
        .replace(/^(Intercambiado|Movido|Copiado): Banco (\S+) → Banco (\S+) \((\d+) presets(.*)\)$/i, (_, v, a, b, n, rest) => {
          const vm = { intercambiado: "Trocado", movido: "Movido", copiado: "Copiado" }[v.toLowerCase()] || v;
          return `${vm}: Banco ${a} → Banco ${b} (${n} presets${rest.replace(/escenas/gi, "cenas")})`;
        });
    }
    return out !== core ? (lead + out + trail) : raw;
  }

  const origText = new WeakMap();
  const origAttr = new WeakMap();
  const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "CODE", "PRE", "SVG", "PATH", "TEXT"]);
  const SKIP_SEL = ".block-model-btn, .mblock-model, #inspTitle, #mName, #presetNameInput, #mOffNameInput";

  let currentLang = localStorage.getItem(LANG_KEY) || "es";
  if (!["es", "en", "pt"].includes(currentLang)) currentLang = "es";
  let applying = false;

  // Wrap window.confirm, alert & prompt so native dialogs also honor active language
  if (typeof window !== "undefined") {
    if (typeof window.confirm === "function") {
      const _nativeConfirm = window.confirm.bind(window);
      window.confirm = function (msg) {
        return _nativeConfirm(currentLang === "es" ? msg : translateString(String(msg || ""), currentLang));
      };
    }
    if (typeof window.alert === "function") {
      const _nativeAlert = window.alert.bind(window);
      window.alert = function (msg) {
        return _nativeAlert(currentLang === "es" ? msg : translateString(String(msg || ""), currentLang));
      };
    }
    if (typeof window.prompt === "function") {
      const _nativePrompt = window.prompt.bind(window);
      window.prompt = function (msg, defVal) {
        const tMsg = currentLang === "es" ? msg : translateString(String(msg || ""), currentLang);
        return _nativePrompt(tMsg, defVal);
      };
    }
  }

  function canonicalEs(val) {
    if (!val || typeof val !== "string") return val;
    const rev = REV_TO_ES.get(normKey(val));
    if (rev) {
      const lead = val.match(/^\s*/)[0];
      const trail = val.match(/\s*$/)[0];
      return lead + rev + trail;
    }
    return val;
  }

  function shouldSkipEl(el) {
    if (!el || el.nodeType !== 1) return false;
    if (SKIP_TAGS.has(el.tagName)) return true;
    if (el.closest && el.closest(SKIP_SEL)) return true;
    return false;
  }

  const ATTRS = ["placeholder", "title", "aria-label", "data-tip", "label"];

  function processNode(root, lang) {
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let node;
    while ((node = walker.nextNode())) {
      const parent = node.parentElement;
      if (!parent || shouldSkipEl(parent)) continue;
      if (!origText.has(node)) {
        origText.set(node, canonicalEs(node.nodeValue));
      }
      const base = origText.get(node);
      const next = lang === "es" ? base : translateString(base, lang);
      if (node.nodeValue !== next) node.nodeValue = next;
    }

    if (root.querySelectorAll) {
      root.querySelectorAll("[placeholder], [title], [aria-label], [data-tip], optgroup[label]").forEach((el) => {
        if (shouldSkipEl(el)) return;
        let rec = origAttr.get(el);
        if (!rec) {
          rec = {};
          ATTRS.forEach((a) => {
            const v = el.getAttribute(a);
            rec[a] = v != null ? canonicalEs(v) : null;
          });
          origAttr.set(el, rec);
        }
        ATTRS.forEach((a) => {
          if (rec[a] != null) {
            const nv = lang === "es" ? rec[a] : translateString(rec[a], lang);
            if (el.getAttribute(a) !== nv) el.setAttribute(a, nv);
          }
        });
      });
    }
  }

  let _origDocTitle = null;
  function applyGlobalLang(lang) {
    const code = ["es", "en", "pt"].includes(lang) ? lang : "es";
    currentLang = code;
    document.documentElement.lang = code;
    try { localStorage.setItem(LANG_KEY, code); } catch (_) {}
    applying = true;
    try {
      if (_origDocTitle == null && document.title) _origDocTitle = canonicalEs(document.title);
      if (_origDocTitle) document.title = code === "es" ? _origDocTitle : translateString(_origDocTitle, code);
      if (document.body) processNode(document.body, code);
    } finally {
      applying = false;
    }
  }

  let _moTimer = null;
  const observer = new MutationObserver((mutations) => {
    if (applying) return;
    for (const m of mutations) {
      if (m.type === "characterData" && m.target) {
        origText.set(m.target, canonicalEs(m.target.nodeValue));
      } else if (m.type === "attributes" && m.target && m.attributeName) {
        const rec = origAttr.get(m.target) || {};
        const v = m.target.getAttribute(m.attributeName);
        rec[m.attributeName] = v != null ? canonicalEs(v) : null;
        origAttr.set(m.target, rec);
      }
    }
    if (currentLang === "es") return;
    clearTimeout(_moTimer);
    _moTimer = setTimeout(() => {
      if (applying || currentLang === "es") return;
      applying = true;
      try {
        if (document.body) processNode(document.body, currentLang);
      } finally {
        applying = false;
      }
    }, 35);
  });

  function startObserver() {
    if (!document.body) return;
    applyGlobalLang(currentLang);
    observer.observe(document.body, {
      childList: true,
      subtree: true,
      characterData: true,
      attributes: true,
      attributeFilter: ATTRS,
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", startObserver);
  } else {
    startObserver();
  }

  window.LiveStudioI18n = {
    apply: applyGlobalLang,
    getLang: () => currentLang,
    t: (s) => translateString(s, currentLang),
  };
})();
