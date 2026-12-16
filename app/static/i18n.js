// SoulDJ — traducción de la interfaz (español → inglés).
// La interfaz está escrita en español; en inglés, cada texto que aparece en pantalla (también los que llegan del
// servidor) se traduce al vuelo con este diccionario y los patrones de abajo. Para añadir un idioma, crea otro
// diccionario con las mismas claves.
(function () {
  "use strict";
  const KEY = "souldj_lang";
  let lang = "es";
  try {
    const q = new URLSearchParams(location.search).get("lang");
    if (q === "es" || q === "en") localStorage.setItem(KEY, q);
    lang = localStorage.getItem(KEY) || ((navigator.language || "es").toLowerCase().startsWith("es") ? "es" : "en");
  } catch (e) {}

  const EN = {
    "(búsquedas),": "(searches),", "(búsquedas manuales) y": "(manual searches) and", "(espera en colas llenas). Soulseek las crea solas la primera vez.": "(waiting in full queues). Soulseek creates them automatically the first time.",
    "Orden": "Command", "Código de salida": "Exit code", "(terminó sin conseguirlo: casi siempre, nada encontrado)": "(finished without success: almost always, nothing found)", "Soulseek no devolvió ningún archivo.": "Soulseek returned no files.", "(alguna descarga falló: mira las líneas en rojo)": "(a download failed: see the red lines)", "● libre": "● free", "● cola": "● queued",
    "Reproducir esta versión": "Play this version", "Hay varias versiones de este tema en su carpeta: escúchalas con ▶ en Versiones": "This track has several versions in its folder: play them with ▶ under Versions",
    "Renombrar el archivo descargado": "Rename the downloaded file", "✏️ Renombrar archivo": "✏️ Rename file", "Ahora:": "Now:", "✏️ Renombrar": "✏️ Rename",
    "Se cambia el nombre del archivo en su carpeta; la extensión se mantiene. Las etiquetas (artista, título, año…) no se tocan.": "The file is renamed in its folder; the extension stays. Tags (artist, title, year…) aren't changed.",
    "No encuentro ese archivo descargado.": "Can't find that downloaded file.", "El archivo ya no está en su carpeta (¿se movió o se borró?).": "The file is no longer in its folder (moved or deleted?).", "Escribe un nombre.": "Type a name.", "Ya hay un archivo con ese nombre en la carpeta.": "There's already a file with that name in the folder.",
    "No encuentro el archivo en su carpeta (¿se movió o renombró fuera de SoulDJ?)": "Can't find the file in its folder (moved or renamed outside SoulDJ?)",
    "El archivo está en uso por otro programa; vuelve a pulsar ▶ en unos segundos": "The file is in use by another program; press ▶ again in a few seconds",
    "No se pudo conectar con el servidor de Soulseek (no responde ahora mismo). Vuelve a intentarlo en un rato.": "Couldn't connect to the Soulseek server (it isn't responding right now). Try again in a while.",
    "El servidor central de Soulseek no contestó al conectar (a veces está saturado o limita las conexiones). No es problema de tu cuenta ni del tema: pulsa ↻ en un rato.": "The central Soulseek server didn't answer when connecting (sometimes it's overloaded or limits connections). It's not your account or the track: press ↻ in a while.",
    "El servidor de Soulseek no contesta. SoulDJ deja de intentarlo un rato (2, 4, 8… hasta 30 min) para no empeorar un posible bloqueo por demasiadas conexiones, y luego sigue solo con los temas pendientes. No hay que hacer nada.": "The Soulseek server isn't answering. SoulDJ stops trying for a while (2, 4, 8… up to 30 min) so a possible block for too many connections doesn't get worse, then carries on with the pending tracks on its own. Nothing to do.",
    "El marcador solo funciona en Google Chrome": "The bookmarklet only works in Google Chrome", "y no lo encuentro en este ordenador.": "and I can't find it on this computer.", "Descargar Google Chrome": "Download Google Chrome", "· cuando lo tengas, vuelve aquí.": "· come back here once you have it.",
    ", en una ventana normal con la barra de marcadores\n      (esta ventana de SoulDJ no la tiene).": ", in a normal window with the bookmarks bar\n      (this SoulDJ window doesn't have it).", "🌐 Abrir SoulDJ en Chrome": "🌐 Open SoulDJ in Chrome", "o escribe": "or type", "en Chrome.": "in Chrome.", "No encuentro Google Chrome en este ordenador.": "I can't find Google Chrome on this computer.",
    "en esa misma ventana de Chrome": "in that same Chrome window",
    "Velocidad de descarga ahora mismo (todas las descargas juntas)": "Current download speed (all downloads together)",
    "📱 Móvil": "📱 Mobile", "Ver y controlar SoulDJ desde el móvil": "View and control SoulDJ from your phone", "📱 SoulDJ en el móvil": "📱 SoulDJ on your phone",
    "Permitir el acceso desde el móvil": "Allow access from the phone", "Abre la": "Open your phone's", "del móvil y apunta al código.": "and point it at the code.", "cámara": "camera",
    "Toca el enlace que aparece.": "Tap the link that appears.", "Opcional: en el menú del navegador,": "Optional: in the browser menu,", "«Añadir a pantalla de inicio»": "«Add to Home screen»", "y la tendrás como una app.": "and you'll have it like an app.",
    "O escribe en el móvil:": "Or type on the phone:", "🔑 Cambiar código": "🔑 Change code", "¿Cambiar el código? El móvil que ya estaba conectado tendrá que volver a escanear el QR.": "Change the code? The phone already connected will have to scan the QR again.",
    "Esta función necesita reiniciar SoulDJ: ciérralo del todo y vuelve a abrirlo.": "This feature needs SoulDJ to restart: close it completely and open it again.",
    "🗑 Quitar todas": "🗑 Remove all",
    "Quita todas las listas de la zona de descargas y la deja vacía (no borra archivos)": "Removes every list from the downloads area and leaves it empty (no files are deleted)",
    "Zona de descargas vacía.": "Downloads area empty.",
    "📚 Explorador de listas": "📚 List explorer",
    "Ve juntas, ordenadas de la A a la Z y con buscador, las listas que marques; desde aquí también puedes eliminar listas": "See the lists you tick together, sorted A–Z with a search box; you can also delete lists from here",
    "Marca las listas que quieres ver juntas.": "Tick the lists you want to see together.",
    "Todas": "All",
    "Ninguna": "None",
    "Filtrar listas…": "Filter lists…",
    "➕ Añadir marcadas a descargas": "➕ Add ticked to Downloads",
    "Añade a la zona de descargas las listas marcadas": "Adds the ticked lists to Downloads",
    "Busca artista, título, año o género…": "Search artist, title, year or genre…",
    "Artista": "Artist",
    "Título": "Title",
    "Año": "Year",
    "Género": "Genre",
    "Listas": "Lists",
    "🗑 ¿Eliminar esta lista?": "🗑 Delete this list?",
    "El archivo CSV se mueve a la carpeta": "The CSV file is moved to the",
    "dentro de la carpeta de listas, por si te arrepientes. Si estaba en la zona de descargas, se quita de ella.": "folder inside the lists folder, in case you change your mind. If it was in Downloads, it is removed from there.",
    "No se borra ninguna canción descargada.": "No downloaded songs are deleted.",
    "🗑 Sí, eliminar": "🗑 Yes, delete",
    "Eliminar esta lista": "Delete this list",
    "Marca a la izquierda una o varias listas para verlas aquí.": "Tick one or more lists on the left to see them here.",
    "Ningún tema coincide con la búsqueda.": "No track matches the search.",
    "Cargando…": "Loading…",
    "No hay listas en la carpeta.": "There are no lists in the folder.",
    "Agrupar por año": "Group by year",
    "Separa los temas por año (del más antiguo al más reciente), y dentro de cada año de la A a la Z": "Splits tracks by year (oldest first), and A–Z within each year",
    "Sin año": "No year",
    "Explorador de listas": "List explorer",
    "📚 Listas de la carpeta": "📚 Lists in the folder",
    "⬇ Descargar selección": "⬇ Download selection",
    "Quitar marcas": "Clear ticks",
    "Guarda los temas marcados como una lista nueva y los descarga": "Saves the ticked tracks as a new list and downloads them",
    "Marca los temas que quieras; la casilla de la cabecera marca o desmarca todos los que se ven.": "Tick the tracks you want; the header box ticks or unticks all visible ones.",
    "Marcar o desmarcar todos los temas que se ven": "Tick or untick all visible tracks",
    "Se guardan como una lista nueva en la carpeta de listas y empiezan a descargarse.": "They are saved as a new list in the lists folder and start downloading.",
    "Nombre de la lista": "List name",
    "Si lo dejas vacío se llamará": "If you leave it empty it will be called",
    "⬇ Guardar y descargar": "⬇ Save and download",
    "Quitar esta búsqueda de la lista (no borra el archivo descargado)": "Remove this search from the list (the downloaded file is not deleted)",
    "Para quitar búsquedas, cierra SoulDJ del todo y vuelve a abrirlo.": "To remove searches, close SoulDJ completely and open it again.",
    "Reproducir la primera versión descargada": "Play the first downloaded version",
    "Pausa / continuar": "Pause / resume",
    "🆕 Hay una versión nueva de SoulDJ. Reinicia para usarla (no se pierde nada).": "🆕 A new version of SoulDJ is installed. Restart to use it (nothing is lost).",
    "🔄 Reiniciar ahora": "🔄 Restart now",
    "🔄 Reiniciando SoulDJ…": "🔄 Restarting SoulDJ…",
    "No se ha podido reiniciar solo. Cierra SoulDJ y ábrelo de nuevo con iniciar_app.bat.": "It could not restart by itself. Close SoulDJ and open it again with iniciar_app.bat.",
    "▶ Buscar": "▶ Search", "↻ Repetir": "↻ Retry", "Buscar ahora": "Search now", "Pulsa para buscarla ahora": "Click to search it now",
    "Pulsa Intro tras cada tema para ir añadiendo. Se buscan de una en una, aparte de las listas, y cada búsqueda descarga sola su mejor versión (si no te convence, elige otra en Versiones). Se guarda en la carpeta de descargas con el nombre original del archivo.": "Press Enter after each track to keep adding. They are searched one at a time, separately from the lists, and each search downloads its best version by itself (if you don't like it, pick another under Versions). It is saved in the downloads folder with the file's original name.",
    "Ningún archivo coincide con todas las palabras: elige una versión de la lista": "No file matches all the words: pick a version from the list",
    "Ver búsquedas manuales": "See manual searches",
    "Reproductor": "Player", "Pulsa para saltar a ese punto": "Click to jump to that point",
    "✨ Ordenar nombres": "✨ Tidy names",
    "Pone nombres limpios a lo ya descargado: «Artista - Título (Versión)», sin números de pista ni guiones bajos": "Gives clean names to what's already downloaded: «Artist - Title (Version)», without track numbers or underscores",
    "Los nombres ya estaban limpios.": "The names were already clean.",
    "Esta función necesita reiniciar SoulDJ: pulsa 🔄 Reiniciar ahora.": "This feature needs SoulDJ to restart: press 🔄 Restart now.",
    "🔄 Buscar actualizaciones": "🔄 Check for updates", "Actualizar solo": "Update automatically", "Novedades": "What's new",
    "⬇ Actualizar ahora": "⬇ Update now", "↻ Reintentar": "↻ Retry", "Buscando…": "Checking…", "Tienes la última versión.": "You have the latest version.",
    "Hace falta reiniciar SoulDJ para usar esto.": "SoulDJ needs a restart to use this.",
    "Ocultar este aviso hasta la próxima versión": "Hide this notice until the next version",
    "A partir de ahora las versiones nuevas se instalan solas cuando SoulDJ no esté buscando ni descargando": "From now on new versions install themselves when SoulDJ is not searching or downloading",
    "📺 YouTube: pega el enlace de la lista": "📺 YouTube: paste the playlist link",
    "Sin marcador ni Chrome: vale cualquier lista pública de youtube.com o music.youtube.com (el enlace lleva «list=…»). Saca artista, título y año del nombre de cada vídeo.": "No bookmark or Chrome needed: any public playlist from youtube.com or music.youtube.com works (the link has «list=…»). Artist, title and year are taken from each video's name.",
    "Leyendo la lista de YouTube… (las listas largas tardan unos segundos)": "Reading the YouTube playlist… (long lists take a few seconds)",
    "Importar": "Import", "Nombre (opcional)": "Name (optional)",
    "Abrir la carpeta donde está el archivo": "Open the folder where the file is",
    "Ver la carpeta del usuario de Soulseek de donde viene el tema, para bajar más cosas de ahí": "See the Soulseek user's folder this track came from, to download more from it",
    "➕ Carpeta del usuario en Soulseek": "➕ User's folder on Soulseek", "⏳ Leyendo la carpeta en Soulseek… (puede tardar un poco)": "⏳ Reading the folder on Soulseek… (may take a moment)",
    "⬇ Descargar marcados": "⬇ Download ticked", "Cerrar": "Close", "✓ ya lo tienes": "✓ already have it",
    "ver log": "view log", "Ver log": "View log", "Buscar a mano": "Search manually", "📄 Log de Sockseek": "📄 Sockseek log", "Cerrar": "Close", "Cargando…": "Loading…", "No se pudo leer el log.": "Couldn't read the log.",
    "Ese log ya no existe (los logs se van borrando).": "That log no longer exists (old logs are deleted).",
    "Código 1 = Sockseek terminó sin conseguirlo. Casi siempre es que nadie compartía esa canción con ese nombre, que Soulseek no respondió a tiempo o que se cortó la conexión. Prueba la búsqueda manual con otro texto (sin «feat.», sin paréntesis…). El log tiene el detalle.": "Code 1 = Sockseek finished without success. It almost always means nobody was sharing that song under that name, Soulseek didn't answer in time or the connection dropped. Try a manual search with different text (no \"feat.\", no brackets…). The log has the details.",
    "El usuario que comparte la canción tiene su cola de subidas llena. SoulDJ se queda esperando su turno (con la cuenta de espera, si está disponible) y lo reintenta solo; mientras, sigue con el resto.": "The user sharing the song has a full upload queue. SoulDJ waits for its turn (with the waiting account, if available) and retries on its own; meanwhile it carries on with the rest.",
    "La descarga desde ese usuario no salió bien. SoulDJ prueba automáticamente con la siguiente mejor copia.": "The download from that user failed. SoulDJ automatically tries the next best copy.",
    "Soulseek no devolvió ningún archivo para esta búsqueda. Prueba la búsqueda manual con otro texto.": "Soulseek returned no files for this search. Try a manual search with different text.",
    // cabecera, pestañas, pie
    "SoulDJ · Descargas Soulseek": "SoulDJ · Soulseek downloads",
    "Origen de las pistas": "Track sources", "Área de descargas": "Downloads",
    "💛 Donar": "💛 Donate", "Versión, autoría y contacto": "Version, credits and contact", "Apoya el proyecto": "Support the project",
    // información y donaciones
    "Versión —": "Version —", "Versión": "Version", "Autoría": "Author", "Contacto": "Contact", "Código": "Source code", "Basado en": "Built on",
    "Para dudas, errores o ideas, escribe al correo de contacto o abre una incidencia en GitHub. Descarga solo música que tengas derecho a descargar.":
      "For questions, bugs or ideas, email the contact address or open an issue on GitHub. Only download music you have the right to download.",
    "Cerrar": "Close", "💛 Apoya SoulDJ": "💛 Support SoulDJ",
    "SoulDJ es gratuito. Si te ahorra horas de búsqueda, puedes invitarme a algo para que siga mejorándolo.":
      "SoulDJ is free. If it saves you hours of digging, you can buy me a coffee so I keep improving it.",
    "Importe sugerido": "Suggested amount",
    "Se abre mi página de Buy Me a Coffee, donde eliges el importe y pagas con tarjeta, Apple Pay o Google Pay.":
      "This opens my Buy Me a Coffee page, where you choose the amount and pay by card, Apple Pay or Google Pay.",
    "Ahora no": "Not now", "☕ Invítame a un café": "☕ Buy me a coffee",
    // inicio de sesión en Claude
    "🤖 Inicia sesión en Claude": "🤖 Sign in to Claude",
    "Para que Claude genere las listas, Claude Code necesita tu cuenta de Claude (Pro o Max). Solo hay que hacerlo una vez.":
      "To let Claude build your lists, Claude Code needs your Claude account (Pro or Max). You only need to do this once.",
    "Pulsa": "Click", "Iniciar sesión": "Sign in", ": se abre una ventana negra y después tu navegador.": ": a console window opens, then your browser.",
    "Entra con tu cuenta de Claude y pulsa": "Sign in with your Claude account and click", "Autorizar": "Authorize",
    "Vuelve aquí: esta ventana se cierra sola en cuanto detecte la sesión.": "Come back here: this dialog closes by itself as soon as the session is detected.",
    "Cancelar": "Cancel", "↻ Ya he iniciado sesión": "↻ I've signed in",
    "esperando a que inicies sesión…": "waiting for you to sign in…",
    "Todavía no detecto la sesión. Pulsa Iniciar sesión.": "No session detected yet. Click Sign in.",
    // cuenta de Soulseek
    "🔑 Tu cuenta de Soulseek": "🔑 Your Soulseek account",
    "SoulDJ se conecta a Soulseek con esta cuenta. Si el usuario no existe, Soulseek lo crea automáticamente la primera vez que entras. Se recomienda una cuenta solo para SoulDJ, distinta de la que usas en el programa de Soulseek.":
      "SoulDJ connects to Soulseek with this account. If the user doesn't exist, Soulseek creates it automatically the first time you log in. Use an account just for SoulDJ, different from the one in your Soulseek client.",
    "Usuario": "Username", "Contraseña": "Password", "🎲 Generar usuario y contraseña": "🎲 Generate username and password",
    "Probar conexión": "Test connection", "Guardar": "Save", "Se guarda solo en tu PC, en": "Stored only on your computer, in",
    "Cuenta configurada. Escribe una contraseña nueva solo si quieres cambiarla.": "Account configured. Type a new password only if you want to change it.",
    "Datos generados. Apúntalos en un sitio seguro y pulsa Guardar.": "Credentials generated. Write them down somewhere safe and click Save.",
    "Conectando con Soulseek…": "Connecting to Soulseek…", "👤 Conectar Soulseek": "👤 Connect Soulseek",
    "Usuario no válido: de 3 a 30 caracteres, sin espacios.": "Invalid username: 3 to 30 characters, no spaces.",
    "Contraseña demasiado corta (mínimo 4 caracteres).": "Password too short (at least 4 characters).",
    "Espera a que terminen las descargas para probar la conexión.": "Wait for downloads to finish before testing the connection.",
    // origen
    "IA · Lista de éxitos": "AI · Hit list", "Estilo, años y ejemplos; Claude investiga y crea la lista": "Style, years and examples; Claude researches and builds the list",
    "Playlist": "Playlist", "Búsqueda manual": "Manual search", "Busca un tema concreto en Soulseek": "Look up a specific track on Soulseek",
    "Pegar lista / CSV": "Paste list / CSV", "Texto \"Artista - Título\", CSV o PDF de playlists": "\"Artist - Title\" text, CSV or playlist PDF",
    "🤖 ¿Qué quieres buscar?": "🤖 What are you looking for?", "Estilo / tipo de música": "Style / kind of music",
    "Año inicial": "First year", "Año final": "Last year", "Resultados por año": "Tracks per year",
    "Ejemplo 1": "Example 1", "Ejemplo 2": "Example 2", "Ejemplo 3": "Example 3",
    "Nombre de la lista (opcional)": "List name (optional)", "Notas (opcional)": "Notes (optional)", "Crear petición": "Create request",
    "Al crearla, pulsa": "Once created, click", "⚡ Generar con Claude": "⚡ Generate with Claude",
    "en la lista de peticiones: Claude Code investiga los éxitos y deja la lista en": "in the request list: Claude Code researches the hits and saves the list in",
    ". También puedes abrir Claude y escribir": ". You can also open Claude and type",
    "Escribe el estilo": "Type the style", "No puede ser anterior al año inicial": "Can't be earlier than the first year",
    "p. ej. música comercial latina, tech house...": "e.g. Latin commercial, tech house...", "p. ej. un artista": "e.g. an artist",
    "otro artista o tema": "another artist or track", "otro más (opcional)": "one more (optional)", "se genera solo": "generated automatically",
    "p. ej. solo España, sin temas en inglés, incluir remixes conocidos...": "e.g. only Spain, no English songs, include well-known remixes...",
    "Estado de la IA (Claude Code)": "AI status (Claude Code)", "Comprobando…": "Checking…", "↻ Comprobar": "↻ Check", "Instalar skill": "Install skill",
    "Usar esta ruta": "Use this path",
    "Ojo: la app de escritorio de Claude (chat) no es lo mismo que Claude Code. SoulDJ necesita Claude Code, que se instala con el comando de abajo. Para saber dónde está, abre PowerShell y escribe":
      "Note: the Claude desktop (chat) app is not the same as Claude Code. SoulDJ needs Claude Code, which you install with the command below. To find where it is, open PowerShell and type",
    "Cómo configurarlo a mano": "How to set it up manually", "Instala Claude Code: abre": "Install Claude Code: open", "y ejecuta": "and run",
    "Abre una terminal nueva, escribe": "Open a new terminal, type",
    "e inicia sesión con tu cuenta de Claude (Pro o Max) la primera vez.": "and sign in with your Claude account (Pro or Max) the first time.",
    "aquí arriba (copia la skill": "above (copies the skill", "a": "to",
    ". Con todo en verde, el botón ⚡ de cada petición genera la lista solo.": ". With everything green, each request's ⚡ button builds the list by itself.",
    "El instalador de SoulDJ hace estos pasos por ti si marcas las casillas de Claude Code y de la skill.": "The SoulDJ installer does these steps for you if you tick the Claude Code and skill options.",
    "Peticiones": "Requests", "Ruta de claude.exe (p. ej. C:\\Users\\tu_usuario\\.local\\bin\\claude.exe)": "Path to claude.exe (e.g. C:\\Users\\your_user\\.local\\bin\\claude.exe)",
    "Claude Code no encontrado": "Claude Code not found", "instálalo (ver abajo) o indica dónde está el ejecutable": "install it (see below) or point to the executable",
    "Sin sesión en Claude Code": "Not signed in to Claude Code", "inicia sesión": "sign in",
    "Skill souldj-listas instalada": "souldj-listas skill installed", "Skill souldj-listas sin instalar": "souldj-listas skill not installed",
    "pulsa Instalar skill": "click Install skill", "reinstala SoulDJ": "reinstall SoulDJ", "Skill instalada ✔": "Skill installed ✔",
    "Buscando Claude Code en este PC (puede tardar unos segundos)…": "Looking for Claude Code on this computer (may take a few seconds)…",
    "No encuentro Claude Code en este PC.": "Claude Code wasn't found on this computer.", "No encuentro Claude Code. Instálalo primero.": "Claude Code wasn't found. Install it first.",
    "Falta instalar la skill souldj-listas.": "The souldj-listas skill isn't installed.", "No has iniciado sesión en Claude Code.": "You're not signed in to Claude Code.",
    "No existe la petición.": "That request doesn't exist.", "Ya se está generando.": "It's already being generated.",
    "Abre una terminal y ejecuta: claude auth login": "Open a terminal and run: claude auth login",
    "Aún no hay peticiones.": "No requests yet.", "✔ lista creada": "✔ list created", "pendiente": "pending", "Abrir en Descargas →": "Open in Downloads →",
    "Borrar petición": "Delete request", "Configura Claude Code abajo": "Set up Claude Code below", "Resumen de Claude": "Claude's summary",
    "Escribe el estilo de música.": "Type the music style.", "Años y resultados por año deben ser números.": "Years and tracks per year must be numbers.",
    "El año inicial no puede ser posterior al final.": "The first year can't be after the last one.", "Resultados por año: entre 1 y 100.": "Tracks per year: between 1 and 100.",
    "Claude tardó más de una hora; se ha cancelado.": "Claude took more than an hour; cancelled.",
    // generar lista con IA
    "🤖 ¿Qué lista quieres?": "🤖 What list do you want?", "Notas para Claude": "Notes for Claude", "✨ Generar lista": "✨ Generate list",
    "Se activa cuando la lista está creada": "Enabled once the list is created",
    "Rellena el formulario y pulsa ✨ Generar lista. Claude Code buscará los éxitos de cada año y creará la lista; tarda unos minutos.":
      "Fill in the form and click ✨ Generate list. Claude Code will look up each year's hits and build the list; it takes a few minutes.",
    "Listas generadas anteriormente": "Previously generated lists", "sin generar": "not generated", "✨ Generar": "✨ Generate",
    "Configura Claude Code arriba": "Set up Claude Code above", "· Completa el estado de la IA (arriba) para poder generar": "· Complete the AI status (above) to generate",
    ". Con todo en verde se activa": ". With everything green,", "✔ lista creada": "✔ list created",
    "› Lista lista: pulsa ➕ Añadir a descargas": "› List ready: click ➕ Add to Downloads",
    "✖ Claude Code no tiene la sesión iniciada": "✖ Claude Code isn't signed in", "✖ No se pudo generar la lista": "✖ The list couldn't be generated",
    // playlists (marcador)
    "Marcador (todos los servicios)": "Bookmarklet (all services)", "Amazon Music: alternativas": "Amazon Music: alternatives",
    "Sin API ni Premium:": "No API or Premium needed:",
    "se lee directamente la página de la playlist con un botón para tu barra de marcadores. El mismo botón funciona en":
      "the playlist page is read directly with a button for your bookmarks bar. The same button works on",
    "Spotify, Amazon Music, Deezer, YouTube Music, Apple Music, SoundCloud, Tidal, Beatport, Billboard y 1001Tracklists": "Spotify, Amazon Music, Deezer, YouTube Music, Apple Music, SoundCloud, Tidal, Beatport, Billboard and 1001Tracklists",
    "Arrastra este botón a la barra de marcadores de Chrome (si no la ves:": "Drag this button to Chrome's bookmarks bar (if you don't see it:",
    "Ctrl+Mayús+B": "Ctrl+Shift+B", "Arrástralo a la barra de marcadores": "Drag it to the bookmarks bar",
    "Abre la playlist o el álbum en la web del servicio (open.spotify.com, music.amazon.es, deezer.com, music.youtube.com, music.apple.com, soundcloud.com, tidal.com, beatport.com o billboard.com) y espera a que cargue.":
      "Open the playlist or album on the service's website (open.spotify.com, music.amazon.com, deezer.com, music.youtube.com, music.apple.com, soundcloud.com, tidal.com, beatport.com or billboard.com) and wait for it to load.",
    "Pulsa el marcador: bajará solo por la lista y abrirá SoulDJ con los temas listos para revisar.": "Click the bookmark: it scrolls through the list and opens SoulDJ with the tracks ready to review.",
    "Método avanzado: importar por enlace con la API de Spotify": "Advanced: import by link with the Spotify API", "Importar": "Import", "⚙ Clave": "⚙ Key",
    "Necesita una clave de developer.spotify.com/dashboard (Create app, Redirect URI": "Needs a key from developer.spotify.com/dashboard (Create app, Redirect URI",
    ", Web API) y cuenta Premium. Pega aquí Client ID y Client Secret.": ", Web API) and a Premium account. Paste the Client ID and Client Secret here.",
    "Amazon Music no tiene API, así que se lee directamente de la página con un botón para tu barra de marcadores:": "Amazon Music has no API, so the page is read directly with a button for your bookmarks bar:",
    "Abre en Chrome la página de Amazon Music que quieras: una playlist, un álbum o las canciones de un artista.": "Open the Amazon Music page you want in Chrome: a playlist, an album or an artist's songs.",
    "Pulsa el marcador. Bajará solo por la página para cargar todos los temas y abrirá SoulDJ con la lista lista para revisar.": "Click the bookmark. It scrolls the page to load every track and opens SoulDJ with the list ready to review.",
    "Tiene que estar abierto SoulDJ (esta ventana negra) mientras lo usas. Alternativa: exportar a CSV en tunemymusic.com y cargarlo en 📋 Pegar lista / CSV.":
      "SoulDJ has to be running while you use it. Alternative: export to CSV on tunemymusic.com and load it in 📋 Paste list / CSV.",
    "Nombre (opcional)": "Name (optional)", "https://open.spotify.com/playlist/... (o un álbum)": "https://open.spotify.com/playlist/... (or an album)",
    "Clave configurada ✔": "Key configured ✔", "Sin configurar": "Not configured", "Leyendo la lista de Spotify…": "Reading the Spotify list…",
    "El marcador funciona en Spotify, Amazon Music, Deezer, YouTube Music, Apple Music, SoundCloud, Tidal, Beatport, Billboard y 1001Tracklists.": "The bookmarklet works on Spotify, Amazon Music, Deezer, YouTube Music, Apple Music, SoundCloud, Tidal, Beatport, Billboard and 1001Tracklists.",
    "Falta configurar la clave de Spotify (botón ⚙ Spotify).": "The Spotify key isn't set up (⚙ Key button).",
    "No reconozco el enlace. Usa un enlace de playlist o álbum de open.spotify.com": "Unrecognized link. Use a playlist or album link from open.spotify.com",
    "La lista está vacía o es privada.": "The list is empty or private.",
    // búsqueda manual
    "🔎 Buscar en Soulseek": "🔎 Search Soulseek", "Buscar": "Search", "Limpiar resultados": "Clear results",
    "Se guarda en la carpeta de descargas con el nombre original del archivo que elijas.": "Saved to the downloads folder with the original name of the file you pick.",
    "Búsqueda": "Search", "Artista - Título (p. ej. Mau P - Drugs From Amsterdam)": "Artist - Title (e.g. Mau P - Drugs From Amsterdam)",
    "Escribe una búsqueda arriba.": "Type a search above.", "Escribe algo": "Type something",
    // pegar lista / PDF
    "📋 Pegar lista o cargar CSV": "📋 Paste a list or load a CSV", "Crear lista": "Create list", "Nombre de la lista": "List name",
    "No he encontrado temas en el texto.": "No tracks found in the text.",
    "📄 Importar PDF de playlists": "📄 Import playlist PDF",
    "Recupera tus playlists desde un PDF: guías exportadas de Traktor/Rekordbox (una playlist por apartado, con carpetas tipo": "Recover your playlists from a PDF: guides exported from Traktor/Rekordbox (one playlist per section, with folders like",
    ") o cualquier PDF con líneas «Artista - Título». Cada playlist se convierte en una lista y sus temas se descargan en": ") or any PDF with \"Artist - Title\" lines. Each playlist becomes a list and its tracks download into",
    "su carpeta": "its own folder", "(respetando las subcarpetas).": "(keeping the subfolders).",
    "Marcar todas": "Select all", "Ninguna": "None", "Añadir también al área de descargas": "Also add to Downloads", "Crear listas": "Create lists",
    "Filtrar playlists…": "Filter playlists…", "Marca al menos una playlist": "Select at least one playlist", "Creando listas": "Creating lists",
    " y añadiéndolas a descargas…": " and adding them to Downloads…", "SoulDJ no responde. ¿Está en marcha?": "SoulDJ isn't responding. Is it running?",
    "No he encontrado temas en ese PDF (¿es una imagen escaneada?).": "No tracks found in that PDF (is it a scanned image?).",
    "El PDF ya no está en memoria; vuelve a cargarlo.": "The PDF is no longer in memory; load it again.",
    // descargas
    "Lista": "List", "➕ Añadir a descargas": "➕ Add to Downloads", "Carpeta de listas": "Lists folder", "📁 Carpeta de listas": "📁 Lists folder", "Abre la carpeta donde se guardan las listas (CSV)": "Opens the folder where lists (CSV) are stored",
    "Vuelve a mostrar los temas ocultados con Limpiar completados": "Shows again the tracks hidden with Clear completed", "Carpeta de descargas": "Download folder",
    "Examinar…": "Browse…", "📁 Abrir descargas": "📁 Open downloads", "Carpeta con nombre de la lista": "Folder named after the list",
    "Subcarpetas por año": "Subfolders by year", "Bitrate mín.": "Min. bitrate", "Simultáneas": "Simultaneous",
    "— Sin reproducir —": "— Nothing playing —", "Pulsa ▶ en un tema descargado": "Click ▶ on a downloaded track",
    "⬇ Descargar originales": "⬇ Download originals", "🔎 Solo buscar versiones": "🔎 Only search versions", "↻ Reintentar fallidas": "↻ Retry failed",
    "🧹 Limpiar completados": "🧹 Clear completed", "Año de lanzamiento buscado automáticamente (iTunes / MusicBrainz) y guardado en las etiquetas": "Release year looked up automatically (iTunes / MusicBrainz) and saved to the tags", "🔎 Buscar a mano": "🔎 Search manually", "manual": "manual", "🔎 Buscar": "🔎 Search",
    "Busca este tema a mano con el texto que quieras; los resultados se añaden a sus versiones": "Search this track manually with any text; results are added to its versions",
    "Edita la búsqueda: quita palabras que sobren (p. ej. «(Remix)»), prueba otro nombre del artista o solo el título. Los resultados se añaden a las versiones de este tema marcados como": "Edit the search: remove extra words (e.g. \"(Remix)\"), try another artist name or just the title. Results are added to this track's versions tagged as",
    "y, al descargarlos, se guardan en su misma carpeta con su nombre.": "and, when downloaded, are saved in the same folder with its name.",
    "Escribe qué buscar": "Type what to search for", "Empezando la búsqueda…": "Starting the search…", "Descargando…": "Downloading…", "✔ Proceso terminado": "✔ All done",
    "Se están descargando los temas; el botón vuelve a azul cuando haya temas nuevos": "Tracks are downloading; the button turns blue again when there are new tracks",
    "No quedan temas por descargar": "Nothing left to download", "Busca y descarga la mejor versión original de los temas marcados (o de todos)": "Searches and downloads the best original version of the ticked tracks (or all of them)", "👁 Mostrar lista completa": "👁 Show full list",
    "Abrir música de tu equipo: elige un tema y se reproduce junto con el resto de su carpeta": "Open music from your computer: pick a track and it plays along with the rest of its folder",
    "Elige un tema en la ventana que se ha abierto…": "Pick a track in the window that just opened…",
    "📂 Reproducir carpeta": "📂 Play folder", "🎵 Reproducir archivo": "🎵 Play file",
    "Elige una carpeta y reproduce sus temas desde el primero": "Pick a folder and play its tracks from the first one",
    "Elige un archivo de audio concreto": "Pick a specific audio file", "Elige el archivo en la ventana que se ha abierto…": "Pick the file in the window that just opened…",
    "No hay archivos de audio en esa carpeta.": "There are no audio files in that folder.", "Idioma / Language": "Idioma / Language", "🎚 Analizar BPM/tono": "🎚 Analyze BPM/key", "■ Parar": "■ Stop",
    "Todos": "All", "Descargados": "Downloaded", "Pendientes": "Pending", "Sin original / error": "No original / error",
    "Todas las listas": "All lists", "✕ Quitar lista": "✕ Remove list", "Todos los años": "All years",
    "Se quedaron": "", "temas a medias la última vez.": "tracks were left unfinished last time.", "▶ Continuar donde lo dejé": "▶ Resume where I left off", "Descartar": "Discard",
    "Año": "Year", "Artista": "Artist", "Título": "Title", "Estado": "Status", "Archivo guardado": "Saved file", "BPM · Tono": "BPM · Key", "Valoración": "Rating", "Versiones": "Versions",
    "Original Mix o sin etiqueta → \"Artista - Título\". Otras versiones → \"Artista - Título (Ext Mix)\", \"(… Remix)\", etc. Preferencia: Extended → Original → sin etiqueta → Radio Edit. Si no marcas ninguno, se procesan todos.":
      "Original Mix or untagged → \"Artist - Title\". Other versions → \"Artist - Title (Ext Mix)\", \"(… Remix)\", etc. Preference: Extended → Original → untagged → Radio Edit. If none is ticked, all are processed.",
    "Añade la lista a la zona de descargas sin quitar las que ya hay": "Adds the list to Downloads without removing the ones already there",
    "Abre la carpeta de descargas en el Explorador": "Opens the download folder", "Crea una carpeta con el nombre de la lista dentro de la carpeta de descargas": "Creates a folder named after the list inside the download folder",
    "Si también está marcada la carpeta de lista, los años van dentro de ella": "If the list folder is also ticked, years go inside it",
    "Anterior": "Previous", "Play / Pausa": "Play / Pause", "Siguiente": "Next", "Oculta de la tabla los temas ya descargados": "Hides downloaded tracks from the table",
    "Analiza BPM y tono de los temas descargados que aún no lo tienen": "Analyzes BPM and key of downloaded tracks that don't have it yet",
    "Vacía la cola y detiene las búsquedas y descargas en marcha": "Empties the queue and stops searches and downloads in progress",
    "Quita esta lista de la zona de descargas (no borra archivos)": "Removes this list from Downloads (doesn't delete files)",
    "(no hay CSV en la carpeta listas)": "(no CSV in the lists folder)", "Elige una lista y pulsa \"Añadir a descargas\".": "Pick a list and click \"Add to Downloads\".",
    "Sin listas en descargas": "No lists in Downloads", "Elige la carpeta en la ventana que se ha abierto…": "Pick the folder in the window that just opened…",
    "No se pudo abrir el selector: escribe la ruta a mano": "Couldn't open the picker: type the path", "esperando al usuario…": "waiting for the user…",
    "No se puede reproducir este archivo en el navegador (p. ej. AIFF)": "This file can't be played in the browser (e.g. AIFF)",
    "Esa lista tiene temas en cola o descargando; párala antes de quitarla.": "That list has tracks queued or downloading; stop it before removing it.",
    "Trabajando...": "Working...", "Listo": "Ready",
    // estados de los temas
    "buscando": "searching", "encontrado": "found", "en cola": "queued", "descargando": "downloading", "descargado": "downloaded",
    "error": "error", "no encontrado": "not found", "solo versiones": "versions only", "esperando cola": "waiting in queue", "analizando": "analyzing",
    // versiones
    "Extended mix": "Extended mix", "Original mix": "Original mix", "Radio edit": "Radio edit", "Remix / Rework": "Remix / Rework",
    "Sin etiqueta (original)": "Untagged (original)", "DJ pool (intro/clean...)": "DJ pool (intro/clean...)", "Descargar": "Download",
    "Sin resultados": "No results", "No hay versión original; elige una de la lista": "No original version; pick one from the list",
    "No encuentro copias de esa versión; pulsa ↻ para buscar de nuevo.": "No copies of that version found; click ↻ to search again.",
    "Espera en cola cancelada (pulsa ↻ para reintentar).": "Queue wait cancelled (click ↻ to retry).",
    "el usuario tiene la cola llena (Too many files)": "the user's queue is full (Too many files)", "el usuario ya no comparte ese archivo": "the user no longer shares that file",
    "no se pudo conectar con el usuario": "couldn't connect to the user", "la descarga se quedó parada (usuario lento)": "the download stalled (slow user)",
    "tiempo de espera agotado": "timed out", "el usuario canceló la transferencia": "the user cancelled the transfer", "falló la descarga (ver logs)": "download failed (see logs)",
    // instalar como app / salida
    "SoulDJ instalado como aplicación ✔ — la próxima vez se abrirá así": "SoulDJ installed as an app ✔ — it will open like this next time",
    "Ya puedes cerrar esta ventana.": "You can close this window now.",
  };

  // Textos con datos variables: [expresión, traducción]
  const EN_RX = [
    [/^Mira cómo van las descargas y contrólalas \(descargar, parar, reintentar\) desde el móvil, conectado a la$/, "See how downloads are going and control them (download, stop, retry) from your phone, connected to the"],
    [/^misma Wi-Fi$/, "same Wi-Fi"], [/^que este ordenador\.$/, "as this computer."],
    [/^⬇ ([\d.]+ [KM]B\/s) · (\d+) temas?$/, (m, s, n) => `⬇ ${s} · ${n} track${n==="1"?"":"s"}`],
    [/^✔ Estás en una ventana normal de Google Chrome: arrastra el botón verde a la barra de marcadores \(si no la ves:$/, "✔ You're in a normal Google Chrome window: drag the green button to the bookmarks bar (if you can't see it:"],
    [/^⏸ Soulseek no responde: SoulDJ espera y reintenta a las (\d\d:\d\d)(.*)$/, "⏸ Soulseek isn't responding: SoulDJ waits and retries at $1$2"],
    [/^Soulseek no responde: SoulDJ espera y reintenta a las (\d\d:\d\d)\.$/, "Soulseek isn't responding: SoulDJ waits and retries at $1."],
    [/^✖ No se pudo conectar con el servidor de Soulseek \(no responde ahora mismo\)\. Vuelve a intentarlo en un rato\. Soulseek no responde: SoulDJ espera y reintenta a las (\d\d:\d\d)\.$/, "✖ Couldn't connect to the Soulseek server (it isn't responding right now). SoulDJ retries at $1."],
    [/^✖ No se pudo conectar con el servidor de Soulseek \(no responde ahora mismo\)\. Vuelve a intentarlo en un rato\.$/, "✖ Couldn't connect to the Soulseek server (it isn't responding right now). Try again in a while."],
    [/^✔ Renombrado a (.+)$/, "✔ Renamed to $1"],
    [/^No se pudo renombrar \(¿se está reproduciendo o lo tiene abierto otro programa\?\): (.*)$/, "Couldn't rename (is it playing or open in another program?): $1"],
    [/^descargadas (\d+) versiones$/, "$1 versions downloaded"],
    [/^Búsqueda manual: los (\d+) resultados de «(.+)» ya estaban en las versiones del tema\.$/, "Manual search: the $1 results for \"$2\" were already in the track's versions."],
    [/^ℹ Los (\d+) resultados de «(.+)» ya estaban en las versiones del tema \(marcados como manual\)\. Prueba otro texto si buscas algo distinto\.$/, "ℹ The $1 results for \"$2\" were already in the track's versions (tagged manual). Try different text if you're after something else."],
    [/^(\d+) resultados?$/, (m, n) => `${n} result${n==="1"?"":"s"}`],
    [/^Código (-?\d+) = Sockseek se cerró con un error\. Mira el log para ver el motivo exacto\.$/, "Code $1 = Sockseek closed with an error. Check the log for the exact reason."],
    [/^Todas las fuentes tienen la cola llena: SoulDJ se queda en la cola de (.+) con la cuenta de espera mientras sigue buscando y descargando lo demás\.$/, "Every source has a full queue: SoulDJ stays in $1's queue with the waiting account while it keeps searching and downloading the rest."],
    [/^En la cola de (.+) con la cuenta de espera \(intento (\d+), (.+)\)\. Sigue esperando\.$/, (m, u, n, why) => `In ${u}'s queue with the waiting account (attempt ${n}, ${tr(why)}). Still waiting.`],
    [/^La cuenta de búsqueda (.+) no pudo entrar; se busca con tu cuenta, por turnos\.$/, "The search account $1 couldn't log in; searches use your account, taking turns."],
    [/^La cuenta de espera (.+) no pudo entrar; las colas se esperan con tu cuenta\.$/, "The waiting account $1 couldn't log in; queues are waited on with your account."],
    [/^Para que nada se pise, SoulDJ usa además tres cuentas con tu misma contraseña:$/, "So nothing gets in the way, SoulDJ also uses three accounts with your same password:"],
    [/^La cuenta de búsquedas manuales (.+) no pudo entrar; se usa la de búsquedas\.$/, "The manual search account $1 couldn't log in; the search account is used instead."],
    [/^Descargando (\d+) a la vez: (.*) · Buscando: (.*)$/, (m, n, a, b) => `Downloading ${n} at once: ${a} · Searching: ${b}`],
    [/^Descargando (\d+) a la vez: (.*) · Buscando a mano: (.*)$/, (m, n, a, b) => `Downloading ${n} at once: ${a} · Manual search: ${b}`],
    [/^Versión (.+)$/, "Version $1"],
    [/^Búsqueda manual: (\d+) resultados nuevos; elige una versión marcada como manual\.$/, "Manual search: $1 new results; pick a version tagged manual."],
    [/^Búsqueda manual sin resultados para «(.+)»\.$/, "No manual search results for «$1»."],
    [/^Buscando a mano: (.*)$/, "Searching manually: $1"],
    [/^Buscando «(.+)» en Soulseek… (\d+)s$/, "Searching «$1» on Soulseek… $2s"],
    [/^Empezando la búsqueda… (\d+)s$/, "Starting the search… $1s"],
    [/^✔ (\d+) resultados? nuevos?: los tienes en las versiones del tema, marcados como manual\.$/, "✔ $1 new result(s): they're in the track's versions, tagged manual."],
    [/^✖ Sin resultados para «(.+)»\. Prueba a cambiar el texto \(menos palabras, otro nombre del artista…\)\.$/, "✖ No results for «$1». Try changing the text (fewer words, another artist name…)."],
    [/^\((\d+) marcados\)$/, "($1 ticked)"],
    [/^\((\d+) de (\d+) marcados\)$/, "($1 of $2 ticked)"],
    [/^✔ Petición creada: (.+)$/, "✔ Request created: $1"],
    [/^› Creando petición(\.*\s*)$/, "› Creating request$1"],
    [/^› Generando lista con Claude(\.*\s*)(\d+:\d{2})$/, "› Generating list with Claude$1$2"],
    [/^✔ Lista generada en (\d+:\d{2})(.*)$/, "✔ List generated in $1$2"],
    [/^✔ (.+\.csv) · (\d+) temas$/, "✔ $1 · $2 tracks"],
    [/^· (Buscando en la web|Leyendo|Escribiendo|Revisando archivos|Usando la skill|Leyendo la petición y preparando la búsqueda)(.*)$/, (m, a, b) => "· " + ({"Buscando en la web": "Searching the web", "Leyendo": "Reading", "Escribiendo": "Writing", "Revisando archivos": "Checking files", "Usando la skill": "Using the skill", "Leyendo la petición y preparando la búsqueda": "Reading the request and preparing the search"}[a]) + b],

    [/^→ (.*)$/, (m, p) => "→ " + p.replace("<año>", "<year>").replace("<nombre de cada lista>", "<each list name>")],
    [/^Vuelve a mostrar los (\d+) temas ocultados con Limpiar completados$/, "Shows again the $1 tracks hidden with Clear completed"],
    [/^📂 (.+?)(?: · (\d+)\/(\d+))?(?: · ([A-Z0-9]+))?$/, (m, f, i, n, e) => `📂 ${f}${i ? ` · ${i}/${n}` : ""}${e ? " · " + e : ""}`],
    [/^(\d+) de (\d+) playlists marcadas · (.+) temas$/, "$1 of $2 playlists selected · $3 tracks"],
    [/^✔ (\d+) playlists · (.+) temas$/, "✔ $1 playlists · $2 tracks"],
    [/^en «(.+)»$/, "in «$1»"],
    [/^Leyendo el PDF… (\d+)s$/, "Reading the PDF… $1s"],
    [/^· puede tardar unos segundos si es grande$/, "· may take a few seconds if it's large"],
    [/^· la primera vez también instala el lector de PDF, espera un poco más$/, "· the first time it also installs the PDF reader, please wait a bit longer"],
    [/^✔ (\d+) listas creadas en la carpeta listas$/, "✔ $1 lists created in the lists folder"],
    [/^(\d+) listas del PDF añadidas a descargas$/, "$1 lists from the PDF added to Downloads"],
    [/^(\d+) temas?$/, "$1 tracks"], [/^(\d+) temas \(de (\d+)\)$/, "$1 tracks (of $2)"],
    [/^✔ (\d+) temas leídos de (.+)\. Revisa el nombre y pulsa "Crear lista"\.$/, "✔ $1 tracks read from $2. Check the name and click \"Create list\"."],
    [/^✔ (\d+) temas leídos de (.+)\. Revisa el nombre y pulsa "Crear lista"\. Si la lista tiene más páginas, pulsa el marcador en cada una y se irán sumando aquí\.$/, "✔ $1 tracks read from $2. Check the name and click \"Create list\". If the list has more pages, click the bookmarklet on each one and they'll add up here."],
    [/^✔ (\d+) temas nuevos de (.+) añadidos a los (\d+) que ya había \((\d+) en total\)\. Sigue con la página siguiente o pulsa "Crear lista"\.$/, "✔ $1 new tracks from $2 added to the $3 already there ($4 in total). Go on with the next page or click \"Create list\"."],
    [/^✔ (\d+) temas importados en (.+)$/, "✔ $1 tracks imported into $2"], [/^✔ (\d+) temas en (.+)$/, "✔ $1 tracks in $2"],
    [/^Son (\d+) temas; máximo 1000$/, "That's $1 tracks; maximum 1000"],
    [/^(\d+) años? × (\d+) = (\d+) temas$/, "$1 year(s) × $2 = $3 tracks"],
    [/^Claude Code instalado(.*)$/, "Claude Code installed$1"], [/^Sesión iniciada en Claude Code(.*)$/, "Signed in to Claude Code$1"],
    [/^He buscado en: (.*)$/, "Searched in: $1"],
    [/^generando… (\d+)s$/, "generating… $1s"],
    [/^· (\d{4})–(\d{4}) · (\d+)\/año · ejemplos: (.*)$/, "· $1–$2 · $3/year · examples: $4"],
    [/^Petición creada\. Ahora dile a Claude:$/, "Request created. Now tell Claude:"], [/^"genera la petición"$/, "\"generate the request\""], [/^→ creará$/, "→ it will create"],
    [/^«(.+)» añadida a descargas · (\d+) listas?$/, "«$1» added to Downloads · $2 list(s)"],
    [/^¿Quitar «(.+)» de la zona de descargas\? No se borra ningún archivo y puedes volver a añadirla cuando quieras\.$/, "Remove «$1» from Downloads? No files are deleted and you can add it back any time."],
    [/^(\d+) temas? marcados?\.$/, "$1 ticked track(s)."],
    [/^«(.+)» guardada y descargándose \((\d+) temas\)$/, "«$1» saved and downloading ($2 tracks)"],
    [/^➕ Añadir «(.+)» a la búsqueda manual$/, "➕ Add «$1» to manual search"],
    [/^✔ «(.+)» añadida a la búsqueda manual: se busca y se descarga sola\.$/, "✔ «$1» added to manual search: it is searched and downloaded automatically."],
    [/^(\d+) archivos? renombrados?(.*)$/, "$1 file(s) renamed$2"],
    [/^🆕 Hay una versión nueva: SoulDJ (.+)\.$/, "🆕 A new version is out: SoulDJ $1."],
    [/^⬇ Descargando SoulDJ (.+)… (\d+)%$/, "⬇ Downloading SoulDJ $1… $2%"],
    [/^⚙ Instalando SoulDJ (.+): se cerrará y se abrirá solo en unos segundos…$/, "⚙ Installing SoulDJ $1: it will close and reopen by itself in a few seconds…"],
    [/^⚠ No se pudo actualizar solo \((.*)\)\. Puedes descargarla a mano en Novedades\.$/, "⚠ Could not update automatically ($1). You can download it manually from What's new."],
    [/^Hay una versión nueva: (.+)$/, "A new version is out: $1"],
    [/^(\d+) temas? añadidos? a la búsqueda manual para descargar$/, "$1 track(s) added to manual search to download"],
    [/^⬇ Descargar marcados \((\d+)\)$/, "⬇ Download ticked ($1)"],
    [/^Todos \((\d+)\)$/, "All ($1)"],
    [/^(\d+) de (\d+) temas$/, "$1 of $2 tracks"],
    [/^(\d+) temas \((\d+) repetidos unidos\)$/, "$1 tracks ($2 duplicates merged)"],
    [/^«(.+)» eliminada \(está en la Papelera de la carpeta de listas\)\.$/, "«$1» deleted (it is in the Papelera folder inside the lists folder)."],
    [/^(\d+) listas? añadidas? a descargas$/, "$1 list(s) added to Downloads"],
    [/^¿Quitar las (\d+) listas de la zona de descargas\? Se cancelan sus temas en cola y la zona queda vacía\. No se borra ningún archivo y puedes volver a añadirlas cuando quieras\.$/, "Remove all $1 lists from Downloads? Their queued tracks are cancelled and the area is left empty. No files are deleted and you can add them back any time."],
    [/^¿Quitar «(.+)» de la zona de descargas\? Se cancelan sus temas en cola\. No se borra ningún archivo y puedes volver a añadirla cuando quieras\.$/, "Remove «$1» from Downloads? Its queued tracks are cancelled. No files are deleted and you can add it back any time."],
    [/^«(.+)» quitada de la zona de descargas\.$/, "«$1» removed from Downloads."],
    [/^(\d+) temas en cola para reintentar$/, "$1 tracks queued for retry"], [/^(\d+) temas reanudados$/, "$1 tracks resumed"],
    [/^(\d+) completados ocultados$/, "$1 completed hidden"], [/^(\d+) temas en cola para analizar BPM y tono$/, "$1 tracks queued for BPM and key analysis"],
    [/^Valoración guardada en la app, pero no en el archivo: (.*)$/, "Rating saved in the app but not in the file: $1"],
    [/^([▾▸]) (\d+) versi(ón|ones)(.*)$/, (m, a, n, s, rest) => `${a} ${n} version${n === "1" ? "" : "s"}${rest.replace(/(\d+) alt\./, "$1 alt.")}`],
    [/^Descargados:$/, "Downloaded:"], [/^En marcha: (\d+)$/, "In progress: $1"], [/^Pendientes: (-?\d+)$/, "Pending: $1"],
    [/^Sin original \/ error:$/, "No original / error:"], [/^Total: (\d+)(.*)$/, "Total: $1$2"],
    [/^(\d+) fuentes?$/, (m, n) => `${n} source${n === "1" ? "" : "s"}`],
    [/^Listo · (\d+) listas$/, "Ready · $1 lists"], [/^Listo · (.+)$/, "Ready · $1"],
    [/^Descargando (\d+) a la vez: (.*)$/, "Downloading $1 at once: $2"], [/^Buscando: (.*)$/, "Searching: $1"],
    [/^(.*) · (\d+) en cola(.*)$/, (m, a, n, b) => `${tr(a)} · ${n} queued${tr(b)}`],
    [/^ · 🎚 analizando(?: \((\d+) en cola\))?$/, (m, n) => ` · 🎚 analyzing${n ? ` (${n} queued)` : ""}`],
    [/^Falló con (.+?): (.+?)\.(.*)$/, (m, u, why, rest) => `Failed with ${u}: ${tr(why)}.${tr(rest)}`],
    [/^\s*Probadas 6 fuentes; pulsa Reintentar más tarde o elige otra versión\.$/, " Tried 6 sources; click Retry later or pick another version."],
    [/^\s*Probadas 6 copias de esa versión\.$/, " Tried 6 copies of that version."],
    [/^\s*Han fallado todas las fuentes de la versión original; pulsa ↻ para reintentar o elige otra versión\.$/, " Every source of the original failed; click ↻ to retry or pick another version."],
    [/^Todas las fuentes tienen la cola llena: SoulDJ esperará el turno de (.+) y lo reintentará cada (\d+) min cuando no haya otras descargas\.$/, "Every source has a full queue: SoulDJ will wait for $1's turn and retry every $2 min when nothing else is downloading."],
    [/^Esperando la cola de (.+) \(intento (\d+), (.+)\)\. Próximo intento en (\d+) min\.$/, (m, u, n, why, min) => `Waiting in ${u}'s queue (attempt ${n}, ${tr(why)}). Next attempt in ${min} min.`],
    [/^No pudo entrar en Soulseek: (.*)$/, "Couldn't log in to Soulseek: $1"], [/^Sockseek terminó con código (.+) \(ver logs\)$/, "Sockseek exited with code $1 (see logs)"],
    [/^Ya existe en la carpeta: (.*)$/, "Already in the folder: $1"],
    [/^No he podido leer el PDF: (.*)$/, "Couldn't read the PDF: $1"], [/^No existe ese archivo: (.*)$/, "That file doesn't exist: $1"],
    [/^El año inicial debe estar entre 1950 y (\d+)\.$/, "The first year must be between 1950 and $1."], [/^El año final debe estar entre 1950 y (\d+)\.$/, "The last year must be between 1950 and $1."],
    [/^Son demasiados temas \((\d+)\); máximo 1000 por petición\.$/, "Too many tracks ($1); maximum 1000 per request."],
    [/^No encuentro la skill en (.+) \(reinstala SoulDJ\)\.$/, "Skill not found in $1 (reinstall SoulDJ)."],
    [/^Spotify rechazó la clave \((.+)\)\. Revisa Client ID y Client Secret\.$/, "Spotify rejected the key ($1). Check the Client ID and Client Secret."],
    [/^Error de Spotify (.+)$/, "Spotify error $1"],
  ];

  const cache = new Map();
  function tr(s) {
    if (lang !== "en" || !s) return s;
    if (cache.has(s)) return cache.get(s);
    const m = s.match(/^(\s*)([\s\S]*?)(\s*)$/);
    const core = m[2];
    let out = core;
    if (Object.prototype.hasOwnProperty.call(EN, core)) out = EN[core];
    else {
      for (const [rx, rep] of EN_RX) {
        if (rx.test(core)) { out = core.replace(rx, rep); break; }
      }
    }
    const res = m[1] + out + m[3];
    if (cache.size > 20000) cache.clear();
    cache.set(s, res);
    return res;
  }

  const ATTRS = ["placeholder", "title"];
  const SKIP = new Set(["SCRIPT", "STYLE", "TEXTAREA", "CODE"]);
  function translateNode(n) {
    if (n.nodeType === 3) {
      const p = n.parentNode;
      if (!p || SKIP.has(p.nodeName) || p.isContentEditable) return;
      const v = n.nodeValue;
      if (!/[A-Za-zÁÉÍÓÚáéíóúñ]/.test(v)) return;
      const t = tr(v);
      if (t !== v) n.nodeValue = t;
    } else if (n.nodeType === 1) {
      if (SKIP.has(n.nodeName) && n.nodeName !== "TEXTAREA") return;
      for (const a of ATTRS) {
        const v = n.getAttribute && n.getAttribute(a);
        if (v) { const t = tr(v); if (t !== v) n.setAttribute(a, t); }
      }
      if (n.nodeName === "OPTION" && n.text) { const t = tr(n.text); if (t !== n.text) n.text = t; return; }
      for (let c = n.firstChild; c; c = c.nextSibling) translateNode(c);
    }
  }

  const NOTES_ES = "Usa los tops y listas de éxitos oficiales del estilo para cada año (Beatport, Billboard, PROMUSICAE, 1001Tracklists…), ordenados por popularidad.";
  const NOTES_EN = "Use the style's official top charts and hit lists for each year (Beatport, Billboard, PROMUSICAE, 1001Tracklists…), ordered by popularity.";
  let obs = null;
  function start() {
    if (lang !== "en") return;
    document.documentElement.lang = "en";
    document.title = tr(document.title);
    translateNode(document.body);
    const notas = document.getElementById("g_notas");
    if (notas && notas.value.trim() === NOTES_ES) notas.value = NOTES_EN;
    obs = new MutationObserver(muts => {
      for (const m of muts) {
        if (m.type === "characterData") translateNode(m.target);
        else if (m.type === "attributes") translateNode(m.target);
        else m.addedNodes.forEach(translateNode);
      }
    });
    obs.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
    // confirm() y alert() también se traducen
    const c = window.confirm.bind(window), al = window.alert.bind(window);
    window.confirm = s => c(tr(String(s)));
    window.alert = s => al(tr(String(s)));
  }

  window.I18N = {
    get lang() { return lang; },
    t: tr,
    set(l) { if (l === lang) return; try { localStorage.setItem(KEY, l); } catch (e) {} location.reload(); },
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
