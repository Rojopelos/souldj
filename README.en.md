# SoulDJ

[Español](README.md) · **English** · 🌐 **[Project website](https://rojopelos.github.io/souldj/)**

**Soulseek downloads built for DJs.** SoulDJ is a local app for Windows, macOS and Linux that opens in your browser
and turns a list of tracks, whether a Spotify playlist, an AI-generated hit list or a CSV, into a clean music folder
ready for Rekordbox. To do that it:

- searches each track on Soulseek and **groups the versions** it finds (Extended, Original, Radio Edit, remixes…);
- **downloads the original version by itself**, at 320 kbps minimum, and lets you pick other versions in one click;
- **renames** every file as `Artist - Title` (plus the version when it isn't the original) and saves it flat, or by
  list and year if you prefer;
- **analyzes BPM and key** (Camelot) and writes them to the tags, together with the star rating you give.

Under the hood it uses [Sockseek](https://github.com/fiso64/sockseek) as its Soulseek engine. To build hit lists it
uses [Claude Code](https://code.claude.com) with the bundled skill.

> Unofficial app, not affiliated with Soulseek, Spotify, Amazon, Deezer, Apple, Google, SoundCloud, Tidal, Beatport, Billboard or Anthropic.

---

## Installation

| System | Download |
| --- | --- |
| **Windows 10/11** | **[SoulDJ-Setup.exe](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-Setup.exe)** — installer, no admin rights needed |
| **macOS (Apple Silicon: M1, M2, M3…)** | **[SoulDJ-macOS-AppleSilicon.dmg](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-macOS-AppleSilicon.dmg)** — drag it to Applications; the first time: System Settings → Privacy & Security → Open Anyway |
| **macOS (Intel: i5, i7, i9…)** | **[SoulDJ-macOS-Intel.dmg](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-macOS-Intel.dmg)** — same as above; macOS 12 Monterey or later |
| | 🍏 **First time on a Mac? [Step-by-step Mac guide](https://rojopelos.github.io/souldj/mac.html)**: which Mac you have, Chrome, opening the app and your first playlist |
| **Linux x64** | **[SoulDJ-Linux-x64.tar.gz](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-Linux-x64.tar.gz)** — extract and run `./SoulDJ` |

No Python needed: SoulDJ already bundles Sockseek and the BPM/key analysis. The first time it asks for your Soulseek
account (or generates a new one). The interface is available in **English and Spanish** (🇪🇸 / 🇬🇧 flags in the header).

If Windows shows SmartScreen ("Windows protected your PC"), click *More info → Run anyway*: the installer isn't signed
with a paid certificate.

Detailed guide, updating and running from source: **[docs/en/INSTALLATION.md](docs/en/INSTALLATION.md)**.

## Screenshots

![Downloads: list with progress, BPM and key, rating and player](docs/img/en/descargas.png)

| | |
| --- | --- |
| ![Grouped versions of each track](docs/img/en/versiones.png) | ![Build hit lists with AI](docs/img/en/ia.png) |
| **Grouped versions**: only the distinct ones, with sources, quality and one-click download | **AI**: style, years and examples; Claude Code researches and builds the list |
| ![Import playlists with a bookmarklet](docs/img/en/playlist.png) | ![Manual search](docs/img/en/manual.png) |
| **Playlists** from 10 services with a bookmarklet, no API | **Manual search** for single tracks |
| ![App information](docs/img/en/info.png) | ![Donations](docs/img/en/donar.png) |
| **Information**: version, author and contact | **Support the project** with a coffee |


## What you can do

| Screen | What it does |
| --- | --- |
| **Track sources → 🤖 AI** | You give a style, years, tracks per year and examples; Claude researches the hits and builds the list. |
| **Track sources → 🎧 Playlist** | A browser bookmarklet reads the playlist open in **Spotify, Amazon Music, Deezer, YouTube Music, Apple Music, SoundCloud, Tidal, Beatport, Billboard or 1001Tracklists**, with no API or premium account. |
| **Track sources → 🔎 Manual search** | Look up a single track and pick the version. |
| **Track sources → 📋 Paste list / CSV / PDF** | Paste `Artist - Title` text, load a CSV (Exportify, TuneMyMusic, Soundiiz…) or **recover playlists from a PDF** (Traktor/Rekordbox guides), each into its own folder. |
| **Downloads** | Several lists at once, parallel downloads with a progress bar, grouped versions, retries (waiting in a user's queue as a last resort), built-in player (also for any folder or file), BPM, key and stars. |

Full user guide: **[docs/en/USAGE.md](docs/en/USAGE.md)**.

## Documentation

- [docs/en/INSTALLATION.md](docs/en/INSTALLATION.md): requirements, installers, updating, uninstalling and running from source.
- [docs/en/USAGE.md](docs/en/USAGE.md): every screen and option.
- [docs/en/AI.md](docs/en/AI.md): how list generation works with Claude Code and the `souldj-listas` skill.
- [docs/en/ARCHITECTURE.md](docs/en/ARCHITECTURE.md): technical documentation (components, flow, HTTP API, files, algorithms).

## Repository layout

```
app/            App (Python server + single-file web UI, icons, manifest, translations)
skill/          Claude Code skill "souldj-listas" (AI list generation)
packaging/      Windows installer (Inno Setup), Linux launcher and release notes
.github/        Automatic builds for Windows, macOS and Linux (GitHub Actions)
ejemplos/       Sample lists (top 20 Latin and electronic 2022-2026)
docs/           Documentation (Spanish) and screenshots; docs/en: English
```

## Responsible use

SoulDJ is a tool to organize your music. Soulseek is a P2P network where users share their own files. Only download
music you have the right to get and respect your country's laws and the artists: if you like a track, buy it or
stream it on the official platforms.

## Author, contact and donations

**SoulDJ 1.4.0** · made by **Just a DJ**.

- Contact: [just.a.dj@gmail.com](mailto:just.a.dj@gmail.com)
- Bugs and ideas: [GitHub issues](https://github.com/Rojopelos/souldj/issues)

SoulDJ is free. If you find it useful, you can support the project (suggested: €10, you choose the amount):
**[☕ Buy Me a Coffee](https://buymeacoffee.com/rojopelos)**. Also from the app, with the **💛 Donate** button. Version and
contact details are under the **ℹ️** button.
