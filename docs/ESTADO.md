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
- Al acabar una tarea, actualizar aquí solo lo vivo y llevar lo hecho a HISTORIAL.

## Dónde está todo

- `main` y GitHub Pages al día con encargos (pasos 1 a 4, 07/12/2026). El push no publica: hay que lanzar la Action.
- Correcciones de recorrido y titulares (07/12/2026): subidas (`b7a6c6fe`), **falta lanzar la Action** para publicarlas (HISTORIAL, «Correcciones»).
- Rediseño móvil R1 en `main` y subido (`5690cbb6`, 08/12/2026), **sin publicar**: cabecera con «Menú»
  (`web/menu.js`), portada por semana en 2,5 pantallas, principios en `como.html`, Explorar por alcance.
- Rediseño móvil R2, rama A, en `main` y subido (08/12/2026), **sin publicar**: tabla de años en Dinero, tarjeta única
  de norma, línea «No dice:» y fila «Detalle y fuente».
- Rediseño móvil R2, rama B (`r2-rama-b`, 08/12/2026), **sin fusionar ni subir**: duplicados quitados, línea «Sin datos
  todavía» en la ficha, página `correcciones.html` (enlazada desde el pie) y «En un vistazo» retirado (`vistazo.html`
  redirige). A 390 px: Legislatura 6,62 y Con umbral fijo 3,90; metas no alcanzadas (≤6 y ≤3,6).
- Pruebas (08/12/2026, rama B): 459 pasan y 19 se saltan sin Node (corren en la Action).
- La web tiene 8 páginas: Portada, Explorar, La legislatura, El dinero público, Los tribunales, Con umbral fijo, Cómo
  leer el BOE en llano y Cómo se ha hecho (en el pie). Detalle en REFERENCIA, «Qué hay en la web».
- Aparte, en local y sin publicar: `censo_madrid/` (censo frente a padrón) y `alerta/` (prueba de concepto). Pendiente:
  qué hacer con la propuesta externa (`CONTEXTO.md`, opciones 1 a 3).

## Pendientes de corrección

- 24 titulares de CNMC, CNMV y Secretaría de Estado «…, por la que…» que cuelan el órgano (preexistente, p. ej.
  BOE-A-2024-25452).
- 3 titulares (2 del CGPJ y 1 de la AEAT) quedan sin asunto.

## Siguientes pasos (en este orden)

1. **Rediseño móvil, R2 rama B en `r2-rama-b` (sin fusionar)**; después sigue R3.
   - **Antes de fusionar:** recuperar el dibujo de cuadrados «leyes frente a decretos-ley» (solo estaba en «En un
     vistazo»; el encargo no permite perderlo): `pintarVistazo` en `web/vistazo.js` y `.vistazo-fila*`, en `00c58030`.
   - Decide la autora: en Legislatura, si en los duplicados que quedan (decretos-ley, Senado, «Qué pasó después») se
     corta la apertura de la sección o la frase de «En pocas frases»; si «Sin datos todavía» pierde «todavía»; visto
     bueno a los textos nuevos. Umbral (≤3,6): ni quitando la entradilla se llega (3,64).
   - Lanzar la Action («solo publicar»): R1 y las ramas A y B siguen sin publicar. En semanas con más contenido la portada
     pasa de 2,5.
   - Sin decidir: que las tarjetas distingan derogación total o parcial (regla `_derogada_entera` de `boe/informe.py`);
     en Dinero, 389.927 + 90.698 no suma 480.626 (parece redondeo) y la frase habla de 2025.
2. **Web más sencilla sin perder el detalle** (4 fases; ideas fijas: «Más normas no es mejor gobierno» y «Legislar no
   es aplicar»).
   - Fase 1 hecha (29/11/2026). «Lo esencial» y «no dice», aprobados (Tribunales, 06/12; Legislatura y Dinero, 08/12/2026).
   - Fase 2 hecha (05/12/2026). **Falta que la autora revise el explicador** «¿Quién decide qué?»
     (`guia.html#g-decide`, backlog 2.5).
   - Infografías: maqueta `vistazo.html` (06/12/2026); textos aprobados. «En un vistazo» retirado en R2 B.
   - Fase 3 «Lo que la norma encarga»: pasos 1 a 4 publicados (07/12/2026), sin veredictos. Al repasar encargos nuevos
     (`python -m boe.encargos`), actualizar «analizadas» en `datos/encargos_revisados.json`. Opcional, sin decidir:
     aclarar «sin contar los derogados», renombrar «Con fecha calculada» y marcar los RDL pendientes de votación.
   - **Aplazada tras el rediseño: fase 4**, la aplicación real (Comunidad de Madrid, backlog 3.1). Antes, llamada de prueba a la fuente.
     Las reglas de `CLAUDE.md` no incluyen fuentes de la Comunidad de Madrid: la autora decide cuáles valen.
3. **Aparcado (26/11/2026): todo lo que necesita congreso.es** (backlog 2.7). Cuando responda: votaciones de las 2
   reformas de la Constitución y regenerar `boe.legislatura` (faltan los RDL 42–45/2026).
4. **Presupuestado frente a gastado** (backlog 3.9, `dinero.html`): `boe/ejecucion.py` con los cierres de la IGAE y los
   PDF de la Seguridad Social; antes, aclarar por qué el inicial de 2023 de la Seguridad Social no cuadra (~4.960 M€).
5. **Comparar con la XIV legislatura**: el mismo `boe.informe` sobre 2019–2023. Sin empezar; antes, llamada de prueba.
6. Después: «leyes escoba» (backlog 2.6), iniciativas que nacen en el Senado (2.7) y acortar la ventana de las no
   consolidadas en la Action.

## Pendientes del backlog (índice)

| Prioridad | Qué | Sección |
|---|---|---|
| 5 🔄 | Dinero público: subvenciones, presupuestado frente a gastado | 3.2, 3.9 |
| 6 / 8 | Explicador «¿Quién decide qué?»; competencias y conflictos | 2.5, 3.4 |
| 9 | Qué hace el Congreso, fase B (de dónde vienen las leyes) | 2.2 |
| 10–14 | Promesas frente a hechos, empleo público, convenios, directivas y consultas, Comunidad de Madrid | 3.1, 3.3, 3.5–3.8 |
| 15 🔄 | El Senado: iniciativas que nacen allí y reformas de la Constitución | 2.7 |
| — | Mejoras cortas de la web y revisión externa | 1, 1c |
