# Installation

[Español](../INSTALACION.md) · **English**

## Requirements

| Component | What for | Required |
| --- | --- | --- |
| Windows 10/11 (64-bit), macOS 12+ on Apple Silicon (M1–M4) or Linux x64 (glibc 2.35+, e.g. Ubuntu 22.04) | Running SoulDJ | Yes |
| Soulseek account | Connecting to the network (created automatically when you log in with a new username) | Yes |
| Google Chrome, Microsoft Edge or Brave | App window and player (other browsers work in a regular tab) | Recommended |
| [Claude Code](https://code.claude.com) with a Claude account (Pro/Max) | Building hit lists with AI | No |

Python, Sockseek and the analysis libraries (librosa, mutagen, pypdf) **are bundled**.

## Downloads

From [Releases](https://github.com/Rojopelos/souldj/releases/latest):

| System | File |
| --- | --- |
| Windows | [SoulDJ-Setup.exe](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-Setup.exe) |
| macOS (Apple Silicon: M1, M2, M3…) | [SoulDJ-macOS-AppleSilicon.dmg](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-macOS-AppleSilicon.dmg) |
| macOS (Intel: i5, i7, i9…) | [SoulDJ-macOS-Intel.dmg](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-macOS-Intel.dmg) |
| Linux x64 | [SoulDJ-Linux-x64.tar.gz](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-Linux-x64.tar.gz) |

Which Mac do I have? Menu 🍎 → **About This Mac**: if it says "Chip Apple M…", use the Apple Silicon one; if it says "Processor … Intel Core", the Intel one. macOS 12 Monterey or later is required. If you download the wrong one, the SoulDJ icon appears crossed out or macOS says it isn't compatible.

## Installing on Windows

1. Run **SoulDJ-Setup.exe**. If SmartScreen appears, click *More info → Run anyway* (the installer isn't signed).
2. Choose the folder (default `%LOCALAPPDATA%\Programs\SoulDJ`, no admin rights needed) and the options:

   | Option | What it does |
   | --- | --- |
   | Desktop shortcut | Creates the **SoulDJ** icon (the Start menu entry is always created). |
   | AI skill "souldj-listas" | Copies it to `%USERPROFILE%\.claude\skills\souldj-listas` so Claude Code can build lists. |
   | Install Claude Code | Runs the official installer (`irm https://claude.ai/install.ps1 \| iex`). Unticked by default. |

3. When it finishes, tick **Open SoulDJ**. The first time it asks for your Soulseek account; the 🎲 button generates a
   new username and password.

> Already running SoulDJ from source in a folder such as `C:\SOULSEEK`? Pick that folder in the installer: SoulDJ.exe
> uses the same layout (`app\config.json`, `app\estado`, `listas`, `peticiones`, `sockseek.conf`) and keeps everything.

## Installing on macOS

> 🍏 **Step-by-step guide with pictures, for anyone not used to the Mac: [rojopelos.github.io/souldj/mac.html](https://rojopelos.github.io/souldj/mac.html)**

1. Open the **.dmg** for your Mac (Apple Silicon or Intel) and drag **SoulDJ** to **Applications**.
2. The first time macOS blocks it, because the app isn't signed by Apple (the .dmg window and the
   **IMPORTANTE.pdf** file inside explain it with pictures):
   1. Open SoulDJ from Applications and, in the warning, click **Done** (not "Move to Trash").
   2. Go to **🍎 menu → System Settings → Privacy & Security**, scroll down to "Security" and click **Open Anyway**.
   3. Confirm with your password and open SoulDJ again (**Open**). It's only needed once.

   On macOS 14 Sonoma or earlier, *right-click SoulDJ → Open → Open* also works. If it still won't open, in Terminal:
   `xattr -dr com.apple.quarantine /Applications/SoulDJ.app`.
3. Your data, account and Sockseek are stored in `~/SoulDJ`.
4. Install the AI skill from the app itself (*Track sources → AI → Install skill*). Claude Code:
   `curl -fsSL https://claude.ai/install.sh | bash`.

## Installing on Linux

```
tar -xzf SoulDJ-Linux-x64.tar.gz
cd SoulDJ
./instalar.sh     # optional: adds SoulDJ to the applications menu
./SoulDJ
```

Data, account and Sockseek are stored in `~/SoulDJ`. The folder picker uses `zenity` or `kdialog` when installed.
Claude Code: `curl -fsSL https://claude.ai/install.sh | bash`.

## Files on disk

On Windows, in the install folder; on macOS and Linux, in `~/SoulDJ` (the program lives elsewhere).

```
<install folder>\
├─ SoulDJ.exe                      The app (no console window)
├─ _internal\                      Bundled Python, libraries, interface and skill
├─ sockseek.exe, sockseek.conf     Soulseek engine and account
├─ app\                            config.json, estado\, logs\, tmp\ (created as you use it)
├─ listas\                         Your CSV lists (two samples included)
├─ peticiones\                     AI requests (JSON)
└─ informe_<list>.csv              Report for each list
```

Downloads go by default to the `Music/SoulDJ` folder in your user profile (change it in *Downloads → Download folder*).

## Updating

- **Windows**: run the new `SoulDJ-Setup.exe`. It installs on top and keeps your settings, lists, account and
  downloads. If SoulDJ is open, the installer closes it.
- **macOS**: replace SoulDJ in Applications with the one from the new `.dmg`.
- **Linux**: extract the new `.tar.gz` over the previous one.

Your data (`~/SoulDJ` on macOS/Linux) is untouched.

## Uninstalling

- **Windows**: *Settings → Apps → SoulDJ → Uninstall*.
- **macOS**: drag SoulDJ from Applications to the Trash.
- **Linux**: delete the SoulDJ folder and `~/.local/share/applications/souldj.desktop`.

The program is removed but your data (`app/config.json`, `app/estado`, `listas`, `sockseek.conf`; on macOS/Linux,
`~/SoulDJ`) and downloads are kept; delete them by hand if you want. The AI skill and Claude Code are removed
separately.

## How it's built (for developers)

Every change on `main` triggers [GitHub Actions](../../.github/workflows/build.yml) on Windows, macOS and Linux:

1. Installs Python 3.12, PyInstaller and `requirements.txt`.
2. Downloads the latest Sockseek for each system.
3. Builds SoulDJ with PyInstaller (`--windowed --onedir`, bundling `index.html`, `static/`, the skill and, on
   macOS/Linux, Sockseek).
4. Runs `SoulDJ --selftest`: loads the interface and the skill and analyzes a synthetic 124 BPM audio file. If it
   fails, nothing is published.
5. Packages: `SoulDJ-Setup.exe` with [Inno Setup](../../packaging/souldj.iss), a `.dmg` on macOS and a `.tar.gz` on
   Linux, and publishes them together in the `v<APP_VERSION>` release (creating it if needed; otherwise replacing the
   files).

To publish a new version, just bump `APP_VERSION` in `app/app.py`.

## Running from source

```
git clone https://github.com/Rojopelos/souldj
cd souldj
pip install -r requirements.txt
pythonw app/app.py        # Windows (no console)
python3 app/app.py        # macOS / Linux
```

Put the Sockseek executable (`sockseek.exe` or `sockseek`, from <https://github.com/fiso64/sockseek/releases>) in the
repository root.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `Soulseek login failed … port may be in use` | Another Soulseek client is open. SoulDJ uses port 50001 (`puerto_soulseek` in `app/config.json`): change it if it clashes. |
| The window doesn't open | SoulDJ opens Chrome, Edge or Brave in app mode; without them it uses your browser. You can also go to `http://127.0.0.1:8765`. |
| The AI says "Claude Code not found" | Install it, click *Check*, or enter the path to `claude` in the AI section. |
| Antivirus flags SoulDJ | Executables built with PyInstaller sometimes trigger false positives. The code and the build are public in this repository. |
