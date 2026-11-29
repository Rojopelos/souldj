# SoulDJ

**Descargas de Soulseek pensadas para DJs.** SoulDJ es una aplicación local para Windows que se abre en el navegador
y convierte una lista de temas, ya sea una playlist de Spotify, una lista de éxitos generada con IA o un CSV, en una
carpeta de música limpia y lista para Rekordbox. Para ello:

- busca cada tema en Soulseek y **agrupa las versiones** que encuentra (Extended, Original, Radio Edit, remixes…);
- **descarga sola la versión original**, con un mínimo de 320 kbps, y te deja elegir otras versiones con un clic;
- **renombra** cada archivo como `Artista - Título` (más la versión si no es la original) y lo guarda sin subcarpetas,
  o por lista y año si lo prefieres;
- **analiza BPM y tono** (Camelot) y los escribe en las etiquetas, junto a la valoración por estrellas que pongas.

Debajo usa [Sockseek](https://github.com/fiso64/sockseek) como motor de Soulseek. Para generar listas de éxitos usa
[Claude Code](https://code.claude.com) con la skill incluida.

> Aplicación no oficial, sin relación con Soulseek, Spotify, Amazon, Deezer, Apple, Google, SoundCloud, Tidal, Beatport, Billboard ni Anthropic.

---

## Instalación

1. Descarga **[SoulDJ-Setup.exe](https://github.com/Rojopelos/souldj/releases/latest/download/SoulDJ-Setup.exe)**
   (siempre la última versión, desde [Releases](https://github.com/Rojopelos/souldj/releases)).
2. Ábrelo y sigue el asistente. No necesita Python ni permisos de administrador: SoulDJ ya incluye Sockseek y el
   análisis de BPM/tono. Opcionalmente instala la skill de IA y Claude Code.
3. Abre **SoulDJ** desde el menú Inicio o el escritorio. La primera vez te pedirá tu cuenta de Soulseek (o te genera
   una nueva).

Si Windows muestra SmartScreen («Windows protegió su PC»), pulsa *Más información → Ejecutar de todas formas*: el
instalador no está firmado con un certificado de pago.

Guía detallada, actualización y ejecución desde el código: **[docs/INSTALACION.md](docs/INSTALACION.md)**.

## Capturas

![Área de descargas: lista con progreso, BPM y tono, valoración y reproductor](docs/img/descargas.png)

| | |
| --- | --- |
| ![Versiones agrupadas de cada tema](docs/img/versiones.png) | ![Generar listas de éxitos con IA](docs/img/ia.png) |
| **Versiones agrupadas**: solo las distintas, con fuentes, calidad y descarga en un clic | **IA**: estilo, años y ejemplos; Claude Code investiga y crea la lista |
| ![Importar playlists con un marcador](docs/img/playlist.png) | ![Búsqueda manual](docs/img/manual.png) |
| **Playlists** de 9 servicios con un marcador, sin API | **Búsqueda manual** de temas sueltos |
| ![Información de la aplicación](docs/img/info.png) | ![Donaciones](docs/img/donar.png) |
| **Información**: versión, autoría y contacto | **Apoya el proyecto** con un café |

## Qué puedes hacer

| Pantalla | Qué hace |
| --- | --- |
| **Origen → 🤖 IA** | Indicas estilo, años, temas por año y ejemplos, y Claude investiga los éxitos y crea la lista. |
| **Origen → 🎧 Playlist** | Un marcador del navegador lee la playlist abierta en **Spotify, Amazon Music, Deezer, YouTube Music, Apple Music, SoundCloud, Tidal, Beatport o Billboard**, sin API ni cuenta premium. |
| **Origen → 🔎 Búsqueda manual** | Buscas un tema suelto y eliges la versión. |
| **Origen → 📋 Pegar lista / CSV / PDF** | Pegas texto `Artista - Título`, cargas un CSV (Exportify, TuneMyMusic, Soundiiz…) o **recuperas playlists desde un PDF** (guías de Traktor/Rekordbox), cada una en su carpeta. |
| **Área de descargas** | Varias listas a la vez, descargas en paralelo con barra de progreso, versiones agrupadas, reintentos, reproductor integrado, BPM, tono y estrellas. |

Manual de uso completo: **[docs/USO.md](docs/USO.md)**.

## Documentación

- [docs/INSTALACION.md](docs/INSTALACION.md): requisitos, instalador, actualización, desinstalación y ejecución desde el código.
- [docs/USO.md](docs/USO.md): guía de cada pantalla, opciones y preguntas frecuentes.
- [docs/IA.md](docs/IA.md): cómo funciona la generación de listas con Claude Code y la skill `souldj-listas`.
- [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md): documentación técnica (componentes, flujo, API HTTP, ficheros, algoritmos).

## Estructura del repositorio

```
app/            Aplicación (servidor Python + interfaz web en un solo HTML, iconos y manifiesto)
skill/          Skill de Claude Code "souldj-listas" (generación de listas con IA)
packaging/      Script del instalador (Inno Setup)
.github/        Compilación automática de SoulDJ.exe y SoulDJ-Setup.exe (GitHub Actions)
ejemplos/       Listas de ejemplo (top 20 latino y electrónica 2022-2026)
docs/           Documentación y capturas
```

## Uso responsable

SoulDJ es una herramienta para organizar tu música. Soulseek es una red P2P donde los usuarios comparten sus propios
archivos. Descarga solo música que tengas derecho a obtener y respeta la legislación de tu país y a los artistas:
si un tema te gusta, cómpralo o escúchalo en las plataformas oficiales.

## Autoría, contacto y donaciones

**SoulDJ 1.2.0** · creado por **Just a DJ**.

- Contacto: [just.a.dj@gmail.com](mailto:just.a.dj@gmail.com)
- Errores e ideas: [incidencias de GitHub](https://github.com/Rojopelos/souldj/issues)

SoulDJ es gratuito. Si te resulta útil, puedes apoyar el proyecto (sugerencia: 10 €, el importe lo eliges tú):
**[☕ Buy Me a Coffee](https://buymeacoffee.com/rojopelos)**. También desde la app, con el botón **💛 Donar**. La versión y
los datos de contacto están en el botón **ℹ️**.
