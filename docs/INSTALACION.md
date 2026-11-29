# Instalación

## Requisitos

| Componente | Para qué | Obligatorio |
| --- | --- | --- |
| Windows 10/11 de 64 bits | SoulDJ.exe y el instalador | Sí |
| Cuenta de Soulseek | Conectarse a la red (se crea sola al entrar con un usuario nuevo) | Sí |
| Google Chrome o Microsoft Edge | Ventana de la aplicación y reproductor | Sí |
| [Claude Code](https://code.claude.com) con cuenta de Claude (Pro/Max) | Generar listas de éxitos con IA | No |

Python, Sockseek y las librerías de análisis (librosa, mutagen) **van incluidos** en el instalador.

## Instalar

1. Descarga **[SoulDJ-Setup.exe](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-Setup.exe)**.
2. Ábrelo. Si aparece SmartScreen, pulsa *Más información → Ejecutar de todas formas* (el instalador no está firmado).
3. Elige la carpeta (por defecto `%LOCALAPPDATA%\Programs\SoulDJ`, no necesita administrador) y las opciones:

   | Opción | Qué hace |
   | --- | --- |
   | Acceso directo en el escritorio | Crea el icono **SoulDJ** (en el menú Inicio se crea siempre). |
   | Skill de IA «souldj-listas» | La copia a `%USERPROFILE%\.claude\skills\souldj-listas` para que Claude Code pueda generar listas. |
   | Instalar Claude Code | Ejecuta el instalador oficial (`irm https://claude.ai/install.ps1 \| iex`). Desmarcada por defecto. |

4. Al terminar, marca **Abrir SoulDJ**. La primera vez te pide la cuenta de Soulseek; el botón 🎲 genera un usuario y
   una contraseña nuevos.

> ¿Ya usabas SoulDJ desde el código en `C:\SOULSEEK`? Elige esa carpeta en el instalador: SoulDJ.exe usa la misma
> estructura (`app\config.json`, `app\estado`, `listas`, `peticiones`, `sockseek.conf`) y conserva todo.

## Estructura en disco

```
<carpeta de instalación>\
├─ SoulDJ.exe                      La aplicación (sin ventana negra)
├─ _internal\                      Python, librerías, interfaz y skill incluidos
├─ sockseek.exe, sockseek.conf     Motor y cuenta de Soulseek
├─ app\                            config.json, estado\, logs\, tmp\ (se crean al usarla)
├─ listas\                         Tus listas CSV (incluye dos de ejemplo)
├─ peticiones\                     Peticiones de la IA (JSON)
└─ informe_<lista>.csv             Informe de cada lista
```

Las descargas van por defecto a `Música\SoulDJ` (se cambia en *Área de descargas → Carpeta de descargas*).

## Actualizar

Descarga el nuevo `SoulDJ-Setup.exe` y ejecútalo: instala encima, en la misma carpeta, y respeta tu configuración,
tus listas, tu cuenta y tus descargas. Si SoulDJ está abierto, el instalador lo cierra.

## Desinstalar

*Configuración de Windows → Aplicaciones → SoulDJ → Desinstalar*. Se borra el programa, pero se conservan tus datos
(`app\config.json`, `app\estado`, `listas`, `sockseek.conf`) y las descargas; bórralos a mano si quieres. La skill de
IA y Claude Code se quitan por separado.

## Cómo se compila (para desarrolladores)

Cada cambio en `main` lanza [GitHub Actions](../.github/workflows/build.yml) en Windows:

1. Instala Python 3.12, PyInstaller y `requirements.txt`.
2. Descarga la última versión de Windows de Sockseek.
3. Compila `SoulDJ.exe` con PyInstaller (`--windowed --onedir`, incluye `index.html`, `static/` y la skill).
4. Ejecuta `SoulDJ.exe --selftest`: carga la interfaz y la skill y analiza un audio sintético a 124 BPM. Si falla, no
   se publica nada.
5. Crea `SoulDJ-Setup.exe` con [Inno Setup](../packaging/souldj.iss) y lo publica en la release `v<APP_VERSION>`
   (la crea si no existe; si existe, sustituye el instalador).

Para publicar una versión nueva basta con subir `APP_VERSION` en `app/app.py`.

## Ejecutar desde el código

```
git clone https://github.com/Rojopelos/souldj
cd souldj
pip install -r requirements.txt
pythonw app/app.py
```

Deja `sockseek.exe` (de <https://github.com/fiso64/sockseek/releases>) en la carpeta raíz del repositorio. Con
`pythonw` no hay consola; con `python` la consola se oculta sola.

## Problemas frecuentes

| Síntoma | Solución |
| --- | --- |
| `Soulseek login failed … port may be in use` | Tienes abierto otro cliente de Soulseek. SoulDJ usa el puerto 50001 (`puerto_soulseek` en `app\config.json`): cámbialo si choca. |
| No se abre la ventana | SoulDJ abre Chrome o Edge en modo aplicación; si no tienes ninguno, usa tu navegador. Puedes entrar a mano en `http://127.0.0.1:8765`. |
| La IA dice "Claude Code no encontrado" | Instálalo (`irm https://claude.ai/install.ps1 \| iex`), pulsa *Comprobar* o indica la ruta de `claude.exe` en la sección de IA. |
| Antivirus avisa de SoulDJ.exe | Los ejecutables creados con PyInstaller a veces dan falsos positivos. El código y la compilación son públicos en este repositorio. |
