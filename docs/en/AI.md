# AI list generation

[Español](../IA.md) · **English**

SoulDJ doesn't ship its own AI model. It hands the research to **Claude Code**, Anthropic's command-line tool,
through a skill included in the repository: [`skill/souldj-listas/SKILL.md`](../../skill/souldj-listas/SKILL.md).
The skill's instructions are in Spanish; Claude follows them regardless of your language.

## Flow

```
✨ Generate list ──► peticiones/peticion_<date>.json
                      │
      (app.py → ia_generar, in the same click)
                      │
   claude -p "/souldj-listas peticiones/<file>.json …"
          --output-format stream-json --verbose --permission-mode acceptEdits
          --allowedTools "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep"
          (working directory: the SoulDJ folder)
                      │
   Claude researches year by year on the web (PROMUSICAE, Billboard, Beatport, 1001Tracklists…)
                      │
                      ▼
   listas/<archivo_lista>.csv  (Year,Artist,Title,Genre; UTF-8 with BOM)
                      │
   ✔ List generated (tracks, cost) → ➕ Add to Downloads
```

- It runs in the background. With `stream-json`, every tool Claude uses (web search, page read, file written) becomes
  a line in the UI log (`describe_tool`); when done, the track count, Claude's summary and the estimated cost
  (`total_cost_usd` from the `result` event) are shown.
- The full output is saved in `app/logs/…claude <request>.txt`.
- `acceptEdits` lets Claude write files inside the SoulDJ folder without asking. Web tools are explicitly approved with
  `--allowedTools`. Claude can't run system commands in this call.

## Request format

```json
{
  "creada": "2026-11-28 19:12",
  "estilo": "tech house",
  "desde": 2022, "hasta": 2026, "por_ano": 20,
  "ejemplos": ["Mau P", "Chris Lake", "Fisher"],
  "notas": "",
  "archivo_lista": "tech house 2022-2026.csv",
  "instrucciones": "Procesar con la skill souldj-listas: crear listas/tech house 2022-2026.csv (Year,Artist,Title,Genre)."
}
```

(`estilo` = style, `desde`/`hasta` = first/last year, `por_ano` = tracks per year, `ejemplos` = examples,
`notas` = notes, `archivo_lista` = output file.) The form and the server check that
`1950 ≤ desde ≤ hasta ≤ current year`, `1 ≤ por_ano ≤ 100` and the total doesn't exceed 1000 tracks.

## Status checker

In **Track sources → AI → AI status**, the app calls `GET /api/ia_estado`:

| Check | How it's detected |
| --- | --- |
| Claude Code installed | Manually entered path, `claude` on the PATH (including the Windows registry PATH), usual locations (`~/.local/bin`, npm, Homebrew, the VS Code/Cursor extension, the desktop app's copy) and, when you click *Check*, a search of your user folder; version from `claude --version` |
| Signed in | `claude auth status` returns `loggedIn: true`. On older versions without that command, `~/.claude/.credentials.json`, `~/.claude.json` or `ANTHROPIC_API_KEY` are checked |
| Skill installed | `~/.claude/skills/souldj-listas/SKILL.md` exists |

If the skill is missing, **Install skill** (`POST /api/ia_instalar_skill`) copies it from the bundled `skill/` folder.

## Signing in

If you aren't signed in, clicking **✨ Generate list** (or Claude answering "Not logged in") opens the **Sign in
to Claude** dialog: *Sign in* runs `claude auth login` in a console, which opens your browser. The dialog closes by
itself when the session is detected and the request is generated right away.

## Using it without the app

In a terminal opened in the SoulDJ folder:

```
claude
> /souldj-listas
```

With no arguments, the skill processes every pending request, i.e. those without a CSV yet.

## Costs

Generation uses your Claude plan (Pro/Max) or your API credits, depending on how you signed in to Claude Code. A list
of 5 years × 20 tracks involves several dozen web searches.
