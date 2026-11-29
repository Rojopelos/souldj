# User guide

[Español](../USO.md) · **English**

Open SoulDJ from the Start menu or desktop (Windows), Applications (macOS) or the applications menu (Linux). SoulDJ
runs without a console and opens its interface in a maximized app window (Chrome, Edge or Brave in `--app` mode, with
no tabs or address bar). Without any of them it opens in your regular browser; you can also go to
`http://127.0.0.1:8765`.

**Language.** The 🇪🇸 / 🇬🇧 flags in the header switches the interface between English and Spanish (remembered).
The first time, it follows your system language.

**Quitting.** Close the window with the X: SoulDJ saves its state, stops downloads and quits a few seconds later (if
downloads are running, the window asks for confirmation). Anything queued can be resumed next time. If you open SoulDJ
while it's already running, it just brings up its window. To use a regular tab instead, set `"ventana_app": false` in
`app/config.json`.

**Install as an app.** In Chrome's menu, *Cast, save and share → Install page as app*. SoulDJ gets its own icon, a
window without an address bar and a Start menu entry. From then on, starting SoulDJ opens the installed app. If you
open it while SoulDJ is closed, the app starts it (the first time Chrome asks whether to allow opening SoulDJ: tick
"Always allow").

## First run: Soulseek account

If no account is configured, the **🔑 Your Soulseek account** screen appears:

- Type your username and password, or click **🎲 Generate username and password** to create a new account just for
  SoulDJ. Soulseek creates the account automatically the first time someone logs in with a username that doesn't exist.
- **Test connection** checks that Soulseek accepts the credentials.
- **Save** writes them to `sockseek.conf`.

You can change it any time with the **👤** button in the header.

## Track sources

### 🤖 AI · Hit list

At the top is the **AI status** box: it checks whether Claude Code is installed, whether you're signed in and whether
the skill is installed, and includes the manual setup steps. You can't generate until all three checks are green.
More in [AI.md](AI.md).

1. Fill in the style, first and last year (between 1950 and the current year; the first can't be after the last),
   tracks per year (1–100, up to 1000 tracks per request) and up to 3 examples. The **notes for Claude** come
   pre-filled with the default criterion (each year's official top charts and hit lists for the style); change them
   if you want something else.
2. Click **✨ Generate list**. Below, the log shows the process: request created, *Generating list with Claude……* with
   the elapsed time and what Claude is doing right now (what it searches, which page it reads…).
3. When it finishes you get *✔ List generated* with the track count and estimated cost, and the green
   **➕ Add to Downloads** button becomes active, taking the list straight to Downloads.

**Previously generated lists** keeps the earlier ones, with **➕ Add to Downloads**, **✨ Generate** for unfinished ones
and 🗑 to delete them. If you close the window while generating, the log resumes when you come back.

### 🎧 Playlist (browser bookmarklet)

> **Only works in Google Chrome**, in a normal window with the bookmarks bar. The SoulDJ app window doesn't have one:
> click **🌐 Open SoulDJ in Chrome** on this tab (or type `http://127.0.0.1:8765` in Chrome). If you don't have Chrome, the
> tab tells you and links to its download.

1. Drag the **📥 SoulDJ** button to Chrome's bookmarks bar. If you don't see the bar, press `Ctrl+Shift+B`.
2. Open a playlist or album on **Spotify, Amazon Music, Deezer, YouTube Music, Apple Music, SoundCloud, Tidal, Beatport,
   Billboard or 1001Tracklists** (set tracklists, an artist's tracks and charts: if the list has several pages the bookmarklet reads them all, and importing another page with the same list name adds its tracks to the ones already there) (including Billboard's year-end charts, which keep each track's year) and wait for it to load.
3. Click the bookmark. It scrolls the page, counts the tracks and opens SoulDJ with the list already filled in
   **Paste list**, named after the playlist. Review it and click **Create list**.

No API or premium account needed, and it also works with the lists the platforms generate (Top 50, radios…). It works
as long as each service keeps its current page structure; if a service changes its site, the bookmarklet may stop
finding tracks there until it's updated.

Under "Advanced" you can still import through the Spotify API, which needs a developer key.

### 🔎 Manual search

Type `Artist - Title` and click Search. You'll see the versions found and can download the one you want. In this mode
the file keeps its **original name**.

### 📋 Paste list / CSV

Paste one track per line (`Artist - Title`; numbers like "1." or "02 -" are removed automatically) or load a CSV. The
usual columns are recognized: `Artist`/`Artista`, `Title`/`Track Name`/`Título` and `Year`/`Release Date`. A
`Folder`/`Carpeta` column (a path with `/`) saves each track in that folder.

### 📄 Import playlist PDF

On the same screen, **Import playlist PDF** recovers playlists from a PDF: guides exported from Traktor or Rekordbox
(each playlist with a "PLAYLIST n / N PISTAS" header and numbered rows with BPM and duration) or any PDF with
"Artist - Title" lines.

1. Choose the PDF. SoulDJ reads it (a 600-page PDF takes about 10 s) and shows each playlist with its track count.
2. Tick the ones you want (there's a filter and "Select all / None") and click **Create lists**.
3. One CSV per playlist is created in `listas/` (`A-OLDies - Reco 2005.csv`) with the `Folder` column, and if
   **Also add to Downloads** is ticked, they go straight to Downloads with "Folder named after the list" enabled. Each
   track downloads into `Downloads/A-OLDies/Reco 2005/` (and by year inside, if ticked; the year comes from the
   playlist name).

Entries are cleaned up for better searches: BPM (`(125)`, `100 bpm`), Camelot keys (`- 11B - 116`), track numbers,
websites and pool tags (`[quality-dance-music.com]`, `(www…)`), `(320 kbps)` and file-name leftovers are removed;
all-lowercase text becomes Title Case. The version you had (e.g. `(Funkymix)`) is kept, so SoulDJ looks for exactly
that version.

## Downloads

### Top panel

- **List**: pick a CSV from `listas/` and click **➕ Add to Downloads**. The list is added to the ones already there
  (it doesn't replace them) and its pending tracks are ticked. The same happens with lists coming from the
  bookmarklet, the AI or "Paste list". With more than one list, an **All lists / <list>** filter appears, each track
  shows its list (📂) and is saved in *its* list's folder. The view always shows all lists and, when you add one, the table jumps to its first
  row. Lists you had open come back when you reopen SoulDJ.
- **📁 Lists folder** opens the folder where the CSVs are stored.
- **Download folder**: type it or pick it with **Browse…**. Below, **📁 Open downloads** opens it in your file manager
  and shows the path where each track will be saved.
- **Folder named after the list** and **Subfolders by year**: with both ticked, the layout is
  `Downloads/<list>/<year>/`.
- **Min. bitrate**: 320 by default. Lossless formats (FLAC, WAV, AIFF) are always accepted.
- **Simultaneous**: how many tracks download at once (1–5).

### Player

To the right of the panel: a display with artist, title, version, BPM, key and format; ⏮ ▶/❚❚ ⏭; position and volume
bars. Each downloaded version has its own ▶ and a ✏️ to rename the file in the Versions column (when a track has several, its status says **N versions downloaded** and you can play them all). Previous and next follow the table's order and filters, and the space
bar pauses.

- **📂** (next to ⏭) opens music from your computer: pick a track in any folder (also outside SoulDJ), it plays, and ⏮
  and ⏭ go through the rest of the audio files in that folder and its subfolders, alphabetically.

The browser plays MP3, FLAC, WAV, M4A and OGG; usually not AIFF.

### Buttons

| Button | Action |
| --- | --- |
| ⬇ Download originals | Searches and downloads the best original version of the ticked tracks (all of them if none is ticked). Its color shows the state: **blue** when there are new tracks to download, **yellow** ("Downloading…", with a spinner) while the current ones download, and **green** ("✔ All done") when nothing is left. |
| 🔎 Only search versions | Searches without downloading, so you can review first. |
| ↻ Retry failed | Tries again the ones that failed or weren't found. |
| 🧹 Clear completed | Hides downloaded tracks from the table (doesn't delete files). |
| 👁 Show full list | Shows again what you hid with Clear completed (only appears when something is hidden). |
| ■ Stop | Empties the queue and stops searches and downloads (on the right). |
| ✕ Remove list | Removes the filtered list from Downloads without deleting files (on the right, below Stop). |

Below the buttons, the **progress bar** shows downloaded tracks in green, in-progress ones in blue and those with no
original or an error in red, with the figures and percentage underneath. BPM and key are analyzed automatically after
each download.

### When a source fails

Each track is tried with up to 6 different sources. If a user rejects the download (queue full, offline, file no longer
shared…), all of that user's copies of the track are skipped and another user is tried.

**🔎 Search manually.** In each track's Versions column, next to ↻, there's a blue button that opens a small search with the original text (`Artist - Title`) ready to edit: remove what's extra,
like "(Remix)", or try another name. Results are added to that same track's versions, tagged **manual** and listed
first; when downloaded they're saved in its folder with its name, like any other version.

**Last resort: waiting in the queue.** If every remaining source only failed because the user was busy (full queue,
stalled transfer), the track switches to **waiting in queue**: SoulDJ queues up with the best of those users using the
**waiting account** (see below) and stays there, retrying on its own, while it keeps searching and downloading
everything else. Better late than never. **■ Stop** cancels the wait.

**See what happened.** Errors carry a **view log** link that opens Sockseek's output in a small window. Hover over the
red text to see what it means (e.g. *code 1* = Sockseek finished without success: usually nobody shares that song
under that name; try a manual search).

### Searching while downloading: the helper accounts

Soulseek doesn't allow two sessions with the same account, so besides yours SoulDJ uses three accounts with your same
password, which Soulseek creates automatically the first time:

| Account | Used for |
| --- | --- |
| `youruser` | Downloads |
| `youruser_busca` | Searches: as soon as a track is found it starts downloading and the next search begins |
| `youruser_manual` | Your manual searches (🔎): they start straight away, without cutting anything |
| `youruser_cola` | Waiting for a turn with users whose queue is full, without slowing the rest |

You'll see them in the account window (👤). If one can't log in (for example because someone else owns that name),
SoulDJ tells you and falls back to your account, taking turns, as before.

### Original version and file names

- Automatic preference: **Extended → Original → untagged → Radio Edit**. If the list asks for a specific remix, that
  one is searched.
- Original or untagged: saved as `Artist - Title.mp3`.
- Any other version gets the version at the end: `Artist - Title (Ext Mix).mp3`, `(Mambo Remix)`, `(Radio Edit)`…

### Versions of each track

The **▸ N versions (M alt.)** button expands only the versions that are actually different. For each one you see how
many sources share it, the highest bitrate and **Download**. Clicking it moves that version to **the front of the
queue**; the row shows *queued* and then *downloading* with its progress, and if a source fails another copy of the
same version is tried.

### Year

If a track arrives without a year (e.g. from a Spotify playlist), SoulDJ looks it up before downloading: first on
iTunes and, if not found, on MusicBrainz, keeping the earliest release year that matches artist and title. That way
the year subfolder is right. After the download, if it's still missing, it's taken from the file's tags. The year is
saved in the app and in the file's tags (if it had none), and it's shown in italics in the table.

### BPM · Key · Rating columns

- After each download the track is analyzed: BPM (85–175 range), key in Camelot and musical notation, and real kbps.
  Everything is written to the file's tags (TBPM, TKEY and a comment).
- **Stars** are saved in the app and in the file (POPM in MP3; RATING in FLAC/OGG; iTunes RATING in M4A).

### Resume where you left off

Everything is saved automatically: settings, loaded lists, results, searches and view. If you close in the middle of a
job, **▶ Resume where I left off** appears when you come back.

## 📱 SoulDJ on your phone

To see how downloads are going and control them from your phone (on the **same Wi-Fi** as the computer):

1. Click **📱 Mobile** (top right) and tick **Allow access from the phone**.
2. Scan the QR code with the phone's camera and tap the link. If you like, add it to the Home screen
   (browser menu → "Add to Home screen") and you'll have it like an app.
3. You'll see the speed, how many tracks are downloaded, in progress, pending and with errors, what's downloading with
   its percentage, the errors (with ↻ to retry each one) and your lists. Buttons: **Download pending**, **Retry failed**,
   **Stop** and **Resume**. At the bottom, **Open the full app** opens the whole interface.

- The QR code is the key: without it nobody gets in. **Change code** invalidates the previous one.
- The first time, Windows may ask for network permission: choose **private networks** → **Allow**.
- While it's on, SoulDJ keeps running even if you close its window; turn it off so it closes when you exit.
- Away from home: install [Tailscale](https://tailscale.com/) (free) on the computer and the phone and use the
  computer's Tailscale address with port 8766.

## Report

Each list produces `informe_<list>.csv` (`;`-separated) with the status, final file and downloaded version of each
track.
