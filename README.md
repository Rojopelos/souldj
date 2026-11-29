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

## Instalación rápida

1. Descarga **[instalar.bat](https://raw.githubusercontent.com/Rojopelos/souldj/main/instalar.bat)**
   (botón derecho → *Guardar enlace como…*) y ábrelo.
   También puedes ejecutarlo en PowerShell:
   ```powershell
   irm https://raw.githubusercontent.com/Rojopelos/souldj/main/installer/instalar.ps1 | iex
   ```
2. En la ventana del instalador, marca lo que quieras instalar: la app, Sockseek, Python, las librerías de análisis,
   Claude Code, la skill de IA y el acceso directo. Escribe también tu cuenta de Soulseek y pulsa **Instalar**.
3. Abre **SoulDJ** desde el acceso directo del escritorio. Si no pusiste la cuenta de Soulseek en el instalador,
   la app te la pedirá al arrancar, y puede generarte un usuario y una contraseña nuevos.

Guía detallada, requisitos e instalación manual: **[docs/INSTALACION.md](docs/INSTALACION.md)**.

## Qué puedes hacer

| Pantalla | Qué hace |
| --- | --- |
| **1 · Origen → 🤖 IA** | Indicas estilo, años, temas por año y ejemplos, y Claude investiga los éxitos y crea la lista. |
| **1 · Origen → 🎧 Playlist** | Un marcador del navegador lee la playlist abierta en **Spotify, Amazon Music, Deezer, YouTube Music, Apple Music, SoundCloud, Tidal, Beatport o Billboard**, sin API ni cuenta premium. |
| **1 · Origen → 🔎 Búsqueda manual** | Buscas un tema suelto y eliges la versión. |
| **1 · Origen → 📋 Pegar lista / CSV** | Pegas texto `Artista - Título` o cargas un CSV (Exportify, TuneMyMusic, Soundiiz…). |
| **2 · Descargas** | Descargas en paralelo con barra de progreso, versiones agrupadas, reintentos, reproductor integrado, BPM, tono y estrellas. |

Manual de uso completo: **[docs/USO.md](docs/USO.md)**.

## Documentación

- [docs/INSTALACION.md](docs/INSTALACION.md): requisitos, instalador, instalación manual, actualización y desinstalación.
- [docs/USO.md](docs/USO.md): guía de cada pantalla, opciones y preguntas frecuentes.
- [docs/IA.md](docs/IA.md): cómo funciona la generación de listas con Claude Code y la skill `souldj-listas`.
- [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md): documentación técnica (componentes, flujo, API HTTP, ficheros, algoritmos).

## Estructura del repositorio

```
app/            Aplicación (servidor Python + interfaz web en un solo HTML)
skill/          Skill de Claude Code "souldj-listas" (generación de listas con IA)
installer/      Instalador para Windows (PowerShell con interfaz gráfica)
ejemplos/       Listas de ejemplo (top 20 latino y electrónica 2022-2026)
docs/           Documentación
instalar.bat    Lanzador del instalador (descarga la última versión desde GitHub)
iniciar_app.bat Arranca SoulDJ (instala las librerías de análisis la primera vez)
```

## Uso responsable

SoulDJ es una herramienta para organizar tu música. Soulseek es una red P2P donde los usuarios comparten sus propios
archivos. Descarga solo música que tengas derecho a obtener y respeta la legislación de tu país y a los artistas:
si un tema te gusta, cómpralo o escúchalo en las plataformas oficiales.

## Autoría, contacto y donaciones

**SoulDJ 1.1.0** · creado por **Just a DJ**.

- Contacto: [just.a.dj@gmail.com](mailto:just.a.dj@gmail.com)
- Errores e ideas: [incidencias de GitHub](https://github.com/Rojopelos/souldj/issues)

SoulDJ es gratuito. Si te resulta útil, puedes apoyar el proyecto con una donación (10 € por defecto, el importe lo
eliges tú): **[Donar con PayPal](https://www.paypal.com/donate/?business=just.a.dj%40gmail.com&currency_code=EUR&item_name=Donaci%C3%B3n%20SoulDJ&amount=10)**.
También desde la app, con el botón **💛 Donar**. La versión y los datos de contacto están en el botón **ℹ️**.
