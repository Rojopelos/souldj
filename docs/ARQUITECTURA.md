# Documentación técnica

**Español** · [English](en/ARCHITECTURE.md)

## Visión general

```
┌──────────────── Navegador (http://127.0.0.1:8765) ────────────────┐
│ app/index.html: interfaz en un solo archivo (HTML + CSS + JS)      │
│ app/static/i18n.js: traducción al inglés                           │
│  Origen · Descargas · Reproductor · Marcador de playlists          │
└───────────────▲───────────────────────────────┬────────────────────┘
                │ JSON (fetch, sondeo cada 1,5–4 s)│ /audio/<id> (Range)
┌───────────────┴───────────────────────────────▼────────────────────┐
│ app/app.py: servidor HTTP local (solo biblioteca estándar)          │
│  · cola de trabajos (búsquedas) + lotes de descarga                  │
│  · clasificación y agrupación de versiones                           │
│  · renombrado, carpetas, estado persistente, informe                 │
│  · hilo de análisis BPM/tono (librosa) + etiquetas (mutagen)         │
│  · importación (texto/CSV/PDF, Spotify API) · IA (Claude Code)       │
└───────┬───────────────────────────┬──────────────────────┬─────────┘
        │ subprocess                │ subprocess           │ archivos
  sockseek (Soulseek)         claude -p (Claude Code)   listas/, peticiones/,
                                                        app/estado/, descargas
```

- **Sin dependencias para el núcleo:** `app.py` solo usa la biblioteca estándar de Python. `librosa`, `mutagen`,
  `soundfile` y `pypdf` son opcionales y se cargan bajo demanda.
- **Solo local:** el servidor escucha en `127.0.0.1` (`puerto_web`, 8765 por defecto).

## Integración con Sockseek

Toda la comunicación con Soulseek pasa por `run_sockseek(args, rol)`, que añade `--listen-port <puerto_soulseek>` y
`--no-progress`, ejecuta sin ventana (`CREATE_NO_WINDOW`) y guarda la salida completa en `app/logs/` (los errores
enlazan su log: `GET /log/<archivo>`). Según el rol usa una cuenta distinta, porque Soulseek no admite dos sesiones
con la misma: `descarga` → tu cuenta (puerto base); `busqueda` → `<usuario>_busca` (+1); `cola` → `<usuario>_cola`
(+2); `manual` → `<usuario>_manual` (+3, búsquedas manuales en su propio hilo), con tu misma contraseña vía `--user/--pass` (enmascarada en el log). Si una cuenta auxiliar no entra, ese rol
vuelve a tu cuenta y se serializa con `SESSION_LOCK`.

| Operación | Llamada |
| --- | --- |
| Buscar un tema | `sockseek "artist=…, title=…" -s --print json-all --format mp3,flac,wav,aiff --min-bitrate 320 --search-timeout 8000` |
| Búsqueda libre | `sockseek "<texto>" -s --print json-all …` |
| Descargar un lote | `sockseek <lista.txt> --input-type list -o <tmp> --no-skip-existing --no-write-index --concurrent-jobs N` (cada línea es un enlace `slsk://usuario/ruta`) |
| Probar la cuenta | `sockseek "title=test" -s --print json --search-timeout 1500` |

- **Una sola sesión a la vez:** Soulseek expulsa la sesión anterior si la misma cuenta entra dos veces. Por eso las
  búsquedas son secuenciales y las descargas se agrupan en lotes de N, que una única sesión descarga en paralelo.
- **Lectura de resultados:** `parse_results()` busca el primer bloque JSON en la salida (`extract_json`) y lo aplana
  sin depender del formato exacto de cada versión de Sockseek. Usa los campos `filename`, `username`, `bitrate`,
  `size` y `length`, o el enlace `slsk://` si viene. Si no hay enlace, lo construye como
  `slsk://<usuario>/<ruta con />`.
- **Errores:** `explain_error()` traduce los mensajes de Sockseek ("Too many files", "File not shared",
  "Failed to establish", "stale"…). El usuario que falla entra en `BAD_USERS` durante la sesión.

## Clasificación de versiones

`classify(nombre_archivo, título_lista)` asigna una categoría probando expresiones regulares de más a menos
específicas, después de quitar del nombre el propio título, para que "La Plena (W Sound 05)" o "Live" dentro del
título no confundan:

`acapella → instrumental → sped → mashup → djpool (intro/outro/clean/transition…) → live → bootleg → vip → remix
(remix/rework/refix/flip/relapse) → dub → radio → edit → extended → original → plain (sin etiqueta)`

- **Descarga automática** (`best_original`): considera `extended (0) → original (1) → plain (2) → radio (3)`. Desempata
  por formato preferido, bitrate, coincidencia con el artista y el orden de Sockseek.
- **Versión pedida:** si el título de la lista contiene una versión (`requested_version`, por ejemplo
  "(FISHER Rework)"), solo valen los resultados cuyo nombre incluya las palabras distintivas ("fisher").
- **Filtro de título** (`title_matches`): al menos el 70 % de las palabras del título base deben aparecer en el
  nombre del archivo.
- **Agrupación** (`version_key`): `categoría | remezclador`. El remezclador es la palabra anterior a
  Remix/Rework/Edit…, descartando palabras genéricas y del título. "Original" y "sin etiqueta" se agrupan juntos.
  La interfaz muestra un grupo por clave y la descarga de grupo (`queue_group`) prueba hasta 6 copias de esa versión.

## Nombres de archivo

`final_name()`:

- Lista + original o sin etiqueta → `Artista - Título.ext`.
- Lista + otra versión → `Artista - Título (Ext Mix | Radio Edit | <Remezclador> Remix | …).ext`.
- Búsqueda libre → nombre original del archivo descargado.
- `safe_filename()` sustituye los caracteres no válidos en Windows. Si el nombre ya existe, se añade " (2)", " (3)"…

Destino (`out_dir`): `carpeta_descargas[/<carpeta del tema o lista>][/<año>]`, según `carpeta_por_lista` y
`subcarpetas_por_ano`. La carpeta del tema (`Folder` del CSV) tiene prioridad sobre el nombre de la lista.

## Concurrencia

| Hilo | Función |
| --- | --- |
| HTTP (`ThreadingHTTPServer`) | Atiende la interfaz |
| `worker()` | Busca: consume `PRIORITY` (búsquedas manuales) y `JOBS` y deja los temas elegidos en `PENDING` |
| `downloader()` | Descarga en paralelo: en cuanto hay algo en `PENDING` lanza `run_batch()` con hasta N temas (con una sola cuenta, agrupa como antes) |
| `waiter()` | Con la cuenta `_cola`, espera turno con los temas de `WAITING` sin frenar lo demás |
| `monitor_progress()` | Durante un lote mide cada segundo el tamaño de los archivos `.incomplete` y calcula porcentaje y velocidad (media móvil) |
| `analysis_worker()` | Consume `ANALYSIS_Q`: analiza y etiqueta cada tema descargado |
| `ia_generar()` | Un hilo por petición que ejecuta `claude -p` |

Las elecciones manuales se insertan al principio de `PENDING`, así que salen en el siguiente lote.

### Reintentos y espera en cola

- Cada fallo marca al usuario en `BAD_USERS` (pasa al final de la preferencia, no se descarta) y añade **todas** sus
  copias de ese tema a `tried`/`tried_group`. Los límites de 6 intentos (`intentos`, `intentos_grupo`) cuentan
  descargas reales.
- Si el fallo es de usuario ocupado (`is_queue_error`: *Too many files*, cola, *stale*, *timed out*), el resultado
  queda con `cola=True`. Cuando no quedan más fuentes, `start_waiting()` pone el tema en **esperando cola** con la
  mejor de esas copias y lo añade a `WAITING`.
- `waiter()` lanza los temas de `WAITING` cuyo `proximo` ha vencido con `--max-stale-time 600000 --max-retries 3`
  desde la cuenta `_cola`; si sigue en cola, vuelve a intentarlo a los 30 s. Sin esa cuenta, lo hace `downloader()`
  cuando no hay nada más, cada 5 min, y un hilo corta la espera en cuanto llega una descarga nueva (`PENDING`); el
  tema vuelve a la espera en 60 s sin contar el intento. **Parar** vacía `WAITING` y mata los tres procesos.

## Año de lanzamiento

`ensure_year()` se ejecuta al procesar cada tema sin año (antes de buscar y descargar): `lookup_year()` consulta la
API de búsqueda de iTunes (sin clave; EE. UU. y España) y, si no hay coincidencias, MusicBrainz (máx. 1 petición/s,
con `User-Agent` propio). `_matches()` exige que coincida el artista y al menos el 75 % de las palabras del título sin
paréntesis; se elige el año más antiguo. Resultado en `year` + `year_auto`, con caché por sesión. Tras descargar, si
sigue sin año, `year_from_file()` lo lee de las etiquetas; `write_tags(year=…)` lo escribe si el archivo no lo tiene
(TDRC, DATE o ©day).

## Análisis de audio

`analyze_audio(path)` carga hasta 90 s del centro del tema a 22.050 Hz en mono.

- **BPM:** `librosa.feature.tempo` sobre la envolvente de onsets (mediana), afinado con una regresión lineal de los
  tiempos de pulso de `beat_track` si difiere menos del 6 %. Después se pliega al rango `[bpm_min, bpm_max]`
  (85–175 por defecto) duplicando o dividiendo.
- **Tono:** cromagrama CQT de la parte armónica (`effects.harmonic`), correlacionado con los perfiles de
  Krumhansl-Schmuckler en las 24 tonalidades. Se devuelve en notación musical (`Am`) y Camelot (`8A`).
- **Etiquetas** (`write_tags`):

  | Formato | BPM | Tono | Estrellas | Comentario |
  | --- | --- | --- | --- | --- |
  | MP3 / WAV / AIFF (ID3) | TBPM | TKEY | POPM "Windows Media Player 9 Series" (1/64/128/196/255) | COMM |
  | FLAC / OGG / Opus (Vorbis) | BPM | INITIALKEY | RATING (0–100) | COMMENT |
  | M4A | tmpo | ----:com.apple.iTunes:initialkey | ----:com.apple.iTunes:RATING | ©cmt |

  El tono se escribe en Camelot o en notación musical según `formato_tono`.

## Marcador de playlists

El botón **📥 SoulDJ** es un *bookmarklet* (el código está en `BM_CODE` dentro de `index.html`). Al pulsarlo en una
página compatible:

1. Abre una ventana `about:blank` en el mismo clic, para que no la bloquee el navegador, y muestra el progreso.
2. Detecta el servicio por el dominio y aplica su lector:

   | Servicio | Filas | Título | Artista |
   | --- | --- | --- | --- |
   | Spotify | `[data-testid=tracklist-row]` | `[data-testid=internal-track-link]` | `a[href*="/artist/"]` |
   | Amazon Music | `[data-testid=TrackItem_Title]` → `HorizontalItem` | `aria-label` | primera línea restante |
   | Deezer | `[data-testid=title]` → contenedor con `artist`+`duration` | sin el número inicial | `[data-testid=artist]` |
   | YouTube Music | `ytmusic-responsive-list-item-renderer` | `.title` (limpia "Official Video", "\| álbum"…) | 1.ª columna secundaria |
   | Apple Music | `[data-testid=track-list-item]` | `track-title` | `track-title-by-line` |
   | SoundCloud | `.trackList__item` | `.trackItem__trackTitle` (separa "Artista - Título") | `.trackItem__username` |
   | Tidal | `[data-test=tracklist-row]` | `table-cell-title` | `track-row-artist` |
   | Beatport | `a[href*="/track/"]` | texto + `MixName` entre paréntesis (sin Original/Extended Mix) | `a[href*="/artist/"]` |
   | Billboard | `.o-chart-results-list-row-container` | `h3` | `span` hermano (+ año en listas `year-end`) |

3. Baja por todos los contenedores con scroll hasta que el número de temas deja de crecer, porque las listas se
   cargan según bajas.
4. Navega a `http://127.0.0.1:<puerto>/#importar=<JSON>` (`{src, name, rows:[[artista, título, año?]]}`). La app lee
   el fragmento, normaliza artistas ("X & Y", "X x Y", "feat."), quita "[Explicit]" y rellena **Pegar lista**.

Al ser una navegación de nivel superior a `127.0.0.1`, no le afectan CORS ni el contenido mixto.

## Importar PDF

`parse_pdf()` (pypdf) recorre los textos de cada página con su fuente y tamaño. En las guías de Traktor/Rekordbox
detecta cada playlist por su título en negrita seguido de «PLAYLIST n / N PISTAS», y cada fila como: número en negrita
· textos normales · BPM en negrita (o —) · duración. Si hay dos tamaños de letra, el menor es el artista; si no, se
separa por « - ». `clean_entry()` quita BPM, tonos Camelot, números de pista, webs, kbps y restos de nombres de
archivo; `smart_title()` pone mayúsculas si todo viene en minúsculas. Otros PDF usan las líneas «Artista - Título».
`pdf_create_lists()` escribe un CSV por playlist con la columna `Folder`.

## Reproductor de carpetas y archivos

`/api/pl_abrir` (botón 📂: eliges un tema y se cargan los audios de su carpeta, empezando por él), `/api/pl_carpeta` y `/api/pl_archivo` abren un selector nativo (`pick_folder`/`pick_file`: AppleScript en macOS,
`zenity`/`kdialog` en Linux, tkinter en Windows), guardan las rutas en `EXT_FILES` y devuelven ids `x0, x1…`, que se
sirven por `/audio/x<n>` con soporte de `Range`. La interfaz cambia a modo «externo» y ⏮/⏭ recorren esa lista.

## Idiomas

La interfaz se escribe en español. `static/i18n.js` la traduce al inglés en el navegador: un diccionario de textos
exactos y una lista de patrones (expresiones regulares) para los textos con datos, aplicados con un `MutationObserver`
a cada texto y a los atributos `placeholder`/`title` que aparecen (también los mensajes del servidor y los `confirm`).
Los resultados se guardan en una caché. El idioma se guarda en `localStorage` (`souldj_lang`) y también se puede
forzar con `?lang=en`. Para añadir un idioma basta con otro diccionario.

## Persistencia

| Fichero | Contenido |
| --- | --- |
| `app/config.json` | Configuración (ver tabla siguiente) |
| `app/estado/<lista>.json` | Estado de cada tema: resultados, versión elegida, ruta, BPM/tono, estrellas, ocultos, interrumpidos |
| `app/estado/_busqueda_libre.json` | Búsquedas libres |
| `app/logs/*.txt` | Salida de cada llamada a Sockseek y a Claude, y excepciones |
| `informe_<lista>.csv` | Resumen por lista (`;`) |
| `sockseek.conf` | Cuenta de Soulseek (`username`, `password` y opciones de Sockseek) |

El estado se escribe de forma atómica (`.tmp` + `os.replace`), un fichero por lista. Al arrancar, `restore_session()`
vuelve a cargar todas las listas abiertas (`listas_abiertas`) y marca como *interrumpido* lo que estaba en cola,
descargando o esperando cola.

### `config.json`

| Clave | Por defecto | Descripción |
| --- | --- | --- |
| `sockseek` | `<carpeta>\sockseek.exe` | Ruta del ejecutable |
| `carpeta_descargas` | `<carpeta>\Descargas Auto` | Destino |
| `carpeta_por_lista`, `subcarpetas_por_ano` | `false` | Estructura de carpetas |
| `puerto_soulseek` | 50001 | Puerto de escucha de Sockseek (descargas); búsquedas +1, espera en colas +2, búsquedas manuales +3 |
| `puerto_web` | 8765 | Puerto de la interfaz |
| `bitrate_minimo` | 320 | kbps mínimos (los formatos sin pérdida siempre valen) |
| `formatos`, `formato_preferido` | mp3/flac/wav/aiff, mp3 | Formatos aceptados y preferido |
| `tiempo_busqueda_ms` | 8000 | Duración de cada búsqueda |
| `descargas_simultaneas` | 3 | Tamaño del lote (1–10) |
| `analizar_bpm_tono`, `formato_tono`, `bpm_min`, `bpm_max` | true, camelot, 85, 175 | Análisis |
| `spotify_id`, `spotify_secret` | vacío | Importación por API (opcional) |
| `extra_args` | `[]` | Argumentos extra para Sockseek |
| `listas_abiertas`, `ultima_lista` | `[]` | Listas en la zona de descargas |
| `claude_exe` | vacío | Ruta manual de Claude Code |
| `ventana_app` | true | Abrir como ventana de aplicación |
| `ultima_carpeta_pl` | vacío | Última carpeta usada en el reproductor |

## API HTTP local

Todas las rutas devuelven JSON. Las `POST` reciben JSON.

| Método | Ruta | Descripción |
| --- | --- | --- |
| GET | `/` | Interfaz |
| GET | `/audio/<id>`, `/audio/x<n>` | Archivo descargado o elegido en el reproductor (admite `Range`) |
| GET | `/api/estado` | Estado completo: temas, búsquedas libres, cola, velocidad, configuración, análisis |
| GET | `/api/listas` | CSV disponibles en `listas/` |
| GET | `/api/peticiones` | Peticiones de la IA con su estado |
| GET | `/api/cuenta` | ¿Hay cuenta de Soulseek? Devuelve el usuario |
| GET | `/api/ia_estado` | Claude Code, sesión y skill |
| POST | `/api/cargar` | `{lista}` carga un CSV |
| POST | `/api/ejecutar` | `{modo: auto\|buscar, ids?}` pone en cola |
| POST | `/api/elegir` | `{id, idx}` descarga una copia concreta (con prioridad) |
| POST | `/api/elegir_grupo` | `{id, vkey}` descarga la mejor copia de una versión (con prioridad) |
| POST | `/api/reintentar` | `{id, artist?, title?}` repite la búsqueda de un tema |
| POST | `/api/reintentar_fallidas` | Vuelve a poner en cola los errores |
| POST | `/api/continuar`, `/api/descartar_continuar` | Retoma o descarta lo interrumpido |
| POST | `/api/parar` | Vacía la cola y detiene Sockseek |
| POST | `/api/limpiar_completados`, `/api/mostrar_ocultos` | Ocultar o mostrar lo descargado |
| POST | `/api/buscar_libre`, `/api/borrar_libre` | Búsqueda manual |
| POST | `/api/buscar_manual` | `{id, texto}` busca a mano para un tema; los resultados se añaden a sus versiones con `manual=True` y `vkey` «manual\|…» |
| POST | `/api/valorar` | `{id, estrellas}` guarda la valoración en la app y en el archivo |
| POST | `/api/analizar` | Pone en cola el análisis BPM/tono |
| POST | `/api/config` | Cambia carpeta, subcarpetas, bitrate, simultáneas, claves de Spotify |
| POST | `/api/examinar` | Selector de carpeta nativo (`pick_folder`) |
| POST | `/api/abrir` | `{que: descargas\|logs\|listas\|peticiones}` abre la carpeta en el Explorador |
| POST | `/api/importar_texto` | `{texto, nombre}` texto o CSV → lista |
| POST | `/api/importar_spotify` | `{url, nombre}` playlist o álbum por la API de Spotify |
| POST | `/api/ver_lista` | `{archivo}` vista previa de una lista |
| POST | `/api/peticion`, `/api/borrar_peticion` | Crear (validada) o borrar una petición de IA |
| POST | `/api/ia_instalar_skill` | Copia la skill a `~/.claude/skills` |
| POST | `/api/ia_generar` | `{fichero}` ejecuta Claude Code sobre una petición |
| POST | `/api/cuenta`, `/api/cuenta_probar` | Guardar la cuenta de Soulseek o probar la conexión |
| POST | `/api/quitar_lista` | Saca una lista de la zona de descargas |
| POST | `/api/pdf_analizar`, `/api/pdf_crear` | Leer un PDF de playlists y crear sus listas (columna `Folder`) |
| POST | `/api/pl_abrir`, `/api/pl_carpeta`, `/api/pl_archivo` | Elegir música del equipo para el reproductor |
| POST | `/api/ia_login` | Abrir `claude auth login` en una consola |
| GET/POST | `/api/info`, `/api/ping`, `/api/adios`, `/api/salir` | Versión y autoría; latido y cierre de ventanas; salir |

## Formato de las listas (CSV)

Cabecera: `Year,Artist,Title,Genre`. También se aceptan `Artista/Título/Tema/Año/Género`, y `Folder`/`Carpeta`
(ruta con `/`, p. ej. `A-OLDies/Reco 2005`) para guardar cada tema en esa carpeta. Columnas opcionales
`SearchArtist` y `SearchTitle` para forzar los términos de búsqueda. Codificación UTF-8 (con o sin BOM), separador
`,` o `;`.

Términos de búsqueda por defecto (`search_terms`): primer artista y título sin paréntesis, más las palabras del
remezclador si la lista pide una versión concreta.

## Ejecutable e instalador

- **SoulDJ.exe** se compila con PyInstaller (`--windowed --onedir`). Con `sys.frozen`, `app.py` usa la carpeta del
  ejecutable como `BASE_DIR`, guarda los datos en `BASE_DIR\app` (misma estructura que la versión de código) y lee
  `index.html`, `static/` y la skill desde `sys._MEIPASS`. `--selftest` carga todo, analiza un WAV sintético y
  escribe `selftest.json` (código de salida 0/1); lo usa la compilación automática.
- **SoulDJ-Setup.exe** se genera con Inno Setup (`packaging/souldj.iss`): instalación por usuario
  (`PrivilegesRequired=lowest`) en `%LOCALAPPDATA%\Programs\SoulDJ`, incluye `sockseek.exe`, accesos directos,
  protocolo `souldj://`, tarea opcional para copiar la skill a `~/.claude/skills` y otra para instalar Claude Code.
- **macOS / Linux**: el mismo `SoulDJ` empaquetado (`.app` en un `.dmg`; carpeta en un `.tar.gz` con `instalar.sh` y
  `souldj.desktop`, que registra también `souldj://`). Los datos van en `~/SoulDJ`; al arrancar, `ensure_sockseek()`
  copia ahí el Sockseek incluido (y en macOS le quita la cuarentena).
- **GitHub Actions** (`.github/workflows/build.yml`) compila en Windows, macOS (Apple Silicon) y Linux (Ubuntu 22.04),
  prueba cada ejecutable con `--selftest` y publica los tres paquetes juntos en la release `v<APP_VERSION>`.

## Arranque y cierre

- Una sola instancia: si `http://127.0.0.1:<puerto>/api/info` responde, el nuevo proceso solo abre la ventana.
- Ventana: la aplicación instalada (acceso directo con `--app-id` en el menú Inicio) o Chrome/Edge con `--app`.
- Sin consola: con `pythonw`/SoulDJ.exe la salida va a `app/logs/souldj.log`; con `python.exe` la consola se oculta.
- Cierre: cada ventana envía `/api/ping?id=…` cada 5 s y `/api/adios` al cerrarse (`sendBeacon`); cualquier petición
  cuenta como actividad. Sin ventanas abiertas, sin peticiones en curso (p. ej. leyendo un PDF) y tras 10 s sin
  actividad desde un adiós (o 3 min sin nada), SoulDJ guarda el estado, para Sockseek y termina.
