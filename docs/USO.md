# Manual de uso

**Español** · [English](en/USAGE.md)

Abre SoulDJ desde el menú Inicio o el escritorio (Windows), Aplicaciones (macOS) o el menú de aplicaciones (Linux).
SoulDJ funciona sin consola y abre la interfaz en una ventana de aplicación maximizada (Chrome, Edge o Brave en modo
`--app`, sin pestañas ni barra de direcciones). Si no tienes ninguno, se abre en tu navegador normal; también puedes
entrar en `http://127.0.0.1:8765`.

**Idioma.** Las banderas 🇪🇸 / 🇬🇧 de la cabecera cambia la interfaz entre español e inglés (se recuerda). La
primera vez se elige según el idioma del sistema.

**Salir.** Cierra la ventana con la X: SoulDJ guarda el estado, para las descargas y se
cierra solo unos segundos después (si hay descargas en marcha, la ventana te pide confirmación). Lo que estuviera en
cola se puede continuar la próxima vez. Si abres SoulDJ cuando ya está en marcha, solo se abre su ventana. Para volver a la pestaña normal, pon `"ventana_app": false` en `app/config.json`.

**Instalar como aplicación.** En el menú de Chrome, *Enviar, guardar y compartir → Instalar página como aplicación*. SoulDJ tendrá icono propio, ventana sin barra de
direcciones y entrada en el menú Inicio. A partir de entonces, al arrancar SoulDJ se abre la aplicación instalada.
Si la abres con SoulDJ cerrado, la propia aplicación lo arranca (la primera vez Chrome pregunta si permites abrir
SoulDJ: marca «Permitir siempre»).

## Primer arranque: cuenta de Soulseek

Si no hay cuenta configurada, aparece la pantalla **🔑 Tu cuenta de Soulseek**:

- Escribe tu usuario y tu contraseña, o pulsa **🎲 Generar usuario y contraseña** para crear una cuenta nueva solo
  para SoulDJ. Soulseek crea la cuenta automáticamente la primera vez que alguien entra con un usuario que no existe.
- **Probar conexión** comprueba que Soulseek acepta los datos.
- **Guardar** los escribe en `sockseek.conf`.

Puedes cambiarla cuando quieras con el botón **👤** de la cabecera.

## Origen de las pistas

### 🤖 IA · Lista de éxitos

Arriba está el recuadro **Estado de la IA**: comprueba si Claude Code está instalado, si hay sesión iniciada y si la
skill está instalada, e incluye las instrucciones para configurarlo a mano. Hasta que las tres comprobaciones estén
en verde no se puede generar. Más detalles en [IA.md](IA.md).

1. Rellena estilo, año inicial y año final (entre 1950 y el año actual; el inicial no puede ser posterior al final),
   resultados por año (1–100, con un máximo de 1000 temas por petición) y hasta 3 ejemplos. Las **notas para Claude**
   vienen rellenas con el criterio por defecto (los tops y listas de éxitos oficiales del estilo de cada año);
   cámbialas si quieres otra cosa.
2. Pulsa **✨ Generar lista**. Debajo, el registro va mostrando el proceso: petición creada, *Generando lista con
   Claude……* con el tiempo y lo que Claude está haciendo en ese momento (qué busca en la web, qué página lee…).
3. Al terminar aparece *✔ Lista generada* con el número de temas y el coste estimado, y se activa en verde
   **➕ Añadir a descargas**, que la lleva directamente al área de descargas.

En **Listas generadas anteriormente** quedan las anteriores, con **➕ Añadir a descargas**, **✨ Generar** para las que
no se completaron y 🗑 para borrarlas. Si cierras la ventana mientras se genera, al volver se retoma el registro.

### 🎧 Playlist (marcador del navegador)

> **Solo funciona en Google Chrome**, en una ventana normal con la barra de marcadores. La ventana de aplicación de
> SoulDJ no la tiene: pulsa **🌐 Abrir SoulDJ en Chrome** en esta pestaña (o escribe `http://127.0.0.1:8765` en Chrome).
> Si no tienes Chrome, la pestaña te lo dice y enlaza a su descarga.

1. Arrastra el botón **📥 SoulDJ** a la barra de marcadores de Chrome. Si no ves la barra, pulsa `Ctrl+Mayús+B` (`⌘+Mayús+B` en Mac).
2. Abre una playlist o un álbum en la web de **Spotify, Amazon Music, Deezer, YouTube Music, Apple Music,
   SoundCloud, Tidal, Beatport, Billboard o 1001Tracklists** (tracklists de sesiones, temas de un artista y charts: si la lista tiene varias páginas, el marcador las lee todas; y si importas otra página con el mismo nombre de lista, sus temas se suman a los que ya había) (también las listas de fin de año de Billboard, que guardan el año de cada tema) y espera a que cargue.
3. Pulsa el marcador. Baja solo por la página, cuenta los temas y abre SoulDJ con la lista ya rellenada en
   **Pegar lista**, con el nombre de la playlist. Revisa y pulsa **Crear lista**.

No necesita API ni cuenta premium, y sirve también con las listas que generan las plataformas (Top 50, radios…).
Funciona mientras la página de cada servicio mantenga su estructura actual. Si un servicio cambia su web, el marcador
puede dejar de encontrar temas en él hasta que se actualice.

Dentro de "Método avanzado" sigue disponible la importación por API de Spotify, que necesita una clave de desarrollador.

### 🔎 Búsqueda manual

Escribe `Artista - Título` y pulsa Buscar. Verás las versiones encontradas y podrás descargar la que quieras. En este
modo el archivo se guarda con su **nombre original**.

### 📋 Pegar lista / CSV

Pega una línea por tema (`Artista - Título`; se quitan solos los números tipo "1." o "02 -") o carga un CSV.
Se reconocen las columnas habituales: `Artist`/`Artista`, `Title`/`Track Name`/`Título` y `Year`/`Release Date`.
Una columna `Folder`/`Carpeta` (ruta con `/`) hace que cada tema se guarde en esa carpeta.

### 📄 Importar PDF de playlists

En la misma pantalla, **Importar PDF de playlists** recupera playlists desde un PDF: guías exportadas de Traktor o
Rekordbox (cada playlist con su cabecera «PLAYLIST n / N PISTAS» y filas numeradas con BPM y duración) o cualquier PDF
con líneas «Artista - Título».

1. Elige el PDF. SoulDJ lo lee (un PDF de 600 páginas tarda unos 10 s) y muestra cada playlist con su número de temas.
2. Marca las que quieras (hay filtro y «Marcar todas / Ninguna») y pulsa **Crear listas**.
3. Se crea un CSV por playlist en `listas\` (`A-OLDies - Reco 2005.csv`) con la columna `Folder`, y si dejas marcado
   **Añadir también al área de descargas**, pasan directamente a descargas con «Carpeta con nombre de la lista»
   activada. Cada tema se descarga en `Descargas\A-OLDies\Reco 2005\` (y por año dentro, si lo tienes marcado; el
   año se toma del nombre de la playlist).

Las entradas se limpian para buscar mejor: se quitan BPM (`(125)`, `100 bpm`), tonos Camelot (`- 11B - 116`),
números de pista, webs y etiquetas de pools (`[quality-dance-music.com]`, `(www…)`), `(320 kbps)` y restos de nombres
de archivo; los textos en minúsculas pasan a «Tipo Título». La versión que tenías (p. ej. `(Funkymix)`) se mantiene,
así que SoulDJ busca exactamente esa versión.

## Área de descargas

### Panel superior

- **Lista**: elige un CSV de `listas\` y pulsa **➕ Añadir a descargas**. La lista se suma a las que ya hay (no las
  sustituye) y sus pistas pendientes quedan marcadas. Lo mismo pasa con las listas que llegan del marcador, de la IA o
  de «Pegar lista». Con más de una lista aparece un filtro **Todas las listas / <lista>**, cada tema indica su lista
  (📂) y se guarda en la carpeta de *su* lista. La vista muestra siempre todas las listas y, al añadir una, la tabla salta
  a su primera línea. **✕ Quitar lista** la saca de la zona de descargas sin borrar archivos
  (no se puede mientras tenga temas en cola). Al reabrir SoulDJ vuelven todas las listas que tenías.
- **📁 Carpeta de listas** abre la carpeta donde se guardan los CSV.
- **Carpeta de descargas**: escríbela o elígela con **Examinar…**. Debajo, **📁 Abrir descargas** la abre en el
  explorador de archivos y muestra la ruta donde se guardará cada tema.
- **Carpeta con nombre de la lista** y **Subcarpetas por año**: si marcas las dos, la estructura queda
  `Descargas\<lista>\<año>\`.
- **Bitrate mín.**: 320 por defecto. Los formatos sin pérdida (FLAC, WAV, AIFF) se aceptan siempre.
- **Simultáneas**: cuántas canciones bajan a la vez (1–5).

### Reproductor

A la derecha del panel: display con artista, título, versión, BPM, tono y formato; ⏮ ▶/❚❚ ⏭; barra de posición y
volumen. Cada versión descargada tiene su ▶ y un ✏️ para renombrar el archivo en la columna Versiones (si un tema tiene varias, el estado dice **descargadas N versiones** y puedes escucharlas todas). Anterior y siguiente siguen el orden y los filtros de la
tabla, y la barra espaciadora pausa.

- **📂** (junto a ⏭) abre música de tu equipo: eliges un tema de cualquier carpeta (también fuera de SoulDJ), se
  reproduce, y ⏮ y ⏭ recorren el resto de audios de esa carpeta y sus subcarpetas, en orden alfabético.

El navegador reproduce MP3, FLAC, WAV, M4A y OGG; AIFF normalmente no.

### Botones

| Botón | Acción |
| --- | --- |
| ⬇ Descargar originales | Busca y descarga la mejor versión original de las pistas marcadas (de todas si no hay ninguna marcada). Cambia de color según el estado: **azul** cuando hay temas nuevos por descargar, **amarillo** («Descargando…», con spinner) mientras se descarga lo que hay, y **verde** («✔ Proceso terminado») cuando no queda nada. |
| 🔎 Solo buscar versiones | Busca sin descargar, para revisar antes. |
| ↻ Reintentar fallidas | Vuelve a intentar las que fallaron o no se encontraron. |
| 🧹 Limpiar completados | Oculta de la tabla lo ya descargado (no borra archivos). |
| 👁 Mostrar lista completa | Vuelve a mostrar lo que ocultaste con Limpiar completados (solo aparece si hay algo oculto). |
| ■ Parar | Vacía la cola y detiene búsquedas y descargas (a la derecha). |
| ✕ Quitar lista | Saca la lista filtrada de la zona de descargas sin borrar archivos (a la derecha, bajo Parar). |

Bajo los botones, la **barra de progreso** muestra en verde lo descargado, en azul lo que está en marcha y en rojo lo
que no tiene original o dio error, con las cifras y el porcentaje debajo. El BPM y el tono se analizan solos al
terminar cada descarga.

### Si una fuente falla

Cada tema se intenta con hasta 6 fuentes distintas. Si un usuario rechaza la descarga (cola llena, desconectado,
archivo ya no compartido…), se saltan todas sus copias de ese tema y se prueba con otro usuario.

**🔎 Buscar a mano.** En la columna Versiones de cada tema, junto a ↻, hay un botón azul que abre una pequeña búsqueda con el texto original (`Artista - Título`) listo para editar: quita lo
que sobre, como «(Remix)», o prueba otro nombre. Los resultados se añaden a las versiones de ese mismo tema,
marcados como **manual** y los primeros de la lista; al descargarlos se guardan en su carpeta con su nombre, como
cualquier otra versión.

**Último recurso: esperar en la cola.** Si todas las fuentes que quedan solo fallaron porque el usuario estaba
ocupado (cola llena, descarga parada), el tema pasa a **esperando cola**: SoulDJ se pone a la cola del mejor de esos
usuarios con la **cuenta de espera** (ver abajo) y se queda ahí, reintentando solo, mientras sigue buscando y
descargando todo lo demás. Mejor tarde que nunca. **■ Parar** cancela la espera.

**Ver qué pasó.** Los errores llevan un enlace **ver log** que abre en una ventanita lo que respondió Sockseek. Si
pasas el ratón por encima del texto rojo verás qué significa (por ejemplo, *código 1* = Sockseek terminó sin
conseguirlo: normalmente nadie comparte esa canción con ese nombre; prueba la búsqueda manual).

### Buscar mientras se descarga: las cuentas auxiliares

Soulseek no deja abrir dos sesiones con la misma cuenta, así que SoulDJ usa, además de la tuya, tres cuentas con tu
misma contraseña que Soulseek crea solas la primera vez:

| Cuenta | Para qué |
| --- | --- |
| `tuusuario` | Descargas |
| `tuusuario_busca` | Búsquedas: en cuanto encuentra un tema lo pone a bajar y sigue con el siguiente |
| `tuusuario_manual` | Tus búsquedas manuales (🔎): empiezan al momento, sin cortar nada |
| `tuusuario_cola` | Esperar turno en usuarios con la cola llena, sin frenar el resto |

Las verás en la ventana de la cuenta (👤). Si alguna no puede entrar (por ejemplo, porque ese nombre ya lo tiene otra
persona), SoulDJ avisa y vuelve a hacerlo con tu cuenta, por turnos, como antes.

### Versión original y nombres

- Preferencia automática: **Extended → Original → sin etiqueta → Radio Edit**. Si la lista pide un remix concreto,
  se busca ese.
- Original o sin etiqueta: se guarda como `Artista - Título.mp3`.
- Cualquier otra versión lleva la versión al final: `Artista - Título (Ext Mix).mp3`, `(Mambo Remix)`, `(Radio Edit)`…

### Versiones de cada tema

El botón **▸ N versiones (M alt.)** despliega solo las versiones que de verdad son distintas. Para cada una se ve
cuántas fuentes la comparten, el bitrate máximo y **Descargar**. Al pulsarlo, esa versión pasa **la primera de la
cola**, la línea muestra *en cola* y luego *descargando* con su progreso, y si una fuente falla se prueba otra copia
de la misma versión.

### Año

Si un tema llega sin año (por ejemplo, de una playlist de Spotify), SoulDJ lo busca antes de descargarlo: primero en
iTunes y, si no aparece, en MusicBrainz, y se queda con el año de lanzamiento más antiguo que coincida con artista y
título. Así la subcarpeta por año es la correcta. Tras la descarga, si aún faltaba, se toma de las etiquetas del
archivo. El año se guarda en la app y en las etiquetas del archivo (si no tenía), y en la tabla aparece en cursiva.

### Columnas BPM · Tono · Valoración

- Tras cada descarga se analiza el tema: BPM (rango 85–175), tono en Camelot y en notación musical, y kbps reales.
  Todo se escribe en las etiquetas del archivo (TBPM, TKEY y un comentario).
- Las **estrellas** se guardan en la app y en el archivo (POPM en MP3; RATING en FLAC/OGG; iTunes RATING en M4A).

### Continuar donde lo dejaste

Todo se guarda solo: configuración, lista cargada, resultados, búsquedas y vista. Si cierras a mitad de un trabajo,
al volver aparece **▶ Continuar donde lo dejé**.

## 📱 SoulDJ en el móvil

Para ver cómo van las descargas y controlarlas desde el móvil (en la **misma Wi-Fi** que el ordenador):

1. Pulsa **📱 Móvil** (arriba a la derecha) y marca **Permitir el acceso desde el móvil**.
2. Escanea el código QR con la cámara del móvil y toca el enlace. Si quieres, añádela a la pantalla de inicio
   (menú del navegador → «Añadir a pantalla de inicio») y la tendrás como una app.
3. Verás la velocidad, cuántos temas van descargados, en marcha, pendientes y con error, lo que se está bajando con su
   porcentaje, los errores (con ↻ para reintentar cada uno) y tus listas. Botones: **Descargar pendientes**,
   **Reintentar fallidos**, **Parar** y **Continuar**. Abajo, **Abrir la app completa** abre la interfaz entera.

- El código del QR es la llave: sin él no se entra. **Cambiar código** invalida el anterior.
- La primera vez, Windows puede pedir permiso de red: elige **redes privadas** → **Permitir**.
- Mientras esté activado, SoulDJ sigue funcionando aunque cierres la ventana; desactívalo para que se cierre al salir.
- Fuera de casa: instala [Tailscale](https://tailscale.com/) (gratis) en el ordenador y en el móvil y usa la dirección
  de Tailscale del ordenador con el puerto 8766.

## Informe

Cada lista genera `informe_<lista>.csv` (separado por `;`) con el estado, el archivo final y la versión descargada
de cada tema.
