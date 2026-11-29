# Technical documentation

[Español](../ARQUITECTURA.md) · **English**

> Identifiers, config keys and file names are in Spanish, as in the code.

## Overview

```
┌──────────────── Browser (http://127.0.0.1:8765) ──────────────────┐
│ app/index.html: single-file UI (HTML + CSS + JS)                   │
│ app/static/i18n.js: English translation                            │
│  Track sources · Downloads · Player · Playlist bookmarklet         │
└───────────────▲───────────────────────────────┬────────────────────┘
                │ JSON (fetch, polling 1.5–4 s)  │ /audio/<id> (Range)
┌───────────────┴───────────────────────────────▼────────────────────┐
│ app/app.py: local HTTP server (standard library only)               │
│  · job queue (searches) + download batches                           │
│  · version classification and grouping                               │
│  · renaming, folders, persistent state, report                       │
│  · BPM/key analysis thread (librosa) + tags (mutagen)                │
│  · import (text/CSV/PDF, Spotify API) · AI (Claude Code)             │
└───────┬───────────────────────────┬──────────────────────┬─────────┘
        │ subprocess                │ subprocess           │ files
  sockseek (Soulseek)         claude -p (Claude Code)   listas/, peticiones/,
                                                        app/estado/, downloads
```

- **No dependencies for the core:** `app.py` only uses Python's standard library. `librosa`, `mutagen`, `soundfile`
  and `pypdf` are optional and loaded on demand.
- **Local only:** the server listens on `127.0.0.1` (`puerto_web`, 8765 by default).

## Sockseek integration

All Soulseek communication goes through `run_sockseek(args, rol)`, which adds `--listen-port <puerto_soulseek>` and
`--no-progress`, runs without a window (`CREATE_NO_WINDOW`) and saves the full output to `app/logs/` (errors link
their log: `GET /log/<file>`). Each role uses a different account, since Soulseek doesn't allow two sessions with the
same one: `descarga` → your account (base port); `busqueda` → `<user>_busca` (+1); `cola` → `<user>_cola` (+2); `manual` → `<user>_manual` (+3, manual searches in their own thread), with
your same password via `--user/--pass` (masked in the log). If a helper account can't log in, that role falls back
to your account, serialized with `SESSION_LOCK`.

| Operation | Call |
| --- | --- |
| Search a track | `sockseek "artist=…, title=…" -s --print json-all --format mp3,flac,wav,aiff --min-bitrate 320 --search-timeout 8000` |
| Free search | `sockseek "<text>" -s --print json-all …` |
| Download a batch | `sockseek <list.txt> --input-type list -o <tmp> --no-skip-existing --no-write-index --concurrent-jobs N` (each line is a `slsk://user/path` link) |
| Test the account | `sockseek "title=test" -s --print json --search-timeout 1500` |

- **One session at a time:** Soulseek kicks the previous session if the same account logs in twice. So searches run
  sequentially and downloads are grouped in batches of N, which a single session downloads in parallel.
- **Reading results:** `parse_results()` finds the first JSON block in the output (`extract_json`) and flattens it
  without depending on the exact format of each Sockseek version. It uses `filename`, `username`, `bitrate`, `size`
  and `length`, or the `slsk://` link when present; otherwise it builds `slsk://<user>/<path with />`.
- **Errors:** `explain_error()` translates Sockseek messages ("Too many files", "File not shared",
  "Failed to establish", "stale"…).

## Version classification

`classify(file_name, list_title)` assigns a category by trying regular expressions from most to least specific, after
removing the title itself from the name, so that "La Plena (W Sound 05)" or "Live" in the title don't mislead it:

`acapella → instrumental → sped → mashup → djpool (intro/outro/clean/transition…) → live → bootleg → vip → remix
(remix/rework/refix/flip/relapse) → dub → radio → edit → extended → original → plain (untagged)`

- **Automatic download** (`best_original`): considers `extended (0) → original (1) → plain (2) → radio (3)`. Ties are
  broken by preferred format, bitrate, artist match and Sockseek's order.
- **Requested version:** if the list title contains a version (`requested_version`, e.g. "(FISHER Rework)"), only
  results whose name includes the distinctive words ("fisher") qualify.
- **Title filter** (`title_matches`): at least 70% of the base title's words must appear in the file name.
- **Grouping** (`version_key`): `category | remixer`. The remixer is the word before Remix/Rework/Edit…, skipping
  generic words and title words. "Original" and "untagged" are grouped together. The UI shows one group per key, and
  group download (`queue_group`) tries up to 6 copies of that version.

## File names

`final_name()`:

- List + original or untagged → `Artist - Title.ext`.
- List + another version → `Artist - Title (Ext Mix | Radio Edit | <Remixer> Remix | …).ext`.
- Free search → the downloaded file's original name.
- `safe_filename()` replaces characters invalid on Windows. If the name exists, " (2)", " (3)"… is appended.

Destination (`out_dir`): `carpeta_descargas[/<track folder or list>][/<year>]`, depending on `carpeta_por_lista` and
`subcarpetas_por_ano`. The track's folder (`Folder` column in the CSV) takes precedence over the list name.

## Concurrency

| Thread | Role |
| --- | --- |
| HTTP (`ThreadingHTTPServer`) | Serves the UI |
| `worker()` | Searches: consumes `PRIORITY` (manual searches) and `JOBS` and puts chosen tracks in `PENDING` |
| `downloader()` | Downloads in parallel: as soon as `PENDING` has something it runs `run_batch()` with up to N tracks (with a single account it groups as before) |
| `waiter()` | With the `_cola` account, waits for a turn on `WAITING` tracks without slowing the rest |
| `monitor_progress()` | During a batch, measures the size of the `.incomplete` files every second and computes percentage and speed (moving average) |
| `analysis_worker()` | Consumes `ANALYSIS_Q`: analyzes and tags each downloaded track |
| `ia_generar()` | One thread per request running `claude -p` |

Manual picks are inserted at the front of `PENDING`, so they go out in the next batch.

### Retries and waiting in a queue

- Each failure puts the user in `BAD_USERS` (moved to the end of the preference, not excluded) and adds **all** that
  user's copies of the track to `tried`/`tried_group`. The 6-attempt limits (`intentos`, `intentos_grupo`) count real
  downloads.
- If the failure means the user is busy (`is_queue_error`: *Too many files*, queue, *stale*, *timed out*), the result
  gets `cola=True`. When no sources are left, `start_waiting()` sets the track to **esperando cola** (waiting in queue)
  with the best of those copies and adds it to `WAITING`.
- `waiter()` runs the `WAITING` tracks whose `proximo` time has passed with `--max-stale-time 600000 --max-retries 3`
  from the `_cola` account; if still queued it tries again after 30 s. Without that account `downloader()` does it
  when idle, every 5 min, and a thread cuts the wait as soon as a new download arrives (`PENDING`); the track goes back
  to waiting in 60 s without counting the attempt. **Stop** clears `WAITING` and kills all three processes.

## Release year

`ensure_year()` runs when processing each track without a year (before searching and downloading): `lookup_year()`
queries the iTunes Search API (no key; US and Spain) and, with no matches, MusicBrainz (max 1 request/s, with its own
`User-Agent`). `_matches()` requires the artist to match and at least 75% of the title's words without parentheses;
the earliest year wins. The result goes to `year` + `year_auto`, cached per session. After downloading, if still
missing, `year_from_file()` reads it from the tags; `write_tags(year=…)` writes it if the file has none (TDRC, DATE or
©day).

## Audio analysis

`analyze_audio(path)` loads up to 90 s from the middle of the track at 22,050 Hz mono.

- **BPM:** `librosa.feature.tempo` on the onset envelope (median), refined with a linear regression of `beat_track`
  beat times if it differs by less than 6%. Then folded into `[bpm_min, bpm_max]` (85–175 by default) by doubling or
  halving.
- **Key:** CQT chromagram of the harmonic part (`effects.harmonic`), correlated with the Krumhansl-Schmuckler profiles
  for all 24 keys. Returned in musical notation (`Am`) and Camelot (`8A`).
- **Tags** (`write_tags`):

  | Format | BPM | Key | Stars | Comment |
  | --- | --- | --- | --- | --- |
  | MP3 / WAV / AIFF (ID3) | TBPM | TKEY | POPM "Windows Media Player 9 Series" (1/64/128/196/255) | COMM |
  | FLAC / OGG / Opus (Vorbis) | BPM | INITIALKEY | RATING (0–100) | COMMENT |
  | M4A | tmpo | ----:com.apple.iTunes:initialkey | ----:com.apple.iTunes:RATING | ©cmt |

  The key is written in Camelot or musical notation depending on `formato_tono`.

## Playlist bookmarklet

The **📥 SoulDJ** button is a bookmarklet (its code is `BM_CODE` in `index.html`). When clicked on a supported page:

1. It opens an `about:blank` window in the same click, so the browser doesn't block it, and shows progress.
2. It detects the service from the domain and applies its reader:

   | Service | Rows | Title | Artist |
   | --- | --- | --- | --- |
   | Spotify | `[data-testid=tracklist-row]` | `[data-testid=internal-track-link]` | `a[href*="/artist/"]` |
   | Amazon Music | `[data-testid=TrackItem_Title]` → `HorizontalItem` | `aria-label` | first remaining line |
   | Deezer | `[data-testid=title]` → container with `artist`+`duration` | without the leading number | `[data-testid=artist]` |
   | YouTube Music | `ytmusic-responsive-list-item-renderer` | `.title` (strips "Official Video", "\| album"…) | 1st secondary column |
   | Apple Music | `[data-testid=track-list-item]` | `track-title` | `track-title-by-line` |
   | SoundCloud | `.trackList__item` | `.trackItem__trackTitle` (splits "Artist - Title") | `.trackItem__username` |
   | Tidal | `[data-test=tracklist-row]` | `table-cell-title` | `track-row-artist` |
   | Beatport | `a[href*="/track/"]` | text + `MixName` in parentheses (except Original/Extended Mix) | `a[href*="/artist/"]` |
   | Billboard | `.o-chart-results-list-row-container` | `h3` | sibling `span` (+ year on `year-end` charts) |

3. It scrolls every scrollable container until the track count stops growing, since lists load as you scroll.
4. It navigates to `http://127.0.0.1:<port>/#importar=<JSON>` (`{src, name, rows:[[artist, title, year?]]}`). The app
   reads the fragment, normalizes artists ("X & Y", "X x Y", "feat."), removes "[Explicit]" and fills **Paste list**.

Being a top-level navigation to `127.0.0.1`, it isn't affected by CORS or mixed content.

## PDF import

`parse_pdf()` (pypdf) walks the text items of every page with their font and size. In Traktor/Rekordbox guides it
detects each playlist by its bold title followed by "PLAYLIST n / N PISTAS", and each row as: bold number · regular
texts · bold BPM (or —) · duration. When there are two text sizes, the smaller one is the artist; otherwise the line is
split on " - ". `clean_entry()` strips BPM, Camelot keys, track numbers, websites, kbps and file-name leftovers;
`smart_title()` capitalizes all-lowercase text. Other PDFs fall back to "Artist - Title" lines. `pdf_create_lists()`
writes one CSV per playlist with the `Folder` column.

## Folder and file player

`/api/pl_abrir` (📂 button: pick a track and its folder's audio files are loaded, starting with it), `/api/pl_carpeta` and `/api/pl_archivo` open a native picker (`pick_folder`/`pick_file`: AppleScript on macOS,
`zenity`/`kdialog` on Linux, tkinter on Windows), store the paths in `EXT_FILES` and return ids `x0, x1…`, served by
`/audio/x<n>` with `Range` support. The UI switches to "external" mode and ⏮/⏭ walk that list.

## Languages

The UI is written in Spanish. `static/i18n.js` translates it to English in the browser: a dictionary of exact texts
and a list of regex patterns for texts with data, applied with a `MutationObserver` to every text node and to the
`placeholder`/`title` attributes that appear (including server messages and `confirm` dialogs). Results are cached.
The language is stored in `localStorage` (`souldj_lang`) and can be forced with `?lang=en`. Adding a language only
needs another dictionary.

## Persistence

| File | Contents |
| --- | --- |
| `app/config.json` | Settings (see the next table) |
| `app/estado/<list>.json` | State of each track: results, chosen version, path, BPM/key, stars, hidden, interrupted |
| `app/estado/_busqueda_libre.json` | Free searches |
| `app/logs/*.txt` | Output of every Sockseek and Claude call, and exceptions |
| `informe_<list>.csv` | Per-list summary (`;`) |
| `sockseek.conf` | Soulseek account (`username`, `password` and Sockseek options) |

State is written atomically (`.tmp` + `os.replace`), one file per list. On startup, `restore_session()` reloads every
open list (`listas_abiertas`) and marks as *interrupted* whatever was queued, downloading or waiting in a queue.

### `config.json`

| Key | Default | Description |
| --- | --- | --- |
| `sockseek` | `<folder>/sockseek(.exe)` | Executable path |
| `carpeta_descargas` | `~/Music/SoulDJ` (packaged) | Download folder |
| `carpeta_por_lista`, `subcarpetas_por_ano` | `false` | Folder layout |
| `puerto_soulseek` | 50001 | Sockseek listen port (downloads); searches +1, queue waiting +2, manual searches +3 |
| `puerto_web` | 8765 | UI port |
| `bitrate_minimo` | 320 | Minimum kbps (lossless formats always qualify) |
| `formatos`, `formato_preferido` | mp3/flac/wav/aiff, mp3 | Accepted and preferred formats |
| `tiempo_busqueda_ms` | 8000 | Duration of each search |
| `descargas_simultaneas` | 3 | Batch size (1–10) |
| `analizar_bpm_tono`, `formato_tono`, `bpm_min`, `bpm_max` | true, camelot, 85, 175 | Analysis |
| `spotify_id`, `spotify_secret` | empty | API import (optional) |
| `extra_args` | `[]` | Extra Sockseek arguments |
| `listas_abiertas`, `ultima_lista` | `[]` | Lists in Downloads |
| `claude_exe` | empty | Manual Claude Code path |
| `ventana_app` | true | Open as an app window |
| `ultima_carpeta_pl` | empty | Last folder used in the player |

## Local HTTP API

Every route returns JSON. `POST` routes take JSON.

| Method | Route | Description |
| --- | --- | --- |
| GET | `/` | UI |
| GET | `/audio/<id>`, `/audio/x<n>` | Downloaded file or file picked in the player (with `Range`) |
| GET | `/api/estado` | Full state: tracks, free searches, queue, speed, settings, analysis |
| GET | `/api/listas` | CSVs available in `listas/` |
| GET | `/api/peticiones` | AI requests and their status |
| GET | `/api/cuenta` | Is there a Soulseek account? Returns the username |
| GET | `/api/ia_estado` | Claude Code, session and skill |
| POST | `/api/cargar` | `{lista}` adds a CSV to Downloads |
| POST | `/api/quitar_lista` | Removes a list from Downloads |
| POST | `/api/ejecutar` | `{modo: auto\|buscar, ids?}` queues tracks |
| POST | `/api/elegir` | `{id, idx}` downloads a specific copy (priority) |
| POST | `/api/elegir_grupo` | `{id, vkey}` downloads the best copy of a version (priority) |
| POST | `/api/reintentar` | `{id, artist?, title?}` repeats a track's search |
| POST | `/api/reintentar_fallidas` | Queues the failed ones again |
| POST | `/api/continuar`, `/api/descartar_continuar` | Resume or discard interrupted work |
| POST | `/api/parar` | Empties the queue and stops Sockseek |
| POST | `/api/limpiar_completados`, `/api/mostrar_ocultos` | Hide or show downloaded tracks |
| POST | `/api/buscar_libre`, `/api/borrar_libre` | Manual search |
| POST | `/api/buscar_manual` | `{id, texto}` manual search for one track; results are added to its versions with `manual=True` and a "manual\|…" `vkey` |
| POST | `/api/valorar` | `{id, estrellas}` saves the rating in the app and the file |
| POST | `/api/analizar` | Queues BPM/key analysis |
| POST | `/api/config` | Changes folder, subfolders, bitrate, simultaneous downloads, Spotify keys, Claude path |
| POST | `/api/examinar` | Native folder picker |
| POST | `/api/abrir` | `{que: descargas\|logs\|listas\|peticiones}` opens the folder in the file manager |
| POST | `/api/importar_texto` | `{texto, nombre}` text or CSV → list |
| POST | `/api/importar_spotify` | `{url, nombre}` playlist or album through the Spotify API |
| POST | `/api/pdf_analizar`, `/api/pdf_crear` | Read a playlist PDF and create its lists |
| POST | `/api/pl_abrir`, `/api/pl_carpeta`, `/api/pl_archivo` | Pick music from your computer for the player |
| POST | `/api/ver_lista` | `{archivo}` list preview |
| POST | `/api/peticion`, `/api/borrar_peticion` | Create (validated) or delete an AI request |
| POST | `/api/ia_instalar_skill` | Copies the skill to `~/.claude/skills` |
| POST | `/api/ia_generar` | `{fichero}` runs Claude Code on a request |
| POST | `/api/ia_login` | Opens `claude auth login` in a console |
| POST | `/api/cuenta`, `/api/cuenta_probar` | Save the Soulseek account or test the connection |
| GET/POST | `/api/info`, `/api/ping`, `/api/adios`, `/api/salir` | Version and credits; window heartbeat and close; quit |

## List format (CSV)

Header: `Year,Artist,Title,Genre`. `Artista/Título/Tema/Año/Género` are also accepted, plus `Folder`/`Carpeta` (a path
with `/`, e.g. `A-OLDies/Reco 2005`) to save each track in that folder. Optional `SearchArtist` and `SearchTitle`
columns force the search terms. UTF-8 (with or without BOM), `,` or `;` separator.

Default search terms (`search_terms`): first artist and title without parentheses, plus the remixer's words when the
list asks for a specific version.

## Executables and installers

- **SoulDJ** is built with PyInstaller (`--windowed --onedir`). With `sys.frozen`, on Windows `app.py` uses the
  executable's folder as `BASE_DIR` and stores data in `BASE_DIR\app` (same layout as the source version); on
  macOS/Linux it uses `~/SoulDJ`. `index.html`, `static/` and the skill are read from `sys._MEIPASS`. `--selftest`
  loads everything, analyzes a synthetic WAV and writes `selftest.json` (exit code 0/1); the automatic build uses it.
- **SoulDJ-Setup.exe** is made with Inno Setup (`packaging/souldj.iss`): per-user install (`PrivilegesRequired=lowest`)
  in `%LOCALAPPDATA%\Programs\SoulDJ`, bundles `sockseek.exe`, shortcuts, the `souldj://` protocol, an optional task
  copying the skill to `~/.claude/skills` and another installing Claude Code.
- **macOS / Linux**: the same packaged SoulDJ (`.app` inside a `.dmg`; a folder inside a `.tar.gz` with `instalar.sh`
  and `souldj.desktop`, which also registers `souldj://`). At startup, `ensure_sockseek()` copies the bundled Sockseek
  to `~/SoulDJ` (removing the quarantine flag on macOS).
- **GitHub Actions** (`.github/workflows/build.yml`) builds on Windows, macOS (Apple Silicon) and Linux (Ubuntu 22.04),
  tests each executable with `--selftest` and publishes the three packages together in the `v<APP_VERSION>` release.

## Startup and shutdown

- Single instance: if `http://127.0.0.1:<port>/api/info` answers, the new process just opens the window.
- Window: the installed app (Start menu shortcut with `--app-id`, Windows) or Chrome/Edge/Brave with `--app`.
- No console: with `pythonw`/the packaged app, output goes to `app/logs/souldj.log`; with `python.exe` the console is
  hidden.
- Shutdown: each window sends `/api/ping?id=…` every 5 s and `/api/adios` when closing (`sendBeacon`); any request
  counts as activity. With no windows open, no requests in progress (e.g. reading a PDF) and 10 s of inactivity after
  a goodbye (or 3 min with nothing at all), SoulDJ saves its state, stops Sockseek and exits.
