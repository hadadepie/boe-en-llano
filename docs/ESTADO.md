# Estado del proyecto — El BOE en llano

Última actualización: 08/12/2026. Resumen corto para retomar el trabajo (personas o sesiones nuevas de Claude). Solo lo
vivo. El resto, buscando por encabezado (`grep -n '^#' docs/…`): `docs/REFERENCIA.md` (web, datos, cadena, decisiones,
rarezas de las fuentes), `docs/HISTORIAL.md` (lo hecho y las correcciones) y `docs/BACKLOG.md` (propuestas; largo).

## Cuidado

- Con `.env` presente, `boe.resumir` usa Ollama: lanzar con `BOE_IA_PROVEEDOR=ninguno`.
- Tras una descarga grande, además de `guardar --textos`, `clasificar`, `resumir` y `exportar`, pasar
  `boe.congreso --desde …`, `boe.tramitacion` y `boe.legislatura --rehacer`.
- La vista previa local escucha en el puerto 8000 aunque la herramienta diga otro.
- **Dos sesiones en la misma carpeta**: al commit, solo los archivos propios por ruta (nunca `git add -A`); un archivo
  que editan las dos no se puede repartir. Nada de commits con pruebas fallando. Antes de cada commit,
  `git diff --cached --stat`; antes de cada subida, `git log origin/main..main`.
- Cada subida a GitHub, con el visto bueno de la autora. La Action guarda datos en `main` cada domingo: antes de subir,
  `git fetch` y, si hay commits suyos, `git pull --rebase`.
- No saltarse bloqueos: congreso.es (403) e infoelectoral (Cloudflare); ver REFERENCIA, «Rarezas».
- Los textos publicados nuevos y las entradas de «Correcciones», con visto bueno de la autora antes de escribirlos.
- Pruebas: no hay `pytest` global; `.venv/Scripts/python.exe -m pytest -q --tb=short`.
- Vista previa: los guiones con iframes agotan el tiempo con el panel oculto; una página por llamada.
- Al acabar una tarea, actualizar aquí solo lo vivo y llevar lo hecho a HISTORIAL.

## Dónde está todo

- `main`, GitHub y GitHub Pages al día hasta `421b5ace` (publicado el 08/12/2026; detalle en HISTORIAL). El push no
  publica: hay que lanzar la Action.
- Subido a GitHub y sin publicar (hasta `a9eeed3e`): fechas de vigor imposibles, dos gráficos corregidos y las
  cuatro inconsistencias del 08/12/2026, con sus entradas en «Correcciones».
- En local, sin subir: `08600116` (la XV cuenta hasta el 22/12/2026, constitución de las Cortes el 23/12; detalle en HISTORIAL).
- A 390 px: Legislatura 6,23 (meta ≤6; se asumió al añadir las frases) y Con umbral fijo 3,90 (meta ≤3,6).
- Informe «Analisis R1 y R2.md» (raíz, sin versionar). También sin versionar: `capturas-r1/` y los del encargo.
- La rama `r2-rama-b` se puede borrar.
- Pruebas (08/12/2026): 480 pasan y 25 se saltan sin Node en el portátil; en la Action, el paso «Pruebas» pasó sobre `421b5ace`. El paso nuevo de avisos aún no ha corrido allí («solo publicar» lo salta). La prueba nueva de la frase de portada aún no se ha ejecutado (correrá en la Action).
- La web tiene 9 páginas: Portada, Explorar, La legislatura, El dinero público, Los tribunales, Con umbral fijo, Cómo
  leer el BOE en llano, Cómo se ha hecho y Correcciones (las dos últimas en el pie). Detalle en REFERENCIA, «Qué hay en la web».
- Aparte, en local y sin publicar: `censo_madrid/` (censo frente a padrón) y `alerta/` (prueba de concepto). Pendiente:
  qué hacer con la propuesta externa (`CONTEXTO.md`, opciones 1 a 3).

## Pendientes de corrección

- 24 titulares de CNMC, CNMV y Secretaría de Estado «…, por la que…» que cuelan el órgano (preexistente, p. ej.
  BOE-A-2024-25452).
- 3 titulares (2 del CGPJ y 1 de la AEAT) quedan sin asunto.
- La tarjeta no dice las suspensiones anotadas como «Se declara» ni las vigencias con fecha límite. Las marcas del BOE
  (`vida.marcas`, las rellena la Action) solo alimentan el aviso, no la web.
- Decidir qué decir de «Se publica el texto revisado» (BOE-A-2025-4823, aviso de `python -m boe.avisos`).
- La etiqueta «Derogada» del seguimiento (código 210) también sale en derogaciones de una parte (preexistente).
- Vigilar en enero de 2027 BOE-A-2023-25011 (vigencia hasta 31/12/2026, prorrogable).
- Otro pendiente: en encargos, `desarrollos` de una ley anterior puede incluir normas publicadas desde el 23/12 (afecta a
  normas_con_desarrollos).
- Sin decidir: nota para «Gastado: 0 %» del fondo para imprevistos (Dinero, gasto de las comunidades por capítulos).
- Sin decidir: decir en «7 de las 33» (La legislatura, entrada en vigor) que en 1 ley no se encontró el párrafo.
- Sin pruebas: `marcarIncompleto` y `ticksConUltima` (gráficos por mes y año; no hay pruebas que cubran esas funciones).

## Siguientes pasos (en este orden)

Un ticket por sesión. Al cerrarlo, pasarlo a HISTORIAL y borrarlo de aquí.

### T1 · Remates de la cabecera de «La legislatura» — decisión de la autora
- FECHA LÍMITE: subir el cambio antes del domingo 27/12/2026 (la Action). Sin subir todavía (`08600116`, en local).
- (a) En «Con umbral fijo» (datos desde 1977) sale la etiqueta de la XV. (b) Falta una frase en «Cómo se ha hecho»
  sobre el tope del 22/12.
- Dónde: `web/legislatura.html`, `web/legislatura.js`, `web/umbrales.html`.
- Hecho cuando: la autora decide (a) y (b), texto aprobado y, si procede, entrada en «Correcciones».

### T2 · Claridad, interés y gráficos
- Objetivo y detalle: backlog 1d (con las pegas de cada propuesta). Elegir una por sesión.

### T3 · Web publicada en el móvil real — lo hace la autora
- Antes: lanzar la Action y mirar que pase «Pruebas».
- Hecho cuando: revisada en el móvil y anotados los fallos.

### T4 · Rediseño móvil — después de T3
- Decidir 7 (secciones visibles en escritorio), 8 («Correcciones» en «Menú») y 9 (gráficos) de «Analisis R1 y R2.md», y R3.
- Ojo: en semanas con más contenido la portada pasa de 2,5 pantallas.
- Sin decidir: que las tarjetas distingan derogación total o parcial (`_derogada_entera`, `boe/informe.py`); en Dinero,
  389.927 + 90.698 no suma 480.626 (parece redondeo) y la frase habla de 2025.

### T5 · Web más sencilla sin perder el detalle (4 fases)
- Ideas fijas: «Más normas no es mejor gobierno» y «Legislar no es aplicar». Fases 1 a 3 hechas y publicadas o aprobadas;
  infografías: maqueta `vistazo.html`, textos aprobados («En un vistazo» retirado en R2 B).
- Falta (autora): revisar el explicador «¿Quién decide qué?» (`web/guia.html#g-decide`, backlog 2.5).
- Al repasar encargos nuevos (`python -m boe.encargos`): actualizar «analizadas» en `datos/encargos_revisados.json`.
- Opcional, sin decidir: aclarar «sin contar los derogados», renombrar «Con fecha calculada», marcar RDL sin votar.
- Fase 4 (aplicación real, Comunidad de Madrid, backlog 3.1): aplazada tras el rediseño. Antes, la autora decide qué
  fuentes de la Comunidad valen (`CLAUDE.md` no incluye ninguna) y se hace una llamada de prueba.

### T6 · Presupuestado frente a gastado (backlog 3.9)
- Dónde: `boe/ejecucion.py` (por crear), `web/dinero.html`. Fuentes: cierres de la IGAE y PDF de la Seguridad Social.
- Antes: aclarar por qué el inicial de 2023 de la Seguridad Social no cuadra (~4.960 M€).

### T7 · Comparar con la XIV legislatura — sin empezar
- Objetivo: el mismo `boe.informe` sobre 2019–2023. Antes, llamada de prueba.

### Aparcado y después
- Desde el 26/11/2026, lo que necesita congreso.es (backlog 2.7): votaciones de las 2 reformas de la Constitución y
  regenerar `boe.legislatura` (faltan los RDL 42–45/2026).
- Después: «leyes escoba» (2.6), iniciativas que nacen en el Senado (2.7) y acortar la ventana de las no consolidadas
  en la Action.

## Pendientes del backlog (índice)

| Prioridad | Qué | Sección |
|---|---|---|
| Próximas | Claridad, interés y gráficos (análisis del 08/12/2026) | 1d |
| 5 🔄 | Dinero público: subvenciones, presupuestado frente a gastado | 3.2, 3.9 |
| 6 / 8 | Explicador «¿Quién decide qué?»; competencias y conflictos | 2.5, 3.4 |
| 9 | Qué hace el Congreso, fase B (de dónde vienen las leyes) | 2.2 |
| 10–14 | Promesas frente a hechos, empleo público, convenios, directivas y consultas, Comunidad de Madrid | 3.1, 3.3, 3.5–3.8 |
| 15 🔄 | El Senado: iniciativas que nacen allí y reformas de la Constitución | 2.7 |
| — | Mejoras cortas de la web y revisión externa | 1, 1c |
