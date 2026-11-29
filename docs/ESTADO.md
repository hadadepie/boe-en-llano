# Estado del proyecto — El BOE en llano

Última actualización: 26/11/2026. Resumen corto para retomar el trabajo (personas o sesiones nuevas de Claude): se lee
entero al empezar. El resto se consulta solo cuando hace falta, buscando por encabezado (`grep -n '^#' docs/…`):

| Archivo | Qué tiene |
|---|---|
| `docs/REFERENCIA.md` | Qué hay en cada página de la web, seguridad, datos y ficheros, repositorio y etiquetas, cadena de datos paso a paso, decisiones tomadas y rarezas de las fuentes |
| `docs/HISTORIAL.md` | Lo ya hecho, día a día, y las correcciones registradas |
| `docs/BACKLOG.md` | Cada propuesta con su método, estado del arte y prioridades (largo: buscar la sección, no leerlo entero) |

## Dónde está todo

Una sola rama, `main`, al día en GitHub salvo lo que diga `git log origin/main..main` (a 29/11/2026, solo el commit
retenido de las reformas de la Constitución, ver paso 2). Web publicada en GitHub Pages con todo lo de `main`: la
Action manual del 26/11 (19:20) publicó el Sankey, la reorganización, «Qué pasó después», los importes y las
comunidades; la programada del 29/11 terminó bien (25 min; el paso de descargar y exportar, 24,5 min) y publicó la
semana del 23 al 28/11. 296 pruebas (26/11/2026: 284 pasan; 12
se saltan sin Node y en la Action sí corren).

La web tiene 7 páginas: Portada, Explorar, La legislatura, El dinero público, Los tribunales, Cómo leer el BOE en llano
y Cómo se ha hecho (en el pie). Detalle en `docs/REFERENCIA.md`, «Qué hay en la web».

## Siguientes pasos (en este orden)

0. **Web más sencilla sin perder el detalle (plan de 4 fases).** Fase 1 hecha (29/11/2026): portada y «La
   legislatura» en dos capas (lo esencial, «Lo que este dato no dice», «Más detalle», fuente) y lista fija contra
   las malinterpretaciones en la skill `revisar`. Siguen: fase 2, a quién obliga cada norma; fase 3, quién la
   aplica y si se ha desarrollado; fase 4, evaluación. Pendiente también: el mismo patrón en `dinero.html` y
   `tribunales.html`.
1. ~~Publicar la web y vigilar la Action del 29/11~~ Hecho: publicada y sin fallos (ver arriba). Falta, si interesa,
   el tiempo del paso 5/6 dentro del registro (solo se ve con sesión en GitHub).
2. **Aparcado (26/11/2026): todo lo que necesita congreso.es** (respondía 403 a todo; la espera automática se paró
   por decisión de la autora; no saltarse el bloqueo). Backlog 2.7. Queda:
   - votaciones de las 2 reformas de la Constitución: código en `c5e12e0`; cuando responda, `boe.votaciones_leyes`
     (~10 min), `exportar` y revisar la ficha. Los textos de la web ya están en el commit **local** «Web: las reformas de la Constitución en los textos de votaciones», sin
     subir: no subirlo hasta tener el dato (al subir otra cosa, ponerla por delante y empujar hasta ese commit);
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
5. Después, por prioridades: «leyes escoba» (backlog 2.6, con el campo `cambia` de cada norma), «¿Quién decide qué?» (6, backlog 2.5, texto revisado por la autora), las iniciativas que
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
  (p. ej. `web/como.html`) no se puede repartir con `git add`.
- La autora da el visto bueno a cada subida a GitHub. La Action guarda datos en `main` cada domingo (y si se lanza a
  mano sin «Solo publicar»): antes de subir, `git fetch` y, si hay commits suyos, `git pull --rebase` (sus datos y los
  nuestros no suelen tocar los mismos archivos).
- En este portátil la consola Bash de Claude Code se colgó con un `ls` (25/11/2026): para procesos largos, PowerShell.
  Python tarda ~80 s en leer los 88 MB de índices de votaciones del Congreso (`datos/crudo/congreso/indices/`);
  `congreso._texto_visible` es demasiado lenta para recorrerlos todos: buscar en el HTML crudo.
- Al acabar una tarea, actualizar aquí solo lo vivo (dónde está todo, siguientes pasos, cuidado) y llevar lo hecho a
  `docs/HISTORIAL.md`: este archivo debe seguir siendo corto.
