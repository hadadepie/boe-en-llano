# Estado del proyecto — El BOE en llano

Última actualización: 05/12/2026. Resumen corto para retomar el trabajo (personas o sesiones nuevas de Claude): se lee
entero al empezar. El resto se consulta solo cuando hace falta, buscando por encabezado (`grep -n '^#' docs/…`):

| Archivo | Qué tiene |
|---|---|
| `docs/REFERENCIA.md` | Qué hay en cada página de la web, seguridad, datos y ficheros, repositorio y etiquetas, cadena de datos paso a paso, decisiones tomadas y rarezas de las fuentes |
| `docs/HISTORIAL.md` | Lo ya hecho, día a día, y las correcciones registradas |
| `docs/BACKLOG.md` | Cada propuesta con su método, estado del arte y prioridades (largo: buscar la sección, no leerlo entero) |

## Dónde está todo

Una sola rama, `main`, al día en GitHub salvo lo que diga `git log origin/main..main` (a 05/12/2026,
no queda nada sin subir). **GitHub Pages va por detrás de `main`**: la Action programada del 29/11 (bien, 25 min)
publicó la semana del 23 al 28/11, pero no lo subido después (el recorrido y su tira, las correcciones del BOE
enlazadas, la entrada en vigor calculada, las dos capas, «La legislatura en pocas frases», «Con umbral fijo»). Se publica con la Action a
mano en «Solo publicar» o con la del domingo 6/12. 357 pruebas (05/12/2026: 343 pasan; 14 se saltan sin Node y en la
Action sí corren).

La web tiene 8 páginas: Portada, Explorar, La legislatura, El dinero público, Los tribunales, Con umbral fijo, Cómo leer
el BOE en llano y Cómo se ha hecho (en el pie). Detalle en `docs/REFERENCIA.md`, «Qué hay en la web».

Aparte de la web, `censo_madrid/` cruza el censo electoral de Madrid con el padrón por sección (05/12/2026, ver
HISTORIAL y su README). Primer cruce hecho (generales 2023); sus resultados se quedan en local y no se publican.

También aparte, `alerta/` es la prueba de concepto de la alerta democrática (05/12/2026): decretos-ley por año,
renovación del CGPJ y del Constitucional, y reformas de la LOREG, solo con el BOE y el Congreso. Está en
alerta (decretos-ley y reformas de la LOREG en rojo; libro de códigos 0.2). Página local, sin publicar. La regla de
«Reglas del juego» se queda como está aunque la cumplan 14 de 26 reformas desde 1985 (decisión de la autora, 05/12/2026).
Ya está en la web como página «Con umbral fijo» (`web/umbrales.html` y `umbrales.js`, datos en
`web/datos/umbrales.json` vía `boe.exportar`), con lenguaje neutral aprobado por la autora («Por encima / por debajo del
umbral», sin «alerta», «rojo» ni estado general), método en «Cómo se ha hecho» (`#umbrales`) y novedad en
«Correcciones». La Action recalcula `datos/alerta/` cada domingo antes de exportar (paso con `continue-on-error`).
Subido a GitHub el 05/12/2026; **aún no publicado**: sale con la próxima Action (la del domingo 6/12 será la primera que
recalcule `alerta/`: mirar cuánto tarda, descarga todo desde cero y tiene un límite de 30 min). La maqueta (`alerta/maqueta.html`) queda como referencia. Pendiente también qué hacer con la propuesta externa
(`CONTEXTO.md`, opciones 1 a 3).

## Siguientes pasos (en este orden)

0. **Web más sencilla sin perder el detalle (plan de 4 fases; ideas fijas: «Más normas no es mejor gobierno» y
   «Legislar no es aplicar»).**
   - Fase 1 hecha y subida (29/11/2026): portada y «La legislatura» en dos capas (lo esencial, «Lo que este dato no
     dice», «Más detalle», fuente), las ideas fijas en la portada y la guía, y la lista contra las malinterpretaciones
     en la skill `revisar`. Falta: que la autora revise las frases de «lo esencial» y «lo que no dice», y el mismo
     patrón en `dinero.html` y `tribunales.html`.
   - **Fase 2, a quién obliga y quién la aplica, más el explicador «¿Quién decide qué?» (backlog 2.5). Por aquí se
     sigue.** La parte de datos está hecha: `boe/competencias.py` (`python -m boe.competencias`, ~2 min, solo lee
     los XML y no escribe). Clasifica las 3.843 normas en «¿A quién obliga?» (`general` 42 %, `sin_dato` 9 %…) y
     «¿Quién la aplica?» con el título competencial (149.1 CE) que cita la norma. **Bloqueado por la autora**: revisar
     `docs/borrador-competencias.md`, la tabla del 149.1 (apartado 4) y las 8 decisiones del apartado 5. Después:
     guardar los campos en `datos/normas` o en `exportar`, mostrarlos en la ficha con el patrón de dos capas (con
     «lo que no dice»: es lo que afirma la norma, y el Tribunal Constitucional puede decir otra cosa) y escribir
     el explicador en `guia.html`.
   - Fase 3: «¿Se ha desarrollado?» (los plazos que pide la propia norma frente a lo que llegó después, y las
     evaluaciones oficiales).
   - Fase 4: la aplicación real (presupuestado frente a gastado, el punto 4; la Comunidad de Madrid, backlog 3.1).
1. ~~Publicar la web y vigilar la Action del 29/11~~ Hecho: publicada y sin fallos (ver arriba). Falta, si interesa,
   el tiempo del paso 5/6 dentro del registro (solo se ve con sesión en GitHub).
2. **Aparcado (26/11/2026): todo lo que necesita congreso.es** (respondía 403 a todo; la espera automática se paró
   por decisión de la autora; no saltarse el bloqueo). Backlog 2.7. Queda:
   - votaciones de las 2 reformas de la Constitución: código en `c5e12e0`; cuando responda, `boe.votaciones_leyes`
     (~10 min), `exportar` y revisar la ficha. Los textos de la web están hechos en `9b5e8cd` y retirados en el commit
     siguiente (se subió sin querer el 29/11/2026): con el dato, `git revert` de esa retirada;
   - regenerar `boe.legislatura` (faltan los RDL 42–45/2026).
3. **«El dinero de las comunidades autónomas»** (backlog 3.10): hecho, con método (`como.html#comunidades`) y
   «Correcciones». Datos a mano, una vez al año: `python -m boe.autonomicas` (~10 min) y `exportar`.
3b. **Importes de los créditos**: hecho (en la ficha de cada norma, solo cifras seguras, sin totales; ver HISTORIAL).
   Si la autora revisa algún dudoso en `datos/presupuestos/revision_creditos.html`, se anota en la hoja y su cifra
   pasa a la ficha al regenerar (`boe.importes_creditos` y `exportar`).
4. **Presupuestado frente a gastado** (backlog 3.9, llamada de prueba hecha, va en `dinero.html`): `boe/ejecucion.py`
   con los cierres de la IGAE (hoja `GTOS 008`) y los PDF de la Seguridad Social; antes, aclarar por qué el inicial de
   2023 de la Seguridad Social no cuadra con Hacienda (~4.960 M€, parecen transferencias internas).
4b. **Comparar con la XIV legislatura** (propuesta del 29/11/2026, a partir de «La legislatura en pocas frases»): el
   mismo `boe.informe` sobre 2019–2023, para que las cifras tengan con qué compararse. Sin empezar; antes, llamada de
   prueba a los sumarios de 2020 y medir cuánto ocupa la descarga.
5. Después, por prioridades: «leyes escoba» (backlog 2.6, con el campo `cambia` de cada norma), las iniciativas que
   nacen en el Senado (2.7) y medir si se acorta la ventana de las no consolidadas en la Action.

## Pendientes del backlog (índice)

| Prioridad | Qué | Sección |
|---|---|---|
| 5 🔄 | Dinero público: importes de los créditos, subvenciones, presupuestado frente a gastado | 3.2, 3.9 |
| 6 | Explicador «¿Quién decide qué?» | 2.5 |
| 8 | Competencias que usa el Estado y conflictos | 2.5, 3.4 |
| 9 | Qué hace el Congreso, fase B (de dónde vienen las leyes) | 2.2 |
| 10–14 | Promesas frente a hechos, empleo público, convenios, directivas y consultas, Comunidad de Madrid | 3.3, 3.6, 3.7, 3.5, 3.8, 3.1 |
| 15 🔄 | El Senado: iniciativas que nacen allí y reformas de la Constitución | 2.7 |
| — | Mejoras cortas de la web (se hacen al tocar el código afectado) y revisión externa | 1, 1c |

## Cuidado

- Con `.env` presente, `boe.resumir` usa Ollama: lanzar con `BOE_IA_PROVEEDOR=ninguno`.
- Tras una descarga grande, pasar también `boe.congreso --desde …`, `boe.tramitacion` y
  `boe.legislatura --rehacer`, además de `guardar --textos`, `clasificar`, `resumir` y `exportar`.
- La vista previa local escucha en el puerto 8000 aunque la herramienta diga otro
  (`.venv\Scripts\python.exe -m http.server 8000 --directory web`).
- **Dos sesiones en la misma carpeta**: añadir al commit solo los archivos propios por ruta, nunca `git add -A` ni
  `git add` de carpetas que toque la otra, y no hacer commit con una prueba fallando. Un archivo que editan las dos
  (p. ej. `web/como.html`) no se puede repartir con `git add`. El 29/11/2026, con tres sesiones a la vez, un commit
  se llevó cambios de otra (en `web/legislatura.*`) y el commit retenido se subió sin querer (retirado con
  `33ec6a8`). Antes de cada commit, `git diff --cached --stat`, y antes de cada subida, `git log origin/main..main`.
- La autora da el visto bueno a cada subida a GitHub. La Action guarda datos en `main` cada domingo (y si se lanza a
  mano sin «Solo publicar»): antes de subir, `git fetch` y, si hay commits suyos, `git pull --rebase` (sus datos y los
  nuestros no suelen tocar los mismos archivos).
- `censo_madrid`: infoelectoral (Interior) está tras Cloudflare y responde 403 a la descarga automática; el ZIP de
  mesas lo baja la autora desde el navegador a `datos/crudo/censo_madrid/` (no saltarse el bloqueo).
  `datos/censo_madrid/` está en `.gitignore` por decisión suya: no versionar ni publicar esos resultados.
- En este portátil la consola Bash de Claude Code se colgó con un `ls` (25/11/2026): para procesos largos, PowerShell.
  Python tarda ~80 s en leer los 88 MB de índices de votaciones del Congreso (`datos/crudo/congreso/indices/`);
  `congreso._texto_visible` es demasiado lenta para recorrerlos todos: buscar en el HTML crudo.
- Al acabar una tarea, actualizar aquí solo lo vivo (dónde está todo, siguientes pasos, cuidado) y llevar lo hecho a
  `docs/HISTORIAL.md`: este archivo debe seguir siendo corto.
