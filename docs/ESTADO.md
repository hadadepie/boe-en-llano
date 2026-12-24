# Estado del proyecto — El BOE en llano

Última actualización: 24/12/2026 (subido hasta `f58f5fea`: «Cuándo» sin «:» y recuento de decretos-ley con 58 convalidados; publicado y comprobado); antes, 24/12/2026 (subido hasta `4dce1ae7`, «Qué» de «Lo esencial» sin cortes, ya publicado y comprobado); antes, 24/12/2026 (subido hasta `a57d7ba0` y publicado con «Solo publicar»: buscador con singular y plural, «Lo esencial» con «Qué» y «Cuánto», textos); antes, 19/12/2026 (Máximo/Total en Cuánto y explicado en la web, tabaco fuera de destacadas y aviso único en la ficha; todo subido, falta lanzar la Action); antes, 19/12/2026 (etiquetas Máximo/Total en Cuánto y frase de «¿Quién decidió?» con compartir, subidos en `dba565d3`…`a5a711fc`, falta lanzar la Action); antes, 19/12 (buscador por id y número, `0b423b5f`, y nivel de impacto «Reparte dinero a una entidad», `1bfdcf42`; ambos subidos, falta lanzar la Action); antes, 19/12 («Cuánto» sin tolerancia de monedas), 15/12/2026 (noche: capa 1 con «Cuándo» y «Cuánto» afinados, revisada y subida a GitHub, falta lanzar la Action; capa 1 revisada, identificador BOE en la ficha subido, falta lanzar la Action; lectura por capas decidida, prototipo y experimento A/B en HISTORIAL; informe de distancia hecho y lo suelto apartado en `old/`; glosario con 6 instituciones y enlaces oficiales, subido; 2.8 reorientada; grafo de instituciones y propuesta 2.8 en backlog; T9 infografías rehechas y subidas en `516f9b98`; el esquema «Quién elige» se rehizo después con iconos y color (`9a62c1a4`, `df1f0985`), falta verlo en el móvil real tras lanzar la Action; pasadas a HISTORIAL; T9 y T11 pasados a HISTORIAL; falta lanzar la Action de la web; T10 pasado a HISTORIAL). Resumen corto para retomar el trabajo (personas o sesiones nuevas de Claude). Solo lo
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
- `alerta/alerta.html` no se commitea (solo el JSON, `diario.yml:100,105-107`).
- `boe.tc_renovaciones` no corre solo: `ULTIMA_CONOCIDA = 112` (`tc_renovaciones.py:45`) se sube a mano al entrar fichas nuevas.
- Sin comprobar de T9 (Los tribunales): (a) barras rehechas y subidas el 14/12 (`516f9b98`); el esquema «Quién elige» se rehizo con iconos y color (`9a62c1a4`, arreglo del tabulador en `df1f0985`); falta lanzar la Action y verlos en el móvil real; en escritorio, la caja del Defensor del Pueblo es alta (mirarla); la línea de tiempo no se ha tocado; (b) error de consola `reading 'sinEdicion'` (`app.js:1941`) sin reproducir: las 8 páginas definen `window.PAGINA` al cargar; (c) sin cerrar: quién nombra a los consejeros del Tribunal de Cuentas y la mayoría de su presidencia en el esquema (informes sin versionar en `exploracion_tribunales/fase4` y `fase5`); (d) el Defensor del Pueblo está vacante desde el 18/11/2026: si se elige a alguien, la detección automática (T10) lo avisa; la fila de la tabla se añade con visto bueno.
- Grafo de instituciones (14/12, solo para entender, no para la web): `Maqueta grafo instituciones.html` y `exploracion_grafo/fuentes.md` (nombramientos leídos en el BOE; sin versionar). Propuesta 2.8 del backlog («Qué hace cada institución»): fichas de actores, primero tribunales; textos con visto bueno. Vistas «Control» y «Cómo nace una ley» comprobadas (texto de «Control» corregido; solapes de etiquetas sin mirar en pantalla). Sin confirmar: quién formaliza al Defensor y al presidente del Tribunal de Cuentas, y el refrendo de vocales del CGPJ y magistrados del TC.
- Renovaciones (T10): las 7 posibles quedaron tabuladas el 14/12/2026 (3 ceses del Fiscal General en `boe/renovaciones_instituciones.py` y bloque «Presidencia y vicepresidencia del TC» con 4 RD de nov. 2021; solo 2021, sin rastrear otras fechas). El filtro no cubre «nombra Vocal» singular ni ceses de vocales; el del Defensor y el de consejeros de 2012 solo se probó con títulos de 2021. `datos/alerta/renovaciones_posibles.json` no existe en este ordenador.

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
- «Cómo leer»: «43 de los 53 convalidados» está escrito a mano (guia.html:223) y ya está desfasado: los datos dan 58 convalidados (24/12). Ver el pendiente de publicar arriba.

- `old/` (sin versionar, 15/12): maquetas, `exploracion_*/` (grafo, tribunales, dinero, renovaciones, titulares), `capturas-r1/` y los informes sueltos; en la raíz queda solo lo que se da por bueno (`Informe distancia y diagnostico 15-12-2026.md`). Las rutas de este documento a esas carpetas ahora cuelgan de `old/`; `gasto_hoy.py` sigue en la raíz.

## Siguientes pasos (en este orden)

Orden acordado con la autora el 08/12/2026. Un ticket por sesión. Al cerrarlo, pasarlo a HISTORIAL y borrarlo de aquí.
Fechas: ahorro de tokens medido el 14/12 (`herramientas/tokens_dia.py --desde AAAA-MM-DD`; 13/12 frente a 08/12: -16 % de caché leída y -40 % de salida con los mismos mensajes; el 05/12, con Opus de principal, triplicaba el coste por mensaje; carga fija ~76K); 23/12, cierre de las cifras de la XV; enero de 2027, BOE-A-2023-25011.

### 0 · Promesa del proyecto: decidida el 15/12/2026 (opción a)
- Decidido: README y portada prometen «clasificación y titular en llano» (commit `3fed7425`: `README:4`, `web/index.html:10`, `:19` y `:118`). Los resúmenes con IA quedan como experimentales; hoy no hay ninguno (las 3.892 fichas siguen «pendientes»).
- Después: congelar alcance unas semanas, tabla mantener/pausar/recortar por área, enseñar la web a 2-3 personas y cerrar 4 puntos de neutralidad (`dinero.js:18` sin cita en la frase; cifras sin enlace en `como.html:130`, `guia.html:225` y `:419`; enfoque de las alertas T10).

### 1c · Pendientes del 24/12/2026 (buscador y «Lo esencial»)
- **Subido hasta `a57d7ba0` el 24/12** (Action n.º 94 en verde; web comparada con la local). No cubre los avisos de lector de pantalla ni el móvil real.
- **Subido (`c9bc23bd`, `2eb13e78`, 24/12)**: 12 «Cuándo» ya no acaban en «:»; recuento de decretos-ley 58 convalidados, 14 derogados y 5 sin votación (`boe/legislatura.py` aplica los acuerdos del BOE sobre la caché); dos entradas en Correcciones; 743 pruebas en verde.
- **Publicado y comprobado** (correcciones, «43 de los 58», `informe.json` con 58). `web/guia.html` tiene «58» a mano y `tests/test_web.py` fallará con la próxima convalidación: hay que cambiarlo a la vez.
- **Datos**: `python -m boe.importes_creditos` para `datos/presupuestos/creditos.json` (RDL 37, 38 y 40).
- Fichas 5113, 7444 («0,1 %») y 6951 («Qué») corregidas en local (24/12). Con su entrada en Correcciones; subido (`e9f14409`), publicado y comprobado. 6951 se queda sin «Lo esencial»; alternativa: «Qué» desde su art. 1.1.
- BOE-A-2025-6597 («50 %», meta de la Agenda 2030): corregida en local (`7a6fcc39`). Antes de subir: entrada en Correcciones con visto bueno.
- Pendientes menores (24/12): BOE-A-2024-2774 arrastra media frase; BOE-A-2024-4143 «Cuándo» arrastra una frase de más.
- `boe/competencias.py:100` (analizada, sin decidir): cualquier norma con un crédito, aunque sea secundario, sale como «A las administraciones» y «Organización interna»; exigir crédito o presupuesto en el título cambia 33 de 53.
- Maqueta «Quién decide» (`maquetas/leyes-auto`, con `quien.html`, sin versionar): irá en una sesión propia; ver su LEEME, «Para retomar».
- Rumbo hablado con la autora: que la web cuente cómo cambia cada ley (qué ha cambiado → la ley → el cambio), sin IA y sin trabajo semanal, sustituyendo secciones y no sumando. Falta que decida: destacar en portada solo temas conocidos y leyes nuevas, la página de ley, la tira «quién está actuando» y partir «Cómo leer» en tres. Antes de tocar la web, enseñar `maquetas/leyes-auto/` a 2-3 personas (preguntas en su `LEEME.md`).
- Propuestas del estudio de modelos sin aplicar: 4 (`implementer-pro`), 5 (`explorador`), 6 (hooks en worktrees) y 8 (`ESTADO.md`), en `exploracion_modelos/informe.md`.

### 1 · Correcciones de datos y textos — sin dependencias
- Desde el 26/11/2026, lo que necesita congreso.es (backlog 2.7): votaciones de las 2 reformas de la Constitución y
  regenerar `boe.legislatura` (faltan los RDL 42–45/2026).
- 13/12: congreso.es sigue en 403 (Akamai, todas las rutas); pendiente que la autora escriba a webmaster@congreso.es.
- Después, lo de «Pendientes de corrección». Textos, con visto bueno.

### 1b · Propuestas del 19/12/2026 (`Propuestas desinformacion y revision 19-12-2026.md`, sin versionar)
- Hechos (en HISTORIAL, subidos, falta lanzar la Action): 1.2, 1.1, bloque 2, «Cuánto» máximo o total, tabaco fuera de destacadas (1.3) y aviso único en la ficha (3, parcial). Siguen, en este orden: línea de por qué se destaca cada norma (1.3, texto nuevo); 3 ficha (repetición «Qué»/«¿Qué es?» resuelta, ver HISTORIAL); el bloque 4 (recortes) solo tras enseñar la web a 2-3 personas.
- Pendiente aparte: la nota de la ficha (`web/app.js:1816`, «la ley no exige votarla») tiene el mismo reparo que la frase de «¿Quién decidió?» (`gobierno` incluye órganos que no son el Gobierno); se decide aparte.
- «Reparte dinero a una entidad» (impacto `Subvención`, 400 normas) sigue sin destacarse (`portada.js:12`, `PESO_IMPACTO` 0): decidir aparte si las de importe grande pueden destacarse (criterio: la cifra). Sin comprobar: ficha, móvil, modo oscuro y color de las tarjetas de lista.
- Buscador: coincide por trozos («8/2026» también da «18/2026»); solo 2.596 de 3.892 normas tienen número oficial. Afinar si estorba.
- Aún sin decidir (monedas): ¿rebajar el umbral de 3 filas de «Cuánto» para conservar Qué y Cuándo en 24 órdenes? 5 órdenes con «10 %», «22 %» o «65,29 euros» siguen sin cubrir.

### 2 · Que el proceso cuelgue de cada norma (backlog 2.8, reorientada el 14/12/2026)
- Objetivo de la autora: que se entienda el «enjambre» de actores, pasos, trabas y facilidades detrás de cada norma; las visitas son secundarias. Evidencia y estado del arte en `exploracion_grafo/` (sin versionar): `evidencia_comprension_proceso.md`, `estado_del_arte_proceso_a_fondo.md`, `estado_del_arte_externo.md`, `diagnostico_interno_web.md`, `proceso_en_la_web_hoy.md`.
- (1) Hecho el 15/12: glosario con TC, CGPJ, Supremo, Tribunal de Cuentas, Defensor y Fiscal General, con enlace «Web oficial» y cifras verificadas en el BOE (`exploracion_grafo/verificacion_glosario.md`). Subido; falta lanzar la Action. Aún no hay ⓘ de estas entradas en ninguna página (solo salen en la lista de «Cómo se ha hecho»).
- (2) Siguiente: enlazar cada paso de la tira de pasos de la ficha de norma (`web/app.js:1535-1566`) con estas entradas y poner `data-termino` donde ya se citan (guía, «Los tribunales»). Diseño y textos, con visto bueno de la autora antes de escribir.
- (3) «Cuánto tardó» por proyecto de ley con las copias locales de `datos/crudo/congreso/iniciativas/` (hasta 26/11; no se pueden refrescar, congreso.es en 403; hoy `boe.tramitacion` solo resume los que vienen de un decreto-ley). Solo datos oficiales: ni Infobae ni Democrata.
- (4) Antes de construir un esquema nuevo, enseñarlo a 2-3 personas (no hay evidencia de que estos diagramas ayuden). Pautas: mismo formato para toda norma, hechos sin intención, mostrar también lo completado.
- Faltan abrir Bocal, El Congreso en tu mano y NosDéputés (403 en senado.es, iberley, parliament.uk, govtrack). Faltan Congreso, Senado, Gobierno y Corona en el glosario (sesión aparte).
- T2 (claridad y gráficos, backlog 1d) despriorizado el 14/12/2026: al retomarlo, revisar si sus propuestas aún aplican tras la renovación de la web.

### 2b · Lectura por capas (decidida el 15/12/2026, sin IA)
- Hecho: maqueta (`Maqueta lectura por capas.html`, raíz, sin versionar; se ve con la config «maqueta», puerto 8011) con numeración corregida (butano, Cuándo = párrafo 53). La autora la ha visto y le gusta (15/12). Decididas las filas: Qué, Cuándo y A quién siempre; Cuánto y Plazo solo si existen; sentencias y correcciones de errores fuera por ahora. Cubierto por el prototipo: `herramientas/prototipo_capa1.py` (cobertura en `exploracion_resumen/`).
- (b) Enseñar la capa 1 y la maqueta a 2-3 personas (enlaza con el «después» del ticket 0). Sin verificar: móvil real, modo oscuro, lector de pantalla.
- (c0) y (c) hechos: capa 1 integrada en la ficha (`boe/capa1.py`, campo `capa1`, bloque «Lo esencial del texto oficial»). Subido a `main` el 15/12 (24 commits).
- Decisiones abiertas: «párrafo N» usa numeración interna que no se localiza en boe.es (propuesta: quitarlo o enlazar); el aviso sale dos veces en la ficha; 29 bloques sin fila Qué; ~40 citas cortadas por el principio sin marca; 107 citas que empiezan con marcas de lista.
- Pendiente: lanzar la Action de la web (con visto bueno de la autora) y ver el bloque publicado. Sin commits locales por subir; el experimento de resumen vive solo en la rama local `experimento-resumen` (decidido no publicarlo).
- `revisor` (hecho): arreglados `_PROPIA` (reforma/modificación solo de reglamento o estatutos propios), «Cuánto» sin valor facial de monedas, `como.html:117` («entrada en vigor o de los efectos de la propia norma») y línea en «Correcciones». «Cuánto» en 24 órdenes de monedas («cuatro por ciento», tolerancia del metal) resuelto en `ca88834e` (esas 24 pierden el bloque). Sin resolver: en 5 «10 %»/«22 %»/«65,29 euros» (precio de venta): excluir porcentajes en órdenes de monedas; «así como» deja pasar otra norma como co-sujeto.
- Pendiente: enseñar la ficha real (no la maqueta) a 2-3 personas, con una selección por rango (ids de ejemplo: BOE-A-2025-26698, 2026-23666, 2026-19329, 2026-13031, 2026-3810).
- (d) IA: experimento A/B en pausa (20 normas sin lanzar; arreglar antes la regla de reserva de `desde_cuando`).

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
- T2 (backlog 1d): despriorizado; revisar si aún aplica antes de retomarlo.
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
