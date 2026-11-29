# Instalación

**Español** · [English](en/INSTALLATION.md)

## Requisitos

| Componente | Para qué | Obligatorio |
| --- | --- | --- |
| Windows 10/11 (64 bits), macOS 12+ con Apple Silicon (M1–M4) o Linux x64 (glibc 2.35+, p. ej. Ubuntu 22.04) | Ejecutar SoulDJ | Sí |
| Cuenta de Soulseek | Conectarse a la red (se crea sola al entrar con un usuario nuevo) | Sí |
| Google Chrome, Microsoft Edge o Brave | Ventana de la aplicación y reproductor (con otro navegador funciona en una pestaña) | Recomendado |
| [Claude Code](https://code.claude.com) con cuenta de Claude (Pro/Max) | Generar listas de éxitos con IA | No |

Python, Sockseek y las librerías de análisis (librosa, mutagen, pypdf) **van incluidos**.

## Descargas

Desde [Releases](https://github.com/Rojopelos/souldj/releases/latest):

| Sistema | Archivo |
| --- | --- |
| Windows | [SoulDJ-Setup.exe](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-Setup.exe) |
| macOS (Apple Silicon: M1, M2, M3…) | [SoulDJ-macOS-AppleSilicon.dmg](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-macOS-AppleSilicon.dmg) |
| macOS (Intel: i5, i7, i9…) | [SoulDJ-macOS-Intel.dmg](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-macOS-Intel.dmg) |
| Linux x64 | [SoulDJ-Linux-x64.tar.gz](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-Linux-x64.tar.gz) |

¿Qué Mac tengo? Menú 🍎 → **Acerca de este Mac**: si pone «Chip Apple M…», usa el de Apple Silicon; si pone «Procesador … Intel Core», el de Intel. Hace falta macOS 12 Monterey o posterior. Si descargas el que no es, el icono de SoulDJ aparece tachado o macOS dice que no es compatible.

## Instalar en Windows

1. Ejecuta **SoulDJ-Setup.exe**. Si aparece SmartScreen, pulsa *Más información → Ejecutar de todas formas* (el
   instalador no está firmado).
2. Elige la carpeta (por defecto `%LOCALAPPDATA%\Programs\SoulDJ`, no necesita administrador) y las opciones:

   | Opción | Qué hace |
   | --- | --- |
   | Acceso directo en el escritorio | Crea el icono **SoulDJ** (en el menú Inicio se crea siempre). |
   | Skill de IA «souldj-listas» | La copia a `%USERPROFILE%\.claude\skills\souldj-listas` para que Claude Code pueda generar listas. |
   | Instalar Claude Code | Ejecuta el instalador oficial (`irm https://claude.ai/install.ps1 \| iex`). Desmarcada por defecto. |

3. Al terminar, marca **Abrir SoulDJ**. La primera vez te pide la cuenta de Soulseek; el botón 🎲 genera un usuario y
   una contraseña nuevos.

> ¿Ya usabas SoulDJ desde el código en `C:\SOULSEEK`? Elige esa carpeta en el instalador: SoulDJ.exe usa la misma
> estructura (`app\config.json`, `app\estado`, `listas`, `peticiones`, `sockseek.conf`) y conserva todo.

## Instalar en macOS

> 🍏 **Guía paso a paso, con dibujos, para quien no se maneja con el Mac: [rojopelos.github.io/souldj/mac.html](https://rojopelos.github.io/souldj/mac.html)**

1. Abre el **.dmg** de tu Mac (Apple Silicon o Intel) y arrastra **SoulDJ** a **Aplicaciones**.
2. La primera vez macOS la bloquea, porque la app no está firmada por Apple (la ventana del .dmg y el archivo
   **IMPORTANTE.pdf** que va dentro lo explican con dibujos):
   1. Abre SoulDJ desde Aplicaciones y, en el aviso, pulsa **Hecho** (no «Trasladar a la papelera»).
   2. Ve a **menú 🍎 → Ajustes del Sistema → Privacidad y seguridad**, baja hasta «Seguridad» y pulsa **Abrir igualmente**.
   3. Confirma con tu contraseña y vuelve a abrir SoulDJ (**Abrir**). Solo hace falta una vez.

   En macOS 14 Sonoma o anterior también vale *clic derecho sobre SoulDJ → Abrir → Abrir*. Si aun así no abre, en
   Terminal: `xattr -dr com.apple.quarantine /Applications/SoulDJ.app`.
3. Tus datos, la cuenta y Sockseek se guardan en `~/SoulDJ`.
4. La skill de IA se instala desde la propia app (*Origen → IA → Instalar skill*). Claude Code:
   `curl -fsSL https://claude.ai/install.sh | bash`.

## Instalar en Linux

```
tar -xzf SoulDJ-Linux-x64.tar.gz
cd SoulDJ
./instalar.sh     # opcional: añade SoulDJ al menú de aplicaciones
./SoulDJ
```

Los datos, la cuenta y Sockseek se guardan en `~/SoulDJ`. Para el selector de carpetas se usa `zenity` o `kdialog` si
están instalados. Claude Code: `curl -fsSL https://claude.ai/install.sh | bash`.

## Estructura en disco

En Windows, en la carpeta de instalación; en macOS y Linux, en `~/SoulDJ` (el programa va aparte).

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

Las descargas van por defecto a la carpeta `Música/SoulDJ` de tu usuario (se cambia en *Área de descargas → Carpeta de descargas*).

## Actualizar

- **Windows**: ejecuta el nuevo `SoulDJ-Setup.exe`. Instala encima y respeta tu configuración, tus listas, tu cuenta y
  tus descargas. Si SoulDJ está abierto, el instalador lo cierra.
- **macOS**: sustituye SoulDJ en Aplicaciones por el del nuevo `.dmg`.
- **Linux**: descomprime el nuevo `.tar.gz` encima del anterior.

Los datos (`~/SoulDJ` en macOS/Linux) no se tocan.

## Desinstalar

- **Windows**: *Configuración → Aplicaciones → SoulDJ → Desinstalar*.
- **macOS**: arrastra SoulDJ de Aplicaciones a la papelera.
- **Linux**: borra la carpeta de SoulDJ y `~/.local/share/applications/souldj.desktop`.

Se borra el programa, pero se conservan tus datos (`app/config.json`, `app/estado`, `listas`, `sockseek.conf`; en
macOS/Linux, `~/SoulDJ`) y las descargas; bórralos a mano si quieres. La skill de IA y Claude Code se quitan por
separado.

## Cómo se compila (para desarrolladores)

Cada cambio en `main` lanza [GitHub Actions](../.github/workflows/build.yml) en Windows, macOS y Linux:

1. Instala Python 3.12, PyInstaller y `requirements.txt`.
2. Descarga la última versión de Sockseek para cada sistema.
3. Compila SoulDJ con PyInstaller (`--windowed --onedir`, incluye `index.html`, `static/`, la skill y, en macOS/Linux,
   Sockseek).
4. Ejecuta `SoulDJ --selftest`: carga la interfaz y la skill y analiza un audio sintético a 124 BPM. Si falla, no
   se publica nada.
5. Empaqueta: `SoulDJ-Setup.exe` con [Inno Setup](../packaging/souldj.iss), un `.dmg` en macOS y un `.tar.gz` en
   Linux, y los publica juntos en la release `v<APP_VERSION>` (la crea si no existe; si existe, sustituye los archivos).

Para publicar una versión nueva basta con subir `APP_VERSION` en `app/app.py`.

## Ejecutar desde el código

```
git clone https://github.com/Rojopelos/souldj
cd souldj
pip install -r requirements.txt
pythonw app/app.py
```

Deja el ejecutable de Sockseek (`sockseek.exe` o `sockseek`, de <https://github.com/fiso64/sockseek/releases>) en la
carpeta raíz del repositorio. En Windows, con `pythonw` no hay consola; en macOS/Linux usa `python3 app/app.py`.

## Problemas frecuentes

| Síntoma | Solución |
| --- | --- |
| `Soulseek login failed … port may be in use` | Tienes abierto otro cliente de Soulseek. SoulDJ usa el puerto 50001 (`puerto_soulseek` en `app\config.json`): cámbialo si choca. |
| No se abre la ventana | SoulDJ abre Chrome o Edge en modo aplicación; si no tienes ninguno, usa tu navegador. Puedes entrar a mano en `http://127.0.0.1:8765`. |
| La IA dice "Claude Code no encontrado" | Instálalo (`irm https://claude.ai/install.ps1 \| iex`), pulsa *Comprobar* o indica la ruta de `claude.exe` en la sección de IA. |
| Antivirus avisa de SoulDJ.exe | Los ejecutables creados con PyInstaller a veces dan falsos positivos. El código y la compilación son públicos en este repositorio. |
