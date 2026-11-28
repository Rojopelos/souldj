# Instalación

## Requisitos

| Componente | Para qué | Obligatorio |
| --- | --- | --- |
| Windows 10/11 | La app y el instalador están pensados para Windows | Sí |
| [Python 3.10+](https://www.python.org/downloads/) (recomendado 3.12) | Ejecuta la app | Sí |
| [Sockseek](https://github.com/fiso64/sockseek/releases) | Motor de búsqueda y descarga en Soulseek | Sí |
| Cuenta de Soulseek | Conectarse a la red (se crea sola al entrar con un usuario nuevo) | Sí |
| Google Chrome o Edge | Interfaz y reproductor | Sí |
| `librosa`, `mutagen`, `soundfile` (Python) | Análisis de BPM y tono, y etiquetas | No |
| [Claude Code](https://code.claude.com) con cuenta de Claude (Pro/Max) | Generar listas de éxitos con IA | No |

## Opción A · Instalador (recomendado)

1. Descarga [`instalar.bat`](https://raw.githubusercontent.com/Rojopelos/souldj/main/instalar.bat) y ábrelo con doble clic.
   Si Windows avisa con SmartScreen, pulsa *Más información → Ejecutar de todas formas*.
2. Se abre la ventana del instalador:

   | Casilla | Qué hace |
   | --- | --- |
   | SoulDJ | Descarga la última versión del repositorio y copia `app/`, `skill/`, `docs/` e `iniciar_app.bat`. Si ya estaba instalado, solo actualiza el programa: no toca tu configuración, tus listas ni tus descargas. |
   | Sockseek | Descarga la última versión de Windows desde las releases de `fiso64/sockseek`. |
   | Python 3.12 | Lo instala con `winget` si no tienes Python. |
   | Análisis de BPM y tono | `pip install --user mutagen librosa soundfile`. |
   | Claude Code | Si no está instalado, ejecuta el instalador oficial (`irm https://claude.ai/install.ps1 \| iex`). |
   | Skill de IA | Copia `skill/souldj-listas` a `%USERPROFILE%\.claude\skills\`. |
   | Abrir Claude Code para iniciar sesión | Abre una terminal con `claude` para que inicies sesión la primera vez. |
   | Acceso directo | Crea **SoulDJ** en el escritorio. |

3. Opcionalmente, escribe tu usuario y tu contraseña de Soulseek. Se guardan en `sockseek.conf` dentro de la
   carpeta de instalación.
4. Pulsa **Instalar** y sigue el registro. Al terminar, el botón pasa a **Cerrar**.

## Opción B · Instalación manual

1. Crea la carpeta, por ejemplo `C:\SOULSEEK`, y copia en ella el contenido del repositorio
   (*Code → Download ZIP*).
2. Descarga Sockseek para Windows desde <https://github.com/fiso64/sockseek/releases> y deja `sockseek.exe`
   en `C:\SOULSEEK`.
3. Instala Python 3.12 desde python.org y marca **Add python.exe to PATH**.
4. Ejecuta `iniciar_app.bat`. La primera vez instala las librerías de análisis y abre la app en
   `http://127.0.0.1:8765`.
5. Escribe tu cuenta de Soulseek en la pantalla de inicio. También puedes crear `sockseek.conf` a mano:
   ```
   username = tu-usuario
   password = tu-contraseña
   ```
6. Opcional, para la IA: instala Claude Code (`irm https://claude.ai/install.ps1 | iex`), abre una terminal,
   ejecuta `claude` e inicia sesión. Luego, en SoulDJ, ve a **Origen → IA → Instalar skill**.

## Estructura en disco tras instalar

```
C:\SOULSEEK\
├─ sockseek.exe, sockseek.conf     Motor y cuenta de Soulseek
├─ iniciar_app.bat                 Arranque
├─ app\                            app.py, index.html, config.json, estado\, logs\, tmp\
├─ skill\souldj-listas\SKILL.md    Copia de la skill (la que usa Claude está en %USERPROFILE%\.claude\skills)
├─ listas\                         Tus listas CSV
├─ peticiones\                     Peticiones de la IA (JSON)
├─ Descargas Auto\                 Carpeta de descargas por defecto
└─ informe_<lista>.csv             Informe de cada lista
```

## Actualizar

Vuelve a ejecutar `instalar.bat` dejando marcada solo la casilla **SoulDJ**, con la app cerrada.

## Desinstalar

Borra la carpeta de instalación, el acceso directo del escritorio y, si quieres, la skill en
`%USERPROFILE%\.claude\skills\souldj-listas`. Python, las librerías y Claude Code se desinstalan por separado.

## Problemas frecuentes

| Síntoma | Solución |
| --- | --- |
| `Soulseek login failed … port may be in use` | Tienes abierto otro cliente de Soulseek. SoulDJ usa el puerto 50001 (`puerto_soulseek` en `app\config.json`): cámbialo si choca. |
| La app no arranca ("no se encontró Python") | Instala Python desde python.org con *Add python.exe to PATH*, o desactiva el alias de la Microsoft Store en *Configuración → Aplicaciones → Alias de ejecución*. |
| No aparece BPM ni tono | Falló la instalación de `librosa`. Ejecuta `py -3 -m pip install --user librosa mutagen soundfile` y mira el error. |
| La IA dice "Claude Code no encontrado" | Abre una terminal nueva y comprueba `claude --version`. Si no aparece, revisa el PATH ([guía oficial](https://code.claude.com/docs/en/troubleshoot-install.md)). |
