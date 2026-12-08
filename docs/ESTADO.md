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

- `main`, GitHub y GitHub Pages al día hasta `421b5ace` (publicado el 08/12/2026; detalle en HISTORIAL). El push no
  publica: hay que lanzar la Action.
- Subido a GitHub y sin publicar (hasta `c98a0a3e`): fechas de vigor imposibles y dos gráficos corregidos, con sus
  entradas en «Correcciones». En local, sin subir: solo commits de documentación.
- A 390 px: Legislatura 6,19 (meta ≤6; se asumió al añadir las frases) y Con umbral fijo 3,90 (meta ≤3,6).
- Informe «Analisis R1 y R2.md» (raíz, sin versionar).
- Pruebas (08/12/2026): 478 pasan y 23 se saltan sin Node en el portátil; en la Action, el paso «Pruebas» pasó sobre `421b5ace`. El paso nuevo de avisos aún no ha corrido allí («solo publicar» lo salta).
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
- «La legislatura»: la cabecera dice «hasta la disolución, el 6 de octubre de 2026» y las cifras llegan al último día
  publicado. Antes de redactarlo, decidir hasta cuándo cuenta la XV (las Cortes nuevas se constituyen en diciembre).
- Portada, «¿Quién decidió?»: la frase esencial no dice el resto (semana 2026-S49: 22 de 31 del Gobierno y 0 votadas;
  faltan 7 autonómicas y 2 «otra», que solo salen en el detalle).
- Dinero, gasto de las comunidades por capítulos: el gráfico omite el «Fondo para imprevistos» (821 M€ en 2024, en la
  tabla) sin decirlo, y sus barras iniciales suman 277.762 frente a los 278.583 del texto.
- «La legislatura», entrada en vigor: «7 de 33» leyes sin decir que el 33 son las que tienen ese párrafo, cuando en el
  resto de la página son 36.
- Los gráficos por mes y año no marcan el periodo en curso como incompleto.

## Siguientes pasos (en este orden)

0. **Las cinco inconsistencias del 08/12/2026** (final de «Pendientes de corrección»; las elegidas por la autora
   para la próxima sesión). La de la cabecera necesita antes decidir hasta cuándo cuenta la XV. Después, backlog 1d.
1. **Mirar la web publicada en el móvil real**. Después, rediseño móvil: decidir 7
   (secciones visibles en escritorio), 8 («Correcciones» en «Menú») y 9 (gráficos) del informe, y R3.
   - En semanas con más contenido la portada pasa de 2,5 pantallas.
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
| Próximas | Claridad, interés y gráficos (análisis del 08/12/2026) | 1d |
| 5 🔄 | Dinero público: subvenciones, presupuestado frente a gastado | 3.2, 3.9 |
| 6 / 8 | Explicador «¿Quién decide qué?»; competencias y conflictos | 2.5, 3.4 |
| 9 | Qué hace el Congreso, fase B (de dónde vienen las leyes) | 2.2 |
| 10–14 | Promesas frente a hechos, empleo público, convenios, directivas y consultas, Comunidad de Madrid | 3.1, 3.3, 3.5–3.8 |
| 15 🔄 | El Senado: iniciativas que nacen allí y reformas de la Constitución | 2.7 |
| — | Mejoras cortas de la web y revisión externa | 1, 1c |
