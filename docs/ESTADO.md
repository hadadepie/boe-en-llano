# Estado del proyecto — El BOE en llano

Última actualización: 14/12/2026 (T9 hecho, 3 commits sin subir hasta `c4f035f8`; falta lanzar la Action de la web; T10 y T11 apuntados). Resumen corto para retomar el trabajo (personas o sesiones nuevas de Claude). Solo lo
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

- **«De un vistazo» (13/12/2026, publicado el 13/12/2026)**: `boe/etiquetas.py` (tras `boe.clasificar`, en
  `boe.principal`) guarda en cada norma `etiquetas` por reglas (qué hace, dinero, a quién llega, efecto, duración, social,
  con motivos); la web las pinta en ficha y Explorar (filtros) y las explica «Cómo se ha hecho» y «Correcciones».
  **Validación**: la autora revisó 106 normas del prototipo (`exploracion_dinero/muestra_etiquetas.csv`): 0 errores
  (cota aproximada ≈3 %). Faltan la cobertura (lo que las reglas no etiquetan) y las reglas ya corregidas; falsos positivos conocidos en «Trata de impuestos o tasas» (195; «tasa» suelta) y
  educación bajó al quitar «Universidad» suelto. Falta probar el desplegable «¿Qué es Social?» a 390 px.
- También publicado: cuadro «El dinero, por tema» en «La legislatura» (movido desde Explorar en `e4caec76`; en Explorar
  sigue el filtro «Dinero»), banda «Sobre este dato» en 8 notas de método y color naranja `--info` solo en «Detalle y
  fuente» y las ayudas de «De un vistazo» (`52c17a86`; el resto de desplegables, color normal) (`web/estilos.css`).
- **Publicado el 13/12/2026** (la autora lanzó la Action de datos completos y la de la web; `main` en `ff71cb14` más los datos de la Action). Pages ya no
  está en `421b5ace`. «Pruebas» pasó (incluidas las JS) y la autora lo validó en el móvil real el 13/12. Lo publicado incluye: el plazo abierto de un
  decreto-ley con 30 días hábiles reales (`fin_plazo_habiles`, `boe/congreso.py`; agosto cuenta; base: STC 32/2026; los
  60 días son solo ventana de búsqueda; la nota de «sin datos» sigue diciendo «60 días siguientes», cambiarla exige
  regenerar datos) y las normas autonómicas separadas de las estatales en portada y Explorar (pastilla «Solo
  {comunidad}», bloque «Solo en una comunidad», destacadas solo estatales).
  También publicado (`70589c92`): las 3 destacadas de la portada muestran el titular largo (hasta 220 caracteres, `MAX_TITULAR_DESTACADA`
  en `web/app.js`) en vez del corto de 120; Explorar y el buscador igual. En móvil la portada de la semana 1–5 dic pasó de 2,76 a
  ~2,94 pantallas (medido antes del último retoque).
- Publicado (hasta `a9eeed3e`): fechas de vigor imposibles, dos gráficos corregidos y las
  cuatro inconsistencias del 08/12/2026, con sus entradas en «Correcciones».
- T1 (la XV cuenta hasta las nuevas Cortes) publicado el 13/12/2026 (hasta `67142942`): mirar en la Action que
  «Pruebas» pasó (la prueba JS de la cabecera nunca había corrido). En la Action, comprobar también que pasan las
  pruebas JS nuevas (`test_titular_de_la_semana_con_y_sin_autonomicas` y la de la pastilla): no se han ejecutado nunca
  (el portátil no tiene Node). Mirar el contraste de `.pastilla-ambito` en modo oscuro.
- Publicado también (hasta `242d7718`): el plazo del Congreso dice siempre «30 días hábiles»
  (con su entrada en «Correcciones»).
- A 390 px: Legislatura 6,23 (meta ≤6; se asumió al añadir las frases) y Con umbral fijo 3,90 (meta ≤3,6).
- Informe «Analisis R1 y R2.md» (raíz, sin versionar). También sin versionar: `capturas-r1/` y los del encargo.
- La rama `r2-rama-b` se puede borrar.
- Pruebas (09/12/2026): 485 pasan y 27 se saltan sin Node en el portátil (el 08/12, 481); en la Action, el paso «Pruebas» pasó sobre `421b5ace`. El paso nuevo de avisos aún no ha corrido allí («solo publicar» lo salta). La prueba nueva de la frase de portada aún no se ha ejecutado (correrá en la Action).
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
- Sin decidir: nota para «Gastado: 0 %» del fondo para imprevistos (Dinero, gasto de las comunidades por capítulos).
- Sin decidir: decir en «7 de las 33» (La legislatura, entrada en vigor) que en 1 ley no se encontró el párrafo.
- Sin pruebas: `marcarIncompleto` y `ticksConUltima` (gráficos por mes y año; no hay pruebas que cubran esas funciones).
- «Cómo leer»: «43 de los 53 convalidados» está escrito a mano (guia.html:223); 43 y 53 coinciden con los datos (08/12/2026) y una prueba de `tests/test_web.py` los cruza con `informe.json` (09/12/2026). Revisar al regenerar con los RDL 42–45.

## Siguientes pasos (en este orden)

Orden acordado con la autora el 08/12/2026. Un ticket por sesión. Al cerrarlo, pasarlo a HISTORIAL y borrarlo de aquí.
Fechas: 15/12, medir el ahorro de tokens; 23/12, cierre de las cifras de la XV; enero de 2027, BOE-A-2023-25011.

### 0 · T9 · Revisión de todos los tribunales — hecho, falta subir y comprobar en el móvil (pedido por la autora el 14/12)
- Fases 1 y 2 hechas (ver HISTORIAL). Fase 2: histórico de renovaciones sin nombres (CGPJ, Fiscal General, Tribunal de Cuentas, Defensor del Pueblo) desde 2012, en «Cuándo se han renovado desde 2012». Fase 1: seis fichas «Quién elige a cada tribunal». Contraste: `exploracion_tribunales/contraste.md` (sin versionar).
- Mandato del presidente del TC: ya sale de LOTC art. 9.3 (3 años).
- Fase 3 y 3b hechas (ver HISTORIAL): fichas de Supremo, AN y TSJ, correcciones de citas derogadas, esquema, barras y línea de tiempo. Sin comprobar en el móvil real ni publicado (falta lanzar la Action). Al subir, borrar T9 de aquí.
- Sin comprobar: esquema, barras y línea de tiempo en el móvil real y en la web publicada (falta lanzar la Action). Sin investigar: error de consola `reading 'sinEdicion'` en `app.js:1941`.
- Sin cerrar (datos que la ley no dice o no rastreados): quién nombra a los consejeros del Tribunal de Cuentas, mayoría de su presidencia en 1.ª vuelta ya en la ficha pero no en el esquema, barrido del BOE 2012-2021 de consejeros (≈3.600 peticiones, descartado). Informes: `exploracion_tribunales/fase4` y `fase5` (sin versionar).
- Sin probar: poderjudicial.es, fiscal.es y senado.es como fuentes; congreso.es sigue en 403. Textos nuevos, con visto bueno.
- Pendiente de subir: 3 commits (`b0cba2c5`, `15edb26f`, `c4f035f8`; ver `git log origin/main..main`); push solo con visto bueno de la autora. El Defensor del Pueblo está vacante desde el 18/11/2026: si se elige a alguien, añadir fila (lo cubrirá T10).

### 0b · T10 · Detección automática de renovaciones nuevas (después de T9, pedido el 14/12)
- Paso barato en la Action del domingo, dentro del bloque de módulos del BOE de `boe/principal.py`: filtrar por título los sumarios de la semana (ya descargados, sin peticiones nuevas): «Real Decreto … nombran Vocales / nombra Presidente … Consejo General del Poder Judicial», «Real Decreto … (cese|nombra) … Fiscal General del Estado», «Acuerdo … del Pleno del (Congreso|Senado) … por el que se designan Consejeros de Cuentas», «Nombramiento por el Congreso … y el Senado … Defensor del Pueblo», más los del TC. Los filtros deben cubrir también el femenino («nombra Presidenta del Tribunal de Cuentas», «Presidenta del CGPJ»): el filtro de `scan.py` solo tenía «Presidente» y por eso no vio la presidencia de 2021.
- Si aparece uno, anotarlo en `datos/alerta/` como «posible renovación nueva» y mostrarlo en la alerta del domingo. No publica nada solo: el dato se añade a la tabla (`boe/renovaciones_instituciones.py`) con visto bueno de la autora. Filtros ya probados en `exploracion_tribunales/`.
- Hoy los plazos vencidos sí avisan solos (`alerta/organos.py`, `date.today()`); lo que no avisa es que alguien haya sido nombrado.

### 0c · T11 · Robustez de la cadena semanal y cambio de legislatura (después de T9, pedido el 14/12)
- `boe/principal.py:36-44`: seis módulos (congreso, tramitacion, legislatura, senado, votaciones_leyes, decretos_ley) comparten un solo `try`; si congreso.es falla (403), se saltan Senado, votaciones y decretos-ley, que no dependen de él. Pasar a un `try` por módulo. Sin comprobar si los runners de GitHub también reciben 403.
- Fechas y legislatura fijas repetidas en el código: `informe.py:62` `FIN_XV = 2026-12-23`; `INICIO`/`FIN_PLENO` en `legislatura.py:31-32` y `votaciones_leyes.py:43-44`; `LEGISLATURA = "XV"` en `congreso.py:47` y `legislatura.py:30`; `senado.py:33` `LEGISLATURA = 15`. Concentrarlas en un único archivo de configuración para cambiar de legislatura en un solo sitio (enlaza con el cierre de cifras de la XV del 23/12).
- Rareza menor: `alerta/alerta.html` no se commitea (solo el JSON, `diario.yml:100,105-107`).
- `boe.tc_renovaciones` no corre solo: `ULTIMA_CONOCIDA = 112` (`tc_renovaciones.py:45`) se sube a mano al entrar fichas nuevas.

### 1 · Correcciones de datos y textos — sin dependencias
- Desde el 26/11/2026, lo que necesita congreso.es (backlog 2.7): votaciones de las 2 reformas de la Constitución y
  regenerar `boe.legislatura` (faltan los RDL 42–45/2026).
- 13/12: congreso.es sigue en 403 (Akamai, todas las rutas); pendiente que la autora escriba a webmaster@congreso.es.
- Después, lo de «Pendientes de corrección». Textos, con visto bueno.

### 2 · T2 · Claridad, interés y gráficos
- Objetivo y detalle: backlog 1d (con las pegas de cada propuesta). Elegir una por sesión.
- Gráfico de escritorio de «El dinero, por tema» hecho y subido (`c54c0eea`; textos aprobados). Publicado y revisado en el móvil real (T3).
  Las unidades a la vista (`ffaba08c`) se publican con la próxima Action; «Correcciones» ya las explica.
- Hecho el 13/12: gráficos de «Cómo leer» G4–G7 (backlog 1d) y unidad a la vista en los gráficos de Dinero (backlog 1d). G1–G3 en móvil, hechos también el 13/12 (T4). Lo que queda de 1d: el resto, al final (puesto 7).

### Hallazgos del análisis del 09/12/2026 (sin ticket)
- Etiquetas (13/12, revisión de la autora): idea de etiqueta/colectivo «Juego» (tragaperras y similares; hoy no la cubre
  ninguna regla) y afinar normas de transportes (BOE-A-2026-3979 «Modifica otra norma» no dice a quién afecta).
- La ficha sin IA ya existe (`boe/extractos.py`: objeto, vigor y competencia copiados; «¿Por qué?» con el preámbulo literal).
  El objeto solo llega al 27 % de las normas (faltan órdenes, resoluciones, acuerdos internacionales).
- Probado y descartado: una línea extra del preámbulo en la lista (35 % con frase dispositiva, repite el titular y da falsos
  positivos). Opciones abiertas: línea editorial en las 3 destacadas de cada semana, o esperar a un modelo con el validador.
- Titulares (12/12): probadas 5 reglas para acortarlos (verbo + primer sustantivo, saltando «modelo» y normas citadas;
  3.879 normas, scripts en `exploracion_titulares/`, sin versionar). Descartadas: dan titulares vagos («Modifica apartado quinto»)
  y el actual ya quita el ruido. Solo se subió el arreglo del corte por palabra (`_cortar`, `b6324897`). Si se retoma: v7 del
  informe `comparacion_v3_v6.md`; borrar la carpeta si no se usa.
- Pendiente: 22 % de los titulares «Directo» cortados en «…» en las listas de Explorar (a 180 caracteres, bajó del 54 %; el resto se corta en cláusula); la tira de 4 pasos
  es casi idéntica en todas las normas del Gobierno. Sin medir: accesibilidad real (lector de pantalla, contraste en oscuro,
  `prefers-reduced-motion`) y uso real (GoatCounter).

### 4 · T4 · Rediseño móvil — sin dependencias previas
- ~~Gráficos de «Cómo leer» en móvil: G1–G3 (backlog 1d).~~ Hecho el 13/12 (ver HISTORIAL). Pendiente:
  - Lanzar la Action de la web (la lanza la autora; no hay `gh`).
  - Móvil real: G1, G2 y G3 (sin revisar en el móvil real).
  - Sin ver con `--filete` (gris tinta en filetes y bordes) en el móvil real.
  - `.rol-justicia` sigue en la paleta vieja (opcional: gris de G2).
  - «Correcciones»: decisión de la autora; el texto va con su visto bueno.
  - Maqueta suelta `Maqueta graficos G1 G2 movil.html` sin versionar: borrar o archivar si no se usa.
- R3: preguntar a la autora qué incluye; el análisis no lo define.
- Hecho el 13/12 sin fallos: pruebas a 390 px y en oscuro de la portada, Dinero, Tribunales, Legislatura y G1/G2.
- Ojo: en semanas con más contenido la portada pasa de 2,5 pantallas.
- Pendientes del color y los bloques nuevos: naranja `--info` y «¿Qué es Social?» revisados a 390 px y en oscuro (14/12, bien); falta la banda
  «Sobre este dato» y el cuadro «El dinero, por tema» (ahora en La legislatura); partir las 3 notas mixtas (datos «Cuanto más destaca…», legislatura «El tamaño no mide…»,
  umbrales «En naranja…») con visto bueno; decidir si la banda llega a las fichas.
- Sin decidir: que las tarjetas distingan derogación total o parcial (`_derogada_entera`, `boe/informe.py`); en Dinero,
  389.927 + 90.698 no suma 480.626 (parece redondeo) y la frase habla de 2025.
- Idea futura «Mi comunidad»: selector que recuerda la comunidad en el navegador y destaca sus normas; sin servidor.

### 4b · T8 · Control del poder judicial (14/12/2026) — subido a main (`de10142d`, `b3db0dce`, `10c6ce82`)
- **Pendiente (vivo):**
  - Tema oscuro y móvil emulado (375 px) de las dos páginas nuevas: sin fallos (14/12). Falta el móvil real (dedo).
  - Sin prueba automática de la lógica de «mixta» y «Salida sola» (no hay Node).
  - Ejes del gráfico del histórico fijos 2010–2027 (Math.max si hay renovación posterior).
  - En móvil el detalle del histórico solo sale al pulsar; con teclado, solo la tabla.
  - Los PDF de la Comisión (capítulo de España y Scoreboard 2026) están en `exploracion/fuentes_ce/` (ignorada por Git); borrar si ya no hacen falta.
  - Carpetas y maquetas sueltas sin versionar (`Maqueta*.html`, `capturas-r1/`, `exploracion_dinero/`, `exploracion_titulares/`, `gasto_hoy.py`, etc.): archivar o borrar.
- **Histórico del TC, por cerrar:** toma de posesión de los de 2017 y de 2 de 2022 (solo por prensa), fin del mandato del que renunció en 2022, si el nombramiento de 2014 cubría una vacante. Los 22 RD de Presidente/Vicepresidente no están en el histórico (la web lo dice). Otros órganos (Cuentas, Supremo, Fiscal General): exploración superficial, sin datos fiables.
- **Sin comprobar aún:** mayoría reforzada del art. 630 LOPJ; reelección de consejeros del Tribunal de Cuentas; «hábiles» del plazo de amparo; abrir en boe.es el historial de LOPJ, LOTC y EOMF (fichas actualizadas en 2026 sin reforma atribuida; los artículos citados no cambian desde 02/2025). Mayoría para nombrar a los magistrados del Supremo: sin verificar, no se cita.
- Fase 2, señales de funcionamiento (sin empezar; reglas congeladas desde el 05/12: tocar «Con umbral fijo» sube versión): mandatos caducados de CGPJ y TC,
- Informes europeos (RoL 2026, Scoreboard 2026): leídos solo por copias; sin datos ni licencia confirmados.

### 5 · T7 · Comparar con la XIV legislatura — sin empezar
- Objetivo: el mismo `boe.informe` sobre 2019–2023. Antes, llamada de prueba.
- Va antes que T6: reutiliza `boe.informe` y desde el 23/12/2026 se compara con la XV completa.

### 6 · T6 · Presupuestado frente a gastado (backlog 3.9)
- Dónde: `boe/ejecucion.py` (por crear), `web/dinero.html`. Fuentes: cierres de la IGAE y PDF de la Seguridad Social.
- Antes: aclarar por qué el inicial de 2023 de la Seguridad Social no cuadra (~4.960 M€).

### 7 · Después
- Resto de T2 (backlog 1d), una propuesta por sesión.
- «Leyes escoba» (2.6), iniciativas que nacen en el Senado (2.7), acortar la ventana de las no consolidadas en la
  Action y la fase 4 de T5.

### T5 (sin puesto propio) · Web más sencilla sin perder el detalle (4 fases)
- Ideas fijas: «Más normas no es mejor gobierno» y «Legislar no es aplicar». Fases 1 a 3 hechas y publicadas o aprobadas;
  infografías: maqueta `vistazo.html`, textos aprobados («En un vistazo» retirado en R2 B).
- Falta (autora): revisar el explicador «¿Quién decide qué?» (`web/guia.html#g-decide`, backlog 2.5).
- Al repasar encargos nuevos (`python -m boe.encargos`): actualizar «analizadas» en `datos/encargos_revisados.json`.
- Opcional, sin decidir: aclarar «sin contar los derogados», renombrar «Con fecha calculada», marcar RDL sin votar.
- Fase 4 (aplicación real, Comunidad de Madrid, backlog 3.1): aplazada tras el rediseño. Antes, la autora decide qué
  fuentes de la Comunidad valen (`CLAUDE.md` no incluye ninguna) y se hace una llamada de prueba.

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
