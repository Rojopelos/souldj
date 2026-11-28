---
name: souldj-listas
description: Genera las listas de éxitos que pide SoulDJ. Lee las peticiones JSON de la carpeta peticiones (estilo, años, temas por año, ejemplos), investiga en la web los temas más sonados de cada año y escribe el CSV en la carpeta listas. Úsala cuando el usuario diga "genera la petición", "procesa las peticiones de SoulDJ" o invoque /souldj-listas.
argument-hint: "[ruta de la petición .json, o vacío para procesar todas las pendientes]"
---

# SoulDJ · Generar listas de éxitos

SoulDJ es una app local para DJs que descarga música de Soulseek. Su apartado "IA" guarda peticiones en
`peticiones/*.json`, y esta skill las convierte en listas CSV en `listas/` que la app carga directamente.

La carpeta de SoulDJ suele ser `C:\SOULSEEK` (contiene `peticiones\`, `listas\`, `app\`). Si el directorio de
trabajo no es esa carpeta, búscala; si no la encuentras, pregunta al usuario dónde está.

## 1. Qué peticiones procesar

- Si te pasan una ruta (`$ARGUMENTS`), procesa solo esa petición.
- Si no, procesa todas las peticiones **pendientes**: las que no tienen ya su archivo en `listas/`
  (el nombre esperado está en el campo `archivo_lista`).

Cada petición tiene esta forma:

```json
{
  "estilo": "tech house",
  "desde": 2022, "hasta": 2026, "por_ano": 20,
  "ejemplos": ["Mau P", "Chris Lake", "Fisher"],
  "notas": "solo temas de club, sin radio edits",
  "archivo_lista": "tech house 2022-2026.csv"
}
```

Antes de empezar, comprueba que tiene sentido: `desde <= hasta`, que ningún año es futuro y que `por_ano`
está entre 1 y 100. Si no, no inventes: explica el problema y no generes la lista.

## 2. Cómo investigar

Haz la investigación **año por año**, buscando en la web (no de memoria). Fuentes por orden de preferencia:

| Tipo de música | Fuentes buenas |
| --- | --- |
| Comercial / latina en España | Listas anuales de PROMUSICAE (elportaldemusica.es), Spotify Wrapped España, Los40 |
| Comercial internacional | Billboard year-end (Hot 100, Hot Latin Songs, Dance/Electronic), Spotify Wrapped |
| Electrónica (house, tech house, techno, melodic…) | Beatport / Beatportal "Top-Selling Tracks of {año}" por género, 1001Tracklists (temas más pinchados) |
| Otros géneros | Listas anuales oficiales del país o la plataforma de referencia del género |

Reglas:

- **Ajústate al estilo y a los ejemplos.** Los ejemplos indican el tipo de artista y sonido que busca el
  usuario; no tienen por qué aparecer en la lista. Descarta temas de otro estilo aunque estén en el chart
  (por ejemplo, temas en inglés de pop si pide música latina comercial, salvo que las notas digan otra cosa).
- **Sigue las notas** del usuario (país, idioma, versiones…).
- **Sin repetidos entre años:** si un tema ya salió en un año anterior, salta al siguiente del chart.
- **Año en curso:** si `hasta` es el año actual y aún no hay lista anual, construye una estimación con las
  listas semanales o mensuales más recientes y avísalo en el resumen final.
- **Versión concreta:** si el éxito fue un remix o rework concreto (por ejemplo "World Hold On (FISHER Rework)"),
  pon la versión entre paréntesis en el título. Si fue la versión original, no añadas "Original Mix".
- Si no encuentras suficientes temas fiables para un año, pon los que tengas y dilo; **no rellenes inventando**.

## 3. Formato del CSV

Escribe `listas/<archivo_lista>` en UTF-8 **con BOM**, separado por comas, con esta cabecera exacta:

```
Year,Artist,Title,Genre
```

- `Year`: el año al que pertenece (de `desde` a `hasta`).
- `Artist`: todos los artistas separados por coma (`Karol G, Shakira`). Sin "feat." en el título: el
  artista invitado va en `Artist`.
- `Title`: el título tal cual se conoce, con la versión entre paréntesis si es un remix concreto.
- `Genre`: subgénero orientativo (`Reggaetón`, `Tech house`, `Techno`…).
- Entrecomilla los campos que contengan comas.
- Ordena por año ascendente y, dentro de cada año, por relevancia (el número 1 primero).

Ejemplo:

```
Year,Artist,Title,Genre
2023,"Bizarrap, Shakira","Shakira: BZRP Music Sessions, Vol. 53",Electropop
2023,"MK, Dom Dolla",Rhyme Dust,Tech house
```

No toques ningún otro archivo de la carpeta (ni `app/`, ni `estado/`, ni las peticiones).

## 4. Al terminar

Responde con un resumen corto: qué archivo has creado, cuántos temas por año, qué fuentes has usado y
cualquier aviso (año estimado, años con menos temas de los pedidos…). SoulDJ detecta el CSV solo y marca
la petición como "lista creada".
