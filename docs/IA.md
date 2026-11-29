# Generación de listas con IA

**Español** · [English](en/AI.md)

SoulDJ no trae un modelo de IA propio. Delega la investigación en **Claude Code**, la herramienta de línea de comandos
de Anthropic, mediante una skill incluida en el repositorio: [`skill/souldj-listas/SKILL.md`](../skill/souldj-listas/SKILL.md).

## Flujo

```
✨ Generar lista ──► peticiones\peticion_<fecha>.json
                      │
      (app.py → ia_generar, en el mismo clic)
                      │
   claude -p "/souldj-listas peticiones/<fichero>.json …"
          --output-format stream-json --verbose --permission-mode acceptEdits
          --allowedTools "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep"
          (directorio de trabajo: carpeta de SoulDJ)
                      │
   Claude investiga año a año en la web (PROMUSICAE, Billboard, Beatport, 1001Tracklists…)
                      │
                      ▼
   listas\<archivo_lista>.csv  (Year,Artist,Title,Genre; UTF-8 con BOM)
                      │
   ✔ Lista generada (temas, coste) → ➕ Añadir a descargas
```

- Se ejecuta en segundo plano. Con `stream-json`, cada herramienta que usa Claude (búsqueda web, página leída, archivo
  escrito) se convierte en una línea del registro de la interfaz (`describe_tool`); al acabar se muestran el número
  de temas, el resumen de Claude y el coste estimado (`total_cost_usd` del evento `result`).
- La salida completa queda en `app\logs\…claude <petición>.txt`.
- `acceptEdits` permite a Claude escribir archivos dentro de la carpeta de SoulDJ sin preguntar. Las herramientas
  web se aprueban expresamente con `--allowedTools`. Claude no puede ejecutar comandos de sistema en esta llamada.

## Formato de la petición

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

El formulario y el servidor validan que `1950 ≤ desde ≤ hasta ≤ año actual`, que `1 ≤ por_ano ≤ 100` y que el total
no pase de 1000 temas.

## Comprobador de estado

En **Origen → IA → Estado de la IA**, la app consulta `GET /api/ia_estado`:

| Comprobación | Cómo se detecta |
| --- | --- |
| Claude Code instalado | Ruta indicada a mano, `claude` en el PATH (también el del registro de Windows), rutas habituales (`~/.local/bin`, npm, Homebrew, extensión de VS Code/Cursor, versión de la app de escritorio) y, al pulsar *Comprobar*, una búsqueda por la carpeta de usuario; versión con `claude --version` |
| Sesión iniciada | `claude auth status` devuelve `loggedIn: true`. En versiones antiguas sin ese comando, se mira `~/.claude/.credentials.json`, `~/.claude.json` o `ANTHROPIC_API_KEY` |
| Skill instalada | Existe `~/.claude/skills/souldj-listas/SKILL.md` |

Si falta la skill, el botón **Instalar skill** (`POST /api/ia_instalar_skill`) la copia desde `skill\` de la carpeta
de SoulDJ.

## Usarlo sin la app

En una terminal abierta en la carpeta de SoulDJ:

```
claude
> /souldj-listas
```

Sin argumentos, la skill procesa todas las peticiones pendientes, es decir, las que aún no tienen su CSV. También
funciona desde la app de escritorio de Claude si le das acceso a la carpeta y subes la skill en
*Ajustes → Capacidades → Skills*.

## Inicio de sesión

Si no hay sesión, al pulsar **✨ Generar lista** (o si Claude responde «Not logged in») se abre la ventana
**Inicia sesión en Claude**: el botón *Iniciar sesión* lanza `claude auth login` en una consola, que abre el navegador.
La ventana se cierra sola al detectar la sesión y la petición se genera a continuación.

## Costes

La generación usa tu plan de Claude (Pro/Max) o tus créditos de API, según cómo hayas iniciado sesión en Claude Code.
Una lista de 5 años × 20 temas implica varias decenas de búsquedas web.
