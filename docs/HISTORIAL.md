# Historial del proyecto — El BOE en llano

Lo ya hecho y las correcciones registradas, para consultar cuándo y por qué se hizo algo. No hace falta leerlo al
empezar: lo vivo está en `docs/ESTADO.md` y el detalle técnico, en `docs/REFERENCIA.md`.

## Hecho el 24/12/2026

- «Cuándo» sin «:» en 12 fichas y recuento de decretos-ley con 58 convalidados (`c9bc23bd`, `2eb13e78`); buscador y «Qué»/«Cuánto» de «Lo esencial» (hasta `a57d7ba0` y `4dce1ae7`).
- Capa 1, cuatro fichas: fuera el «0,1 %» de una disposición (BOE-A-2025-5113 y 7444), el «Qué» que era el objeto de un programa (6951, se queda sin «Lo esencial»; se descartó tomarlo de su art. 1.1) y el «50 %» meta de la Agenda 2030 (6597). Con sus entradas en Correcciones; 746 pruebas; publicado y comprobado (`792aeab3`, `7a6fcc39`, Action n.º 97 y 98).

## Hecho el 24/12/2026 (decretos-ley: recuento según los acuerdos del BOE; «Cuándo» sin «:»)
- Recuento de decretos-ley: `boe/legislatura.py` aplica los acuerdos de convalidación publicados en el BOE sobre la caché: 58 convalidados, 14 derogados y 5 sin votación. En local (`2eb13e78`), sin subir; `web/guia.html` tiene «58» a mano.
- 12 «Cuándo» de la capa 1 ya no acaban en «:» (`c9bc23bd`, sin subir). Dos entradas en Correcciones. 743 pruebas en verde.

## Hecho el 24/12/2026 (buscador con palabras corrientes y «Lo esencial» con «Qué» y «Cuánto»)
- «Qué» de «Lo esencial» ya no se corta antes de decir la medida (`boe/capa1.py`, subido hasta `4dce1ae7`, falta la Action «Solo publicar»): 154 resoluciones de tabaco toman la frase del preámbulo, 19 cambian y 18 pierden «Qué» (10 de ellas el bloque; 2.713 → 2.703 fichas con bloque). «[…]» delante de citas que empiezan en minúscula. 741 pruebas en verde.
- Buscador (subido hasta `cbfacc29`): equivalencias de palabras corrientes en `web/equivalencias.js`, escritas a mano y con aviso «También se ha buscado». Después, en local (`c017b554`): singular y plural, el año ordena sin quitar resultados, recuento anunciado con `aria-live` y fuera «0,5 por ciento».
- «Lo esencial» (`a8a569e5`, textos en `00ff488b` y en `2e022633`): «Qué» y «Cuánto» recogen lo que decide la norma; el bloque sale con 2 filas si una es «Qué» (decisión de la autora, sustituye al mínimo de 3 del 15/12). Bloque de 1.790 a 2.713 normas, «Cuánto» de 1.306 a 343, 100 lo pierden, 22 tenían el «Cuándo» de otra norma. Suite: 736 pruebas en verde.
- Revisión de 40 fichas que afectan a mucha gente: 19 claras, 19 flojas, 2 engañosas.
- Maquetas sin versionar: `maquetas/leyes/` (textos a mano) y `maquetas/leyes-auto/` (solo reglas: 11 claras, 29 flojas y 2 erróneas de 42 tarjetas; la página de ley sirve para la LOE y el Estatuto de los Trabajadores).
- Estudio de modelos en `exploracion_modelos/informe.md`, sin versionar.
- La Action completa del 20/12 terminó en verde.

## Hecho el 20/12/2026 (Action arreglada y guía: cómo comprobar un mensaje que cita el BOE)
- Action semanal del 20/12 fallida en «Pruebas»: una prueba de `tests/test_web.py` reasignaba la const `titularLargo`. Arreglada en `35b1c10b` (subida). Node LTS instalado en este ordenador (`C:\Program Files\nodejs`): 701 pruebas pasan, ninguna saltada. La ejecución en «solo publicar» salió en verde; la completa falló después al descargar: `www.boe.es` no respondió desde el servidor de GitHub (4 intentos de 30 s, sumario del 14/12). En local, `boe.principal --dias 7` termina bien, también en un clon limpio; los datos de esa prueba se descartaron.
- Propuesta 2 de desinformación: pregunta «¿cómo lo compruebo?» en `web/guia.html` y línea en «Correcciones» (`6b2e0ee4`, subida; textos aprobados por la autora). El buscador de boe.es no encuentra por identificador (BOE-A-…), sí por número; con identificador se abre `boe.es/buscar/doc.php?id=…`.

## Hecho el 20/12/2026 (la ficha no repite la frase de «Qué»)
- «¿Qué es?» ya no cita el objeto de la norma cuando la fila «Qué» lo contiene entero (`4edc2b8f`, decisión de la autora): unas 645 fichas, según `herramientas/medir_repeticiones_ficha.py`. Comprobado en vista previa de escritorio. Sin comprobar: la prueba con Node (solo corre en la Action).

## Hecho el 19/12/2026 (propuestas de desinformación: Máximo/Total explicado, tabaco fuera de destacadas y aviso único)
- «Máximo:» y «Total:» explicados en `web/como.html` y pregunta en `web/guia.html` (`70d2a80c`; textos aprobados por la autora). Subido.
- Portada (propuesta 1.3, `974316d4`): las resoluciones de precios del tabaco no se destacan; 62 de las 172 semanas abrían con una. Subido. Pendiente aparte: línea que diga por qué se destaca cada norma (texto nuevo, con visto bueno). La prueba de comportamiento necesita Node (solo corre en la Action).
- Ficha (propuesta 3, parcial): la ficha muestra un solo aviso legal (`ff2bf108`). Se probó «Lo esencial» bajo el titular y se revirtió (`59afc92b`): en normas largas (BOE-A-2026-6544) las citas de Qué, A quién y Cuánto no explican la norma. No se pliegan etiquetas (propuesta sin decisión de la autora). Medido (`herramientas/medir_repeticiones_ficha.py`): 713 de 852 fichas repetían la frase entre «Qué» y «¿Qué es?»; ver la entrada del 20/12. Pendiente de 3: mejorar la extracción de la capa 1 en normas largas antes de subirla. Subido.

## Hecho el 19/12/2026 («Cuánto» indica Máximo o Total)
- «Cuánto» pone «Máximo:» o «Total:» delante de la cifra cuando la frase del BOE dice «importe máximo/total» o «máximo/total (de)» pegado al importe (`0d7f44f1`, código; `d6c7443a`, datos de la capa 1 regenerados). Regla fija en `boe/capa1.py` (`tipo_importe`), sin IA. El revisor encontró falsos positivos en la primera versión («plazo máximo de tres meses», «total de beneficiarios», «subtotal») y se endureció. Resultado: 91 normas con etiqueta (49 Máximo, 42 Total); `web/app.js` la pinta en `<strong class="capa1-tipo">`. Suite: 668 pasan y 28 se saltan. Comprobado en vista previa de escritorio (BOE-A-2023-24207). Sin comprobar: «Total:», móvil y modo oscuro. Sin decidir: porcentajes («Máximo: «50 %»» puede salir); «Importe máximo durante la vigencia del Convenio…» (BOE-A-2023-22220) queda sin etiqueta; `.capa1-tipo` no tiene regla en `web/estilos.css`.

## Hecho el 19/12/2026 (propuestas de desinformación, bloque 2: frase de «¿Quién decidió?» y compartir)
- Frase de «¿Quién decidió?» (`DECISION.gobierno.corto`, `web/app.js:40`): «…sin votación, como permite la ley» (`dba565d3`, `078b9a9f`). Un revisor objetó que la clave `gobierno` incluye resoluciones, circulares e instrucciones de órganos distintos del Gobierno, y que «la ley no exige» no tenía fuente; decisión de la autora. Pendiente aparte: la nota de la ficha (`app.js:1816`, «la ley no exige votarla») tiene el mismo reparo.
- Compartir con contexto (`6b2222b1`, `93610f9b`, `f1701ff6`): `compartirNorma` añade «tipo · publicado el fecha · id BOE» (p. ej. «Real Decreto · publicado el 28 nov 2026 · BOE-A-2026-25029»); en escritorio se copian titular, línea de contexto y enlace, y el aviso dice «Texto y enlace copiados»; la fecha va sin punto en el mes. Sin comprobar: el botón en un móvil real; la prueba JS no se ha ejecutado (sin `node`).

## Hecho el 19/12/2026 (propuestas de desinformación: buscador y subvenciones)
- Buscador (`0b423b5f`): `buscar.json` lleva el número oficial como 6.º campo (+37 KB, 776 KB); `buscarNormas` coincide con titular, id y número. El texto de cero resultados avisa del alcance (sección I desde el 17/08/2023) y enlaza a boe.es. Comprobado en el navegador.
- Subvenciones (`1bfdcf42`): 4.º impacto `Subvención` («Reparte dinero a una entidad», ocre) para la regla de «concesión directa»: 400 normas pasan de Técnico (1.070 → 670). Las 4 sentencias y las 9 correcciones que citan concesiones siguen Técnico; la orden y el decreto-ley autonómico (Stellantis) pasan. No se destaca. Textos de `como.html`, `guia.html`, `explorar.js`, `portada.js:63`, README y línea en «Correcciones» (19/12). Hecho con `implementer-pro` y `revisor`; suite 663 pasan; los JS no se ejecutan en pruebas (sin `node`).

## Hecho el 15/12/2026 (capa 1 integrada en la ficha: «Lo esencial del texto oficial»)

- Arreglo de la capa 1 (`b9e8a506` y `f355ffc3`): «A quién» solo sale con encabezado de ámbito o beneficiarios; cobertura literal 52,2 → 25,2 %. Siglas («S.M.E., SA») sin cortes falsos, citas que empiezan en minúscula descartadas, anexos modelo fuera de Cuánto y Plazo.
- Medida en 3.404 normas: con 3 filas o más con cita, 1.853 (54,4 %). Por rango: RDL 92 %, Ley 78 %, RD 76 %, Orden 52 %, Resolución 18,5 %, sentencias y correcciones 0 %.
- Integración: `boe/capa1.py` (`b2c7d956`), campo `capa1` en `datos/normas/<id>.json` (`ecac30bc`). Exige cita de al menos 15 caracteres (`27fdeca6`, `07d90ee7`): 1.839 normas con bloque. Cuánto solo enseña el importe si cabe en la cita; 2 normas lo pierden (`07d90ee7`). Citas recortadas con «[…]» y aviso de las omitidas (`5853b0f7`).
- Coste: +2,2 MB en Git y ~1 KB por ficha. 48 normas sin XML en crudo conservan la capa antigua. `python -m boe.guardar --capa1` la recalcula en ~70 s sin descargar nada.
- Párrafo nuevo en «Cómo se ha hecho» («Cómo se lee una ficha»), aprobado por la autora.

## Hecho el 15/12/2026 (capa 1, arreglos posteriores: medición de fallos, reglas de «A quién» y «Cuándo», citas)

- Medición de fallos: «Qué» repite el mismo párrafo que «A quién» en el párrafo 104 (5,7 %); «Cuándo» ajeno a la norma estimado en 1-4 %.
- `b30f90ba` / `41c2781a`: «A quién» se descarta si repite el párrafo de «Qué»; «Cuándo» exige que el sujeto sea la propia norma. Cambian 151 normas; 28 pierden el bloque; quedan ~1.811.
- `f036a7c9` / `b9a5536c`: regla de «Cuándo» ampliada (número tras el tipo, anexo, Acuerdo marco, «así como el anexo», «y cualquiera de sus modificaciones», incisos de tratados). 4 normas recuperan el bloque. BOE-A-2025-3416 no se acepta.
- `5853b0f7`: toda cita recortada lleva «[…]»; el importe de «Cuánto» solo sale si cabe en la cita (2 normas).
- Comprobación en móvil emulado (375 px), modo claro y oscuro: contraste ≥6,9, sin desbordes, ficha sin bloque bien.
- Párrafo de «Cómo se ha hecho» ampliado con las dos reglas nuevas (aprobado por la autora).
- La maqueta («Maqueta lectura por capas.html») ya no es fiel a la ficha real: para enseñar, usar la ficha real.
- `ce4ec3b1` / `0c884e43`: «Cuánto» descarta el valor facial de monedas, billetes y piezas y los porcentajes de aleación (BOE-A-2023-18840 ya no muestra «2 euros»). Cambian 45 normas (13 pierden la fila, 32 cambian de importe). Efecto lateral: 24 órdenes de monedas pasan a «cuatro por ciento»; «60 y 90 %» sanitario pasa a «76 225 euros» en 3 normas.
- `ca88834e`: «Cuánto» descarta los porcentajes tras «cotizaciones oficiales» o «metales preciosos» (tolerancia de cotización de las órdenes de monedas). 24 órdenes pierden la fila y, al quedar con menos de 3 filas, el bloque; con «cotización» a secas se alteraban 4 fichas de pensiones, por eso la regla es estrecha. Línea en «Correcciones» (aprobada por la autora). Sin cubrir: 5 órdenes con «10 %», «22 %» o «65,29 euros» (precio de venta).
- `fa6d2a18`: «esta reforma/modificación» solo es sujeto propio si es del reglamento o de estatutos; se probó quitar anexo/carta/acta/compromiso de `_TIPO` y 4 normas legítimas perdían el bloque, así que se dejaron. Datos sin cambios.
- `501916de` y `fac2fb64`: `como.html` dice «entrada en vigor o de los efectos de la propia norma»; línea nueva en «Correcciones» (15/12). Decidido: el bloque se deja con 3 filas.
- Subida el 15/12: 24 commits a `main` (`273c0395`). Los 4 del experimento de resumen se reordenaron al final, no se subieron y quedaron en la rama local `experimento-resumen`; la sección del experimento A/B cita hashes antiguos y un fichero que no está en GitHub: pendiente de su visto bueno.

## Hecho el 15/12/2026 (capa 1, segunda parte): revisión de «A quién», cadenas de normas e identificador en la ficha

- Revisados a mano los 25 ejemplos de `exploracion_resumen/capa1_cobertura_2026-12-15.md`: «A quién» literal traía cita en 10 y solo 3 valían (7 engañosas: exclusiones, otras materias). Qué y Cuándo casi siempre bien; Cuánto/Plazo fallan al coger preámbulos, convenios modelo y cortes en «S.M.E., SA».
- Causa de «A quién»: pocas normas dicen el destinatario en una frase; solo el camino del encabezado («Ámbito de aplicación», «Entidad beneficiaria») es fiable (~31 % de normas lo tienen). Arreglado (`b9e8a506`): se descartan «Disposición … Modificación del…» y `_DE_APLICACION` lleva `\b` (cobertura literal 52,7 → 52,2 %); la columna del 100 % se rotula «etiqueta genérica, no es cita».
- Cadenas con `cambia`: 1.664 normas, 5.224 relaciones, solo 507 internas; 353 normas con cadena de 1+ eslabones (248/60/45 con 1/2/3+). Faltan 2.940 títulos (≈49 min de descarga); la caché consolidada solo da etiqueta corta a ~450. En 663 normas el titular ya nombra lo que cambia. Decidido dejarlo (script de prueba `herramientas/prueba_etiquetas_cambia.py`, sin versionar).
- Ficha: identificador BOE enlazado con botón «Copiar» junto al enlace al texto oficial (`2433cfbc`, `5a74c5a0`; subidos a GitHub como `85f13e20`, `5f32a7c5`). Probado con clic real; el respaldo de copia ya no usa estilo en línea (CSP `style-src 'self'`).
- Subido solo lo de la ficha; prototipo, experimento, tests y docs siguen solo en local (9 commits).

## Hecho el 15/12/2026 (lectura por capas): estrategias para resumir, experimento A/B y prototipo

- Estrategias para que un modelo pequeño resuma mejor: el proyecto ya tenía esquema JSON, citas copiadas por el programa y verificador de cifras. Con gemma3, 0/5 por «desde_cuando» (3) y números ausentes (2).
- Experimento A/B (`herramientas/experimento_resumen.py`, commits `5041b244`, `6636c87c`, `18de145a`, `3c845ac8`): con 3 normas, A (texto) 0/3 y B (ficha + párrafos clave) 2/3. B da más información, pero se coló una frase sin respaldo («calendario establecido», Comisión FP) que un verificador de cifras no detecta, y la regla de reserva de «desde cuándo» eligió un párrafo equivocado. Resultados en `exploracion_resumen/` (ignorada por git).
- La autora identifica el problema real: el ruido de formalismos al leer una norma. Decisión: lectura por capas, sin IA. Capa 1 «Lo esencial»: Qué, Cuándo, A quién, y Cuánto/Plazo solo si existen; todo con cita literal y nº de párrafo. Capa 2: párrafos dispositivos. Capa 3: texto completo con lo formal plegado. Sentencias y correcciones de errores quedan fuera de la capa 1 por ahora. Maqueta `Maqueta lectura por capas.html` (raíz, sin versionar).
- Prototipo por reglas `herramientas/prototipo_capa1.py` (commits `cc8187c0`, `e1bb699c`): 3.403 de 3.892 normas analizadas, 489 sin texto suficiente. Cobertura: Qué 90 %, Cuándo 82 %, A quién 53 % (100 % con competencias), Cuánto 47 %, Plazo 48 %, las 5 filas 27 %, ninguna 2,4 %. 0 citas no literales. Informe en `exploracion_resumen/capa1_cobertura_2026-12-15.md`.

## Hecho el 15/12/2026 (distancia): informe de alcance, cabos sueltos y neutralidad

- Revisión pedida por la autora para tomar distancia: alcance frente al origen, cabos sueltos, neutralidad y web. Informe en `Informe distancia y diagnostico 15-12-2026.md` (raíz, sin versionar), con lectura de código y la portada comprobada en el navegador.
- Resultado: el proyecto creció de 8 a 39 módulos en 3 semanas; sin pérdida de neutralidad (4 puntos a revisar); las 3.892 fichas no tienen resumen (3.307 con titular en llano por reglas): la promesa original está a medias. Ticket 0 en ESTADO.
- Lo sin versionar suelto se movió a `old/`; la suite de `test_etiquetas.py` sigue pasando. Sin cambios en código ni en la web.
- Decisión de la autora (15/12/2026): la promesa del proyecto pasa a la opción (a), «clasificación y titular en llano» (commit `3fed7425`: README y portada). Los resúmenes con IA, si llegan, serán experimentales; hoy no hay ninguno. Ticket 0 cerrado en `docs/ESTADO.md`.

## Hecho el 14-15/12/2026 (cierre): T2 despriorizado, 2.8 confirmada y reorientada, glosario de actores y estado del arte

- T2 (claridad y gráficos, backlog 1d) despriorizado por decisión de la autora. Al retomarlo, revisar si aún aplica tras la renovación de la web.
- 2.8 (fichas de actores) confirmada con el BOE: Defensor del Pueblo (firma conjunta de los Presidentes de Congreso y Senado, LO 3/1981 art. 4.Uno);
  presidente del Tribunal de Cuentas (Rey, a propuesta del Pleno, LO 2/1982 art. 29); consejeros de cuentas (Acuerdo de cada Pleno firmado por el
  Presidente de su Cámara, sin Rey ni refrendo; LO 2/1982 art. 30). Refrendo no uniforme: vocales del CGPJ, ministro de la Presidencia, Justicia y
  Relaciones con las Cortes; presidencia del Supremo y del CGPJ, magistrados del TC y presidente del Tribunal de Cuentas, Presidente del Gobierno.
  El art. 576 LOPJ solo regula la Junta Electoral de candidaturas judiciales.
- 2.8 reorientada: el proceso cuelga de cada norma y el paso 1 pasa de fichas a entradas de glosario.
- Estado del arte (informes sin versionar en `exploracion_grafo/`: `estado_del_arte_externo`, `diagnostico_interno_web`, `evidencia_comprension_proceso`,
  `estado_del_arte_proceso_a_fondo`, `proceso_en_la_web_hoy`): la intuición de la autora (los medios no ponen en valor el proceso) está apoyada en
  parte pero no medida en España; ninguna de las fuentes que se pudieron abrir muestra «por qué tarda» ni «quién puede frenar» con datos oficiales;
  el contador GoatCounter existe pero sin cifras en el repositorio.
- Glosario con 6 entradas (TC, CGPJ, Supremo, Tribunal de Cuentas, Defensor del Pueblo, Fiscal General) con enlace «Web oficial» (`0469a578`,
  `70340e99`, `217c6b84`). Textos aprobados por la autora; citas de la Constitución y cifras verificadas en el BOE
  (`exploracion_grafo/verificacion_glosario.md`). Lista de dominios aparte `DOMINIOS_GLOSARIO`, para no ampliar los enlaces de datos; prueba reforzada.
  Matiz del Defensor añadido (LO 3/1981 art. 2.5) y entrada en «Correcciones» del 15/12. Suite: 602 pasadas, 28 omitidas.
- Subido a GitHub el 15/12/2026 (hasta `217c6b84`); falta lanzar la Action.

---

## Hecho el 14/12/2026 (exploración): grafo de instituciones y verificación de nombramientos

- Maqueta `Maqueta grafo instituciones.html` (raíz, sin versionar, solo para entender): 13 instituciones, 5 tipos de flecha
  (decide, propone, formaliza, opina sin voto, controla), 5 vistas con distribución propia y animación, y un caso del Fiscal General.
- `investigador-fuentes` leyó en el BOE los nombramientos (CE, LOPJ, Ley 50/1981, LO 2/1982, LO 3/1981): `exploracion_grafo/fuentes.md`.
  Corrigió la maqueta: las cuotas del TC, CGPJ y Tribunal de Cuentas son «decide», no «propone»; el Fiscal General lo decide el Gobierno
  (informe del CGPJ no vinculante, comparecencia sin voto; requisitos del art. 29; STS 28/01/2025).
- Propuesta 2.8 del backlog: fichas «Qué hace cada institución».

## Hecho el 14/12/2026 (T9): infografías más claras
- «Cuánto dura cada mandato»: las barras llevan los años dentro; «+5, una sola vez» va en la parte opcional (relleno claro con borde discontinuo, no rayado); sin eje ni leyenda; línea a los 5 años y ancho completo = 10 años.
- «Quién propone…»: esquema con iconos y color por función (Propone o elige = azul `--fn-voto-*`, Mayoría = gris, Nombra = ámbar `--fn-gob-*`, Mandato = verde `--fn-vigor-*`); 10 bloques `details.via.via-tri` con sprite SVG. En móvil (≤760 px) son plegables con el primero abierto; en escritorio, fila horizontal siempre abierta. JS `ajustarEsquemaQuienElige` (matchMedia 761 px) en `web/tribunales.js`. Commits `9a62c1a4` (esquema) y `df1f0985` (arreglo del tabulador). Motivo: la autora quería iconos y color como en G2; el gris fue decisión propia que se apartaba de la maqueta aprobada. Se borró el CSS `.esq-*` y `.br-eje`.
  - Limitación conocida: el `h4` va dentro de `summary`; no se ha probado con lectores de pantalla.
- `test_web.py` ajustado (selector `via`, 9 `br-barra` y 3 `br-ext`). Commits `8d4ace8e` y `516f9b98` (entrada en «Correcciones», subidos). Suite: 601 passed.

## Hecho el 14/12/2026 (T10): detección automática de renovaciones nuevas
- `boe/renovaciones_detectar.py`: filtra por título los sumarios de la semana ya descargados (`datos/crudo/sumarios/`, sin peticiones). Filtros anclados al inicio del título, en masculino y femenino, de CGPJ, Fiscal General, Tribunal de Cuentas, Defensor del Pueblo y TC. Se engancha en `boe/principal.py` con un `try` propio tras el bloque 5.
- Anota en `datos/alerta/renovaciones_posibles.json` solo fecha, id, institución, tipo, url y fecha de detección (sin título, por llevar nombres). `alerta/indicadores.py` añade `posibles_renovaciones` y una sección en la alerta local, solo con lo no tabulado; no cuenta para el estado general y no llega a `web/`.
- `diario.yml`: paso nuevo que recalcula `alerta.indicadores` tras `principal` (`continue-on-error`). El JSON se versiona a propósito (`git add datos`).
- Los plazos vencidos ya avisaban (`alerta/organos.py`); lo nuevo es avisar de nombramientos.
- Prueba contra 1.172 sumarios: 31 coincidencias, 0 falsos positivos; 24 ya tabuladas y 7 sin tabular (3 ceses del Fiscal General de 2014, 2023 y 2025; ceses y nombramientos de Presidente y Vicepresidente del TC de 2021: BOE-A-2021-18897, 18899, 19202 y 19203). Las 7 quedan como posibles hasta que la autora decida añadirlas.
- Limitaciones: no detecta «nombra Vocal» singular ni ceses de vocales; el filtro del Defensor y el de consejeros de 2012 se probó solo con títulos de 2021. Pendiente: el workflow no se ha podido probar en local.
- Commits `87afb310` y `777da7c4` (sin subir); suite: 601 pasan, 28 se saltan.
- Tabuladas las 7 posibles renovaciones (commits `40ce5b1d` y `f0411c88`): ceses del Fiscal General BOE-A-2014-13264, BOE-A-2023-26469 y BOE-A-2025-25142; TC: ceses BOE-A-2021-18897 y 18899 (publicados 18/11/2021) y nombramientos BOE-A-2021-19202 y 19203 (23/11/2021). Los ceses salen en la tabla pero no en la línea de tiempo. Mandato del TC: 3 años con una reelección (LOTC art. 9.3-9.4). Pendiente: entrada en «Correcciones» de la web, con visto bueno de la autora.

## Hecho el 14/12/2026 (tests): `test_principal` simula la etiquetación
- `tests/test_principal.py` simula ahora `etiquetar_carpeta`. Antes reescribía los JSON reales de `datos/normas` (y tardaba unos 1 min, con fallos intermitentes). Commit `b1955f2f`.

## Hecho el 14/12/2026 (T11): robustez de la cadena semanal y cambio de legislatura en un solo sitio
- `boe/principal.py`: los seis módulos del Congreso y del Senado (congreso, tramitacion, legislatura, senado, votaciones_leyes, decretos_ley) tenían un solo `try`; si congreso.es daba 403, se saltaban también los que no dependen de él. Ahora hay un `try` por módulo. Commit `24fe6ccf`.
- Fechas y legislatura fijas repetidas en el código pasan a `boe/legislatura_config.py` (LEGISLATURA, LEGISLATURA_NUM, INICIO_PLENO, FIN_PLENO, FIN_XV). Cambiar de legislatura es tocar ese archivo.
- Riesgo que queda: si falla congreso, tramitacion y legislatura pueden leer datos de congreso sin actualizar.

## Hecho el 14/12/2026 (T9, fase 3b): esquema, barras y línea de tiempo en Los tribunales; correcciones de citas derogadas
- Corregida la cita derogada de la presidencia del Supremo (LOPJ 123 y 127 → 586, 587 y 630.1) y reescrita la ficha del Defensor (LO 3/1981); fichas completadas con quién nombra y mayoría (verificado en el BOE: `exploracion_tribunales/fase4` y `fase5`, sin versionar). Fiscal General: mandato en el art. 31 EOMF. Vacante del Defensor (18/11/2026, BOE-A-2026-24124) en la tabla.
- Tres piezas nuevas: esquema «quién propone, con qué mayoría y quién nombra», barras de duración de mandato y línea de tiempo 2012-2026 (lee `renovaciones_instituciones.json`; notas de tramos en `nota_tramos`). Sin banda para el Fiscal General. Sin verificar: barrido del Tribunal de Cuentas 2012-2021 (unas 3.600 peticiones, descartado).

## Hecho el 14/12/2026 (T9, fase 3): fichas del Supremo, Audiencia Nacional y TSJ
- Cuatro fichas en «Quién elige a cada tribunal» (Presidencia del Supremo, Presidencias de Sala del Supremo, Audiencia Nacional, Presidencias de TSJ), solo estructura según la LOPJ, sin nombres; la ficha antigua de AN y TSJ se eliminó por duplicada. La revisión quitó dos «no tienen mandato» no respaldados por los artículos. Fuera, por no confirmado: mayoría de la presidencia de la AN, quién firma los nombramientos y duración del mandato de la presidencia del Supremo. Informe: `exploracion_tribunales/fase3.md` (sin versionar).

## Hecho el 14/12/2026 (T9, fase 2): histórico de renovaciones sin nombres de CGPJ, Fiscal General, Tribunal de Cuentas y Defensor del Pueblo desde 2012

- Tabla curada en `boe/renovaciones_instituciones.py` → `datos/renovaciones_instituciones.json` → sección «Cuándo se han renovado desde 2012» en `web/tribunales.js`. Ids del BOE comprobados con `xml.php`. Explicada en «Cómo se ha hecho» (`#quien-elige`). Solo recoge nombramientos: no lista el cese de 2014.
- Vía de búsqueda: API de sumario por día (`/datosabiertos/api/boe/sumario/AAAAMMDD`). Scripts y caché en `exploracion_tribunales/hist/` (sin versionar). El filtro de `scan.py` no veía «Presidenta», por eso faltaba 2021.
- Incidencia: un paréntesis sobrante en `tribunales.js` rompió el JS; pytest no lo detectó (no hay node) y se vio en la vista previa.
- Commit `7c105c60`.

## Hecho el 14/12/2026 (T9, fase 1): «Quién elige a cada tribunal»

- Exploración de fuentes (API de sumarios del BOE) y contraste con el texto consolidado de CE, LOTC, LOPJ, EOMF, LOTCu y ley del Defensor del Pueblo. Corrigió el borrador: el Fiscal General se nombra «oído el CGPJ» (sin «Real Decreto»); la presidencia de la Audiencia Nacional la provee el CGPJ y la de los TSJ se nombra a su propuesta (LOPJ 335-336); el Tribunal de Cuentas no lleva renovación por tercios (no confirmada).
- Seis fichas plegables en `web/tribunales.html` (`b3ab6900`, textos corregidos en `483870a0`) y nota en «Cómo se ha hecho». Desplegables de 49 px en móvil, sin errores de consola. Subido a `main`.

## Hecho el 14/12/2026 (cierre): arreglos de móvil y verificación de T8

- Cabecera fija al hacer scroll: no se reprodujo (portada, guía con ancla, 1024 y 375 px); la autora dejó de verlo; probable causa, el ancla (`scrollIntoView`, `guia.js:70`).
- Botón «Cerrar» de la ficha en móvil: un `summary` con `position: relative` se pintaba encima y se llevaba el toque; `z-index: 10` en `.articulo-cerrar` (`a0ff3544`).
- T8 verificado a 375 px en claro y oscuro (sin desbordes ni fallos de contraste). Desplegables pequeños a ≥44 px de alto: «Ver los mismos datos en tabla» (`a7cbbbbe`),
  «¿Qué es Social?», «De un vistazo» y los filtros de Explorar (`dd1466f6`, `2e577e53`). `--info` y «¿Qué es Social?» revisados a 390 px: contraste correcto.

## Hecho el 14/12/2026 (T8): control del poder judicial, exploración del CGPJ y de las fuentes europeas

- Exploración (sin código de datos): PC-Axis del CGPJ (`BOL19952025.zip`, 64 MB, 533 tablas; tablas de apelación con «confirmando/revocando»), memorias
  2021–2026 (quejas, sanciones) y serie «Comisión Disciplinaria 2005-2025». Hallazgos y cautelas en ESTADO, ticket 4b. Estado del arte: no hay una explicación
  ciudadana neutral ni un panel abierto equivalente. Fuentes europeas leídas solo por copias (web de la Comisión caída).
- Normas verificadas en el consolidado del BOE (LOPJ a 17/02/2025, LOTC a 02/08/2024, EOMF a 03/01/2025). Correcciones al plan: la reforma del CGPJ es la
  LO 3/2024 (la LO 2/2024 solo trae la paridad); los 12 vocales judiciales los eligen las Cortes; la Fiscalía está integrada en el Poder Judicial (EOMF 2.1); el
  art. 599.1 no fija tres quintos para el Supremo.
- Web (subida en `de10142d`): bloque `#control-judicial` en `web/tribunales.html` con 2 esquemas (nombramientos y escalera de faltas), reducido de ~1.350 a ~410
  palabras visibles; estilos al final del bloque de esquemas de `web/estilos.css`. Revisado con `revisor` (7 hallazgos menores, corregidos); 81 passed;
  sin desbordes a 375 px; oscuro y 806 px bien.
- Subido a main (T8, 14/12/2026): `de10142d`: el bloque «Cómo se controla el poder judicial» pasa a la guía (`#g-control`) y el grupo de menú «Entender» pasa a «Para entender» en todas las páginas. `b3db0dce`: histórico de renovaciones del TC en «Los tribunales» (`#bloque-renovaciones-tc`): gráfico de burbujas y tabla; `boe/exportar.py` publica `web/datos/tc_renovaciones.json` (agregado, sin nombres; fuera de Git); «Salen» = total del decreto en mixtas. `10c6ce82`: frase del Supremo corregida (art. 343 LOPJ: en cada Sala, 4 de cada 5 plazas de carrera y 1 de juristas de reconocida competencia; se quitó «convocatoria abierta en el BOE», no sostenida por los arts. 343-345); enlaces verificados con los PDF a SWD(2026) 909 (17/07/2026) y COM(2026) 273 (04/06/2026); desplegable «Las renovaciones del Tribunal Constitucional» en «Cómo se ha hecho» (`renovaciones-tc`) y dos entradas del 14/12 en «Correcciones». Decisión de la autora: no se afirma que el bloque de la guía esté «escrito a mano, sin IA»; no se explica su método en «Cómo se ha hecho».
- Descartado: etiqueta «político» y cruces por partido (sin fuente oficial, etiqueta editorial, cifras pequeñas).
- Histórico agregado de renovaciones del Tribunal Constitucional desde 2010 (commit 8b1e913e): `boe/lector_decretos.py` (lector reutilizable de Reales Decretos del BOE) y `boe.tc_renovaciones` (fichas del Tribunal + decretos; sin nombres; URL de cada dato); salida en `datos/tc_renovaciones.json` y `tc_renovaciones_detalle.json`. 72 fichas de magistrado leídas, 43 no (1 fiscal, 14 de personal, 13 sin datos, 15 inexistentes). Los 12 actuales cuadran con 4 Senado + 4 Congreso + 2 Gobierno + 2 CGPJ; renovaciones: 2010-12 Senado, 2012-07 Congreso, 2013-06 Gobierno+CGPJ, 2017-03 Senado, 2021-11 Congreso, 2022-12 Gobierno+CGPJ, más nombramientos individuales (2014, 2024) y 2 ceses sin nombramiento (2020, 2022). Revisado por `revisor`: sin nombres en datos ni tests; arreglados el aviso de «salen», las fichas con HTTP distinto de 200 y pruebas nuevas (540 passed, 28 skipped). Con la autora: maquetas del recorrido de una decisión, mandatos en lenguaje llano, Tribunal de Cuentas, presidentes de tribunales y gráfico de burbujas del histórico (vertical en móvil); acordado trasladar lo didáctico a la guía (renombrada) y dejar el histórico en «Los tribunales».

## Hecho el 13/12/2026 (T4, continuación): secciones en fila, «Correcciones» en el menú y leyenda del umbral

- Menú (`9f2eefa2`): desde 900 px, las secciones del menú se ven en fila visible. Solo CSS, con `@supports selector(::details-content)`; en navegadores sin soporte sigue el desplegable.
- «Correcciones» en el menú bajo «Método» en las 9 páginas; test de cabecera de `tests/test_web.py` ajustado.
- Umbral: leyenda de decretos-ley con naranja «por encima del umbral» y azul «por debajo del umbral». «Quién decidió»: cifra al final de cada barra.
- Pruebas de 390 px y en oscuro de la portada, Dinero, Tribunales, Legislatura y G1/G2: sin fallos.
- Pendiente: estas novedades no están aún en «Correcciones» ni en «Cómo se ha hecho» (decisión de la autora; el texto va con su visto bueno).
- Archivos: `web/estilos.css`, `web/umbrales.js`, `web/legislatura.js`, 9 HTML, `tests/test_web.py`.

## Hecho el 13/12/2026 (T4): gráficos de «Cómo leer» en móvil y rediseño de G1 y G2

- Medidas a 390 px: G2 pasa de 978 a 553 px y G1 de 1.042 a 418 px (`46303c35`, `f462c06c`; letra de G1 a .85rem tras la revisión). G3 pasa de tira deslizable de 1.904 px a rejilla de 2 columnas con los 8 temas a la vista.
- Rediseño de G1 y G2 (`b48ab94f`, `cacfa973`), porque la autora no veía bien el color (violeta y azul vivo) ni la forma. G1 es ahora un eje de pasos nombrados (círculos numerados, cuadrado para «entra en vigor»); G2, una cadena vertical con iconos y un verbo entre pasos. Verbos de G2: «eliges», «el Congreso elige al presidente» (el revisor vio que «eligen al presidente» era inexacto), «publica», «los tribunales pueden anular». Se quitó la forma curva de «EN VIGOR».
- Color por papel, igual en G1 y G2: ámbar = Gobierno, azul = Cortes/«se vota», verde = BOE/«entra en vigor», gris = Tú, tribunales, «sin voto». Sin rojo (sonaría a juicio). Tonos pastel en claro y oscuro (variables `--fn-*` en `web/estilos.css`).
- Maqueta de revisión `Maqueta graficos G1 G2 movil.html` (raíz, sin versionar).
- Subido a GitHub (4 commits, `d4e781b9..cacfa973`). Pruebas: suite 519 passed, 28 skipped.
- Continuación (commit local, sin subir): las clases `.rol-gobierno`, `.rol-cortes` y `.rol-boe` de «Cómo leer» usan los colores de G2 (`--fn-gob-b`, `--fn-voto-b`, `--fn-vigor-b`), con las variables `--fn-*` también en `:root` y en oscuro. La leyenda de G1 dice ahora «Lo propone el Gobierno o un grupo; lo aprueba el Gobierno». G3 no se rediseña: es un selector de botones (`decide.js`), no un gráfico.
- Sin entrada en «Correcciones» (cambio de diseño; la autora decide).
- Tema activo de «¿Quién decide qué?» (G3, `.decide-tema`) en neutro (tinta, texto claro, negrita) para que el azul no compita con el de «Cortes» (`08a79670`). Las tarjetas `nivel-*` conservan su paleta a propósito: los niveles de administración no son los papeles de G2.
- Filetes y bordes en gris tinta: nueva variable `--filete` (= `--tinta-2`) en `web/estilos.css`, sustituye a `--acento` en 19 bordes; texto y enlaces siguen en azul (`fc30cd7e`). Motivo: a la autora le habían dicho que los filetes azules no se veían bien. Comprobado en guía, portada y Explorar en claro, y en oscuro solo en Explorar.

## Hecho el 13/12/2026: unidad a la vista en los gráficos de dinero

- Web (`ffaba08c`, `web/comunidades.js`): la unidad queda a la vista en los gráficos de Dinero. Notas «Millones de euros, {año} (…)» bajo ¿De cuánto dispone?, ¿A qué lo dedica? y ¿Cuánto gastó de verdad? (años de `D.año_presupuesto` / `D.año_liquidacion`); «Euros (€) por habitante» en el gráfico de las 17 comunidades; subtítulo «Número de reales decretos-ley que aprueban gasto nuevo, por año».
- Correcciones: entrada en «Correcciones» de la web sobre la unidad de los gráficos de dinero.
- Backlog 1d: propuesta «Unidad a la vista en los gráficos de Dinero» resuelta.
- Pruebas: suite 519 passed.

## Hecho el 13/12/2026 (cierre de T3): web publicada en el móvil real

- Action de publicación lanzada: «Pruebas» pasó, incluidas las pruebas JS (es la primera vez que corren en la Action).
- Revisión de la autora en el móvil real: todo correcto, sin fallos.
- Con T3 se dan por hechas la comprobación de la portada a 390 px en claro (y la Action) del ticket 3b, y la vista previa a 390 px en claro y oscuro sin desbordes.

## Hecho el 13/12/2026 (portada, ticket 3b)

- Web (`76809c60`): iconos del mosaico de la portada a 24 px, con el color de su tema (la sección no llevaba la clase `tema-N`; `claseTema` en `app.js`), y nombres de tema en versalitas; columna de nombres más ancha.
- Web (`391b3492`): buscador de la portada siempre a la vista, encima del titular; selector de semanas agrupado por meses («Diciembre 2026») en vez de por años. `test_web.py` actualizado.
- Web (`45a6e434`): «La legislatura en cifras» de la portada, en una sola tarjeta (leyes, RDL, RD, convalidados y derogados); dinero, tribunales y umbrales siguen en el menú.
- Correcciones (`1a5db8d9`, `45a6e434`): entradas del 13/12/2026 en la web.
- Barra inferior en móvil descartada: duplicaba el «Menú» de la cabecera fija y quitaba altura.
- Pruebas: `tests/test_web.py` pasa (81). Comprobado en la vista previa en oscuro; no a 390 px ni en claro.

## Hecho el 13/12/2026 (sesión de simplificación)

- Análisis de la web guardado en `Analisis web y simplificacion.md` (fortalezas, debilidades, propuestas A–H). Dos de sus puntos eran erróneos: los filtros de Explorar ya estaban plegados y la ficha ya estaba en dos niveles.
- Web (`24fa8c41`): cabecera fija (escritorio y móvil) y «Menú» a la izquierda en escritorio. Etiqueta `web-antes-simplificacion`.
- Web (`3ddce43b`): Explorar separa «Para toda España» y «Solo en una comunidad» como la portada; los recuentos por tema coinciden.
- Web (`05a345b5`, `786376ad`): buscador bajo el título de Explorar y lista de normas al principio (la prueba de orden de `test_web.py` se invirtió a propósito).
- Web (`95c381d4`): `esRutinaria` en `app.js`: norma del Gobierno sin votación, en vigor el día de publicación y sin nada después, muestra la frase de decisión en vez de la tira de 4 pasos.
- Cierre (`d889d261`, `07519235`): `revisor` halló 2 fallos en `esRutinaria` (ignoraba notas, «después» o entrada en vigor que la tira sí cuenta, y dejaba pasar normas sin `fecha_vigencia`); ahora exige `fecha_vigencia === fecha` y nada más, como `tiraEnLinea`. Entradas en «Correcciones» (mejora y corrección del 13/12). Pytest 519 ok; a 390 px y en oscuro sin desbordes ni errores de consola. Sin Node local: pruebas JS sin pasar.

## Hecho el 13/12/2026 (cierre): legibilidad móvil y reglas de clasificación

- Web (`02d21236`): recorrido en renglones a ≤600 px sin «…»; pastillas sin borde ni forma de botón; «Afecta a…» primero con cuadradito del mosaico (cabecera de ficha, portada y Explorar); una pastilla por tarjeta en listas, sin repetir el tema; en Explorar, filtros tras «Filtrar (N activos)» en ≤640 px y nota «¿Se votó?» plegada.
- Reglas (`35511858`, `4430cea9`): «emision» → «emisiones» (Movilidad); «planes de estudios» en Educación; «moneda» y «acunacion» en Impuestos y dinero; «Aprueba un plan» exige «se aprueba(n) plan/planes/convenio». Tabaco (Directo + «Obliga a un sector») se deja y se explica en Correcciones (`ecf58e87`). RDL 6/2023 sigue en «Trabajo y empleo» (norma multitema, limitación del sistema de puntos).
- Datos reclasificados (`e0290ad3`, 542 normas; 45 órdenes de monedas pasan a «Impuestos y dinero»; «Aprueba un plan…» baja de ~860 a ~76 coincidencias). Todo subido a `origin/main`.


## Hecho el 13/12/2026 (noche): ideas de la autora, dinero por tema en móvil y escritorio

- «No dice:» en naranja `--info` (`c8a14efd`). Selector de nivel de «¿Quién decide qué?» con colores propios: ocre, magenta y verde azulado, con versión oscura (mismo commit).
- «El dinero, por tema» en móvil (≤640 px): lista plegable, todo cerrado al arrancar, con barra apilada por tipo de dinero a escala común (`a80b71bf`, `faa038b4`; maqueta en `Maqueta dinero por tema movil.html`, sin versionar).
- Gráfico de barras apiladas del mismo cuadro en escritorio, con la tabla debajo, un «No dice:» y una nota de escala (textos aprobados) (`c54c0eea`). Subido todo a `origin/main`.

## Hecho el 13/12/2026 (tarde): azul en «Detalle y fuente», gráficos G4–G7 y congreso.es

- «Detalle y fuente» vuelve a azul (color de acento, también el contorno de foco); el naranja `--info` queda en la banda «Sobre este dato» y las ayudas de «De un vistazo» (`1c689a87`).
- Gráficos de «Cómo leer» G4–G7 (backlog 1d):
  - G4: selector de nivel de «¿Quién decide qué?» en tinta neutra (`.nivel-*`; antes repetía los colores morado, verde y gris de los papeles) (`4a497c75`).
  - G5: carril «Real decreto u orden» de «Ley o decreto-ley» con tres columnas y hueco «sin votación» alineado con la columna del voto (`c38f3dac`).
  - G6: cuadrados de leyes y decretos-ley en grupos de 10 y subtítulo «En la XV legislatura, hasta el 7 de diciembre de 2026», leído de `informe.json` (`b6aa6dee`, `49d438a8`).
  - G7: título «Cómo funciona, en dos imágenes» (`20c2a5be`).
  - Los textos nuevos los aprobó la autora antes de escribirlos.
  - Pruebas: `tests/test_web.py` pasa; la suite completa pasó tras G4 (516 pasadas). No se ha visto a 390 px.
- congreso.es sigue devolviendo 403 (Akamai) el 13/12/2026 en `/es/opendata/votaciones`, `/opendata` y `/webpublica/opendata/votaciones/Leg15/`. datos.gob.es devuelve un desafío anti-bot (Incapsula). No se salta el bloqueo. La última descarga buena es de finales de noviembre (votaciones de leyes guardadas el 26/11). Vía abierta: escribir a webmaster@congreso.es (lo envía la autora).

## Hecho el 13/12/2026

Ajustes de la tarde (subidos, sin publicar): (a) el naranja `--info` queda solo para «Detalle y fuente» y las ayudas de «De un vistazo» (`.detalle-fuente`, `.dv-ayuda`, `.dv-motivos`, `.info-plegable`, `52c17a86`); el resto de desplegables vuelve al color normal, porque los «Modifica…» no debían ser naranja. (b) `MAX_TITULAR_CORTO` sube de 120 a 180 caracteres en `boe/resumir.py` (`b8e4210e`): los titulares «Directo» cortados con «…» pasan de 483 de 902 (53,5 %) a 200 de 902 (22,2 %); buscar.json crece de 601 a 736 KB sin comprimir; 4 expectativas de `tests/test_resumir.py` actualizadas. (c) El cuadro «El dinero, por tema» pasa de Explorar a «La legislatura», entre «Quién decidió» y «Cuándo entran en vigor» (`e4caec76`, `web/legislatura.html`, `pintarDineroPorTema`); en Explorar sigue el filtro «Dinero». «Cómo se ha hecho» y «Correcciones» actualizados.

**«De un vistazo»: etiquetas de cada norma por reglas (commits `25494409` a `b565aa96`, subidos, sin publicar)**: medición previa
(≈460 normas conceden dinero, 12 %; ≈900–1.250 de corte social según criterio) y prototipo en `exploracion_dinero/`.
`boe/etiquetas.py` calcula 5 ejes (acciones, dinero, colectivos, efecto, duración) más `social` (colectivo en el título y
efecto «Da ayuda o derechos») y motivos; web: pastillas y motivos en la ficha, hasta 3 pastillas y 4 filtros en Explorar,
definición de «Social» visible. La revisión encontró falsos positivos (organismo emisor, «dar derechos» como dinero,
«temporal» por «ejercicio 2023») y se corrigieron; textos neutros («Trata de impuestos o tasas», «Menciona una emergencia»).
Colectivos: 692 normas (18 %); sociales: 72. Suite: 514 pasadas, 28 omitidas (las JS nuevas, sin Node, solo corren en la Action).
Explicado en «Cómo se ha hecho» y «Correcciones» (13/12/2026).

Cuadro «El dinero, por tema» en Explorar (`d80b8b16`, movido después a La legislatura, `e4caec76`): normas que mueven dinero por tema, acumuladas desde agosto de 2023 (`boe/exportar.py` `dinero_por_tema` en `indice.json`, `pintarDineroPorTema` en `web/explorar.js`). Las etiquetas nuevas no van en el gráfico principal (otro universo: 3.879 normas); tema e impacto siguen como lectura principal. Incoherencia conocida: 400 normas «Técnico» en impacto y «Da ayuda o derechos» en efecto. Banda «Sobre este dato» (fondo y borde naranja) en 8 notas de método (`07b5f261`, `672f3e90`); quedan fuera las notas que mezclan lectura y método, y los textos de JS y fichas. Desplegables que solo informan, con el naranja `--info` (`a24cc0aa`, `a448f738`; el violeta se descartó por parecerse al de enlace visitado). Explicado en «Cómo se ha hecho» y «Correcciones» (`8e6ccdf6`). Suite: 516 pasadas, 28 omitidas.
La autora revisó 106 normas del prototipo: las 106 correctas (0 errores; cota aproximada ≈3 %); valida la precisión, no la cobertura ni las reglas corregidas después.

## Hecho el 09/12/2026

**Normas autonómicas separadas de las estatales en la portada y Explorar (commit `3529abb4`, sin subir ni publicar)**: en `web/app.js` (`tarjetaNorma`), las tarjetas no estatales llevan la pastilla «Solo {comunidad}». La portada (mosaico) muestra «Para toda España» y «Solo en una comunidad», agrupado por comunidad. Las destacadas son solo estatales (`web/portada.js`, `elegirDestacadas`) y el titular usa `titularSemana`. Entrada de tipo mejora en «Correcciones» (`web/correcciones.html`). Pendiente: las pruebas `test_titular_de_la_semana_con_y_sin_autonomicas` y la de la pastilla necesitan Node y no se han ejecutado en el portátil (comprobar en la Action). Sin comprobar el contraste en modo oscuro. «Mi comunidad» (selector que recuerda la comunidad) queda como idea futura.

**Plazo de 30 días hábiles reales (commits `64712339` y `25754a5a`, sin subir ni publicar)**: `boe/congreso.py` calcula el plazo abierto con `fin_plazo_habiles` (lunes a viernes, 9 festivos nacionales fijos y Viernes Santo; agosto cuenta, porque ninguna fuente oficial lo excluye). Base: la STC 32/2026 (BOE-A-2026-10607) dice «treinta días hábiles (art. 90.1 RCD) siguientes a la publicación»; el art. 90 del Reglamento habla de plazos «de este Reglamento» y el 86.2 CE no los califica. `DIAS_PLAZO = 60` queda como ventana de búsqueda. Ningún decreto cambia de estado. Entrada nueva en «Correcciones» (corrige el «agosto no cuenta» del 24/11). Antes, `e2207701`: la prueba de «43 de los 53» se salta si falta `web/datos/informe.json` (la Action la corría antes de exportar).

**Plazo abierto de los decretos-ley con la ventana de 60 días (commit `23bc629c`, en `main` y sin subir ni publicar)**: `boe/congreso.py` (~256) daba por abierto el plazo con 30 días naturales; ahora usa `DIAS_PLAZO` (60 naturales ≈ 30 hábiles), así un RDL aún en plazo no pasa a «sin datos». Prueba nueva en `tests/test_congreso.py` (45 días naturales sigue «pendiente de votación»). Prueba nueva en `tests/test_web.py`: «43 de los 53» de `web/guia.html` cruzado con `web/datos/informe.json`. Pruebas: 482 pasan y 25 se saltan.

## Hecho el 08/12/2026

**Plazo de convalidación: «30 días hábiles» en todo (en local, sin publicar)**: decisión de la autora, que mantiene la del 24/11. `guia.html` (esquema de los tres caminos), `app.js` (textos de «real decreto-ley» y «¿Quién decidió?»), `como.html`, la nota de `boe/congreso.py` y las 14 notas guardadas en `datos/congreso/convalidaciones.json` dicen ya «30 días hábiles», y no «30 días». Queda abierto en ESTADO: el cálculo de `boe/congreso.py` sigue con días naturales. Entrada en «Correcciones».

**Remates de T1 (en local, sin subir)**: «Con umbral fijo» ya no muestra la etiqueta de la XV (`umbrales.js` deja de pintarla y el elemento queda oculto); «Cómo se ha hecho» (votaciones, paso por el Senado y sentencias) dice que las cifras de la XV llegan como máximo al 22/12/2026 (art. 5 del RD 806/2026); la entrada de «Correcciones» del 08/12/2026 incluye ahora «Con umbral fijo». Textos aprobados por la autora y revisados en la vista previa. Pruebas: 481 pasan y 25 se saltan sin Node; la prueba JS de la cabecera de «La legislatura» nunca ha corrido.

**La XV legislatura cuenta hasta la constitución de las nuevas Cortes (commit `08600116`, en local, sin subir)**: decisión de la autora. La cabecera de «La legislatura» pasa a dos textos (en curso y terminada); las cifras del informe llegan como máximo al 22/12/2026 (`FIN_XV` en `boe/informe.py`), porque el RD 806/2026 (BOE-A-2026-20742, art. 5) fija la constitución de las Cortes el 23/12/2026 (CE 78.3). El corte del Pleno sigue en el 6/10/2026. Entrada en «Correcciones». Tras la revisión, tres arreglos. Las fechas de legislaturas del Congreso (XIII y XIV) se leyeron solo con WebFetch resumido, porque curl dio 403. Pruebas: 480 pasan y 25 se saltan sin Node; la prueba JS de la cabecera no se ha ejecutado (sin Node). Vista previa comprobada. A 390 px, Legislatura pasa de 6,18 a 6,23 pantallas. Quedan pendientes en ESTADO (T1): en «Con umbral fijo» sale la etiqueta de la XV y falta una frase en «Cómo se ha hecho» sobre el tope del 22/12.

**Cuatro inconsistencias corregidas (commit `cf492537`, subido el 08/12/2026, sin publicar)**: en la portada, «¿Quién decidió?» dice también el resto de la semana (con prueba nueva de la frase); el fondo para imprevistos aparece en el gráfico de gasto por capítulos; «7 de 33» aclara el alcance de las leyes con ese párrafo; los gráficos por mes y año marcan el periodo en curso como incompleto. Pendientes sin decidir en ESTADO: la cabecera de «La legislatura» (hasta cuándo cuenta la XV). Pruebas: 478 pasan y 24 se saltan sin Node.

**Análisis de claridad y gráficos contrastado** (`44c27755`): propuestas al backlog, sección 1d; cinco inconsistencias comprobadas en local, a «Pendientes de corrección» de ESTADO. Sin cambios en la web.

**Publicado el 08/12/2026** (hasta `421b5ace`): las dos ejecuciones de la Action sobre `e81f7dec` fallaron; la de `421b5ace` terminó bien y publicó la web. Donde una entrada de ese día diga «sin publicar», ya está publicado.

**Dos gráficos corregidos (commit `70d15b39`, subido el 08/12/2026)**: en «Con umbral fijo», las reformas electorales a menos de un año salen en naranja (14), con nota, y la etiqueta dice «A menos de un año» / «Ninguna en el último año»; en «La legislatura», nota «72 de los 76» bajo decretos-ley por tema (faltan los RDL 42–45/2026; `boe.legislatura` no vuelve a consultar tras la disolución salvo con `--rehacer`). Entrada en «Correcciones», aprobada por la autora. 478 pruebas pasan y 23 se omiten; comprobado en local.

**Fechas de vigor imposibles del BOE (commit `54022eaf`, subido el 08/12/2026)**: el XML oficial traía `fecha_vigencia` imposible en BOE-A-2024-23638 (24241001) y BOE-A-2025-8980 (00250601). Ahora `boe/guardar.py` descarta años < 1900 o más de 20 años tras la publicación, y `vigencia_desde_frase` calcula «día primero del mes siguiente» (solo si la frase es esa única oración). Resultado: BOE-A-2025-8980 queda calculada en 01/06/2025; BOE-A-2024-23638, «sin dato». Cambia el texto de ayuda de la fecha calculada. Pruebas: 478 pasan y 23 se omiten; comprobadas las dos fichas en local. Sin publicar; la entrada de «Correcciones», aprobada por la autora y añadida. Nota menor: `alerta/reglas.py` lee `fecha_vigencia` del XML sin ese control.

**Relaciones del BOE: catálogo, marcas de vigencia y avisos (en `main` y sin publicar)**: nuevo `boe/relaciones.py` con el catálogo de relaciones del BOE. `boe/consolidada.py` guarda `codigo` en `vida.despues` y `vida.marcas` (derogada, anulada, vigencia_agotada) desde `/metadatos`, con cortacircuitos si ese servicio cae. No se ha reescrito `datos/`: las marcas se rellenan con la Action (recientes cada semana, antiguas en 4 semanas). El seguimiento semanal incluye 16 declaraciones de nulidad o inconstitucionalidad que faltaban, porque la clave «Se declara nulo» no existía en el catálogo. La tarjeta ya no dice «nada aún» ante relaciones que no resume; hay grupos para «Se anula» y «Se suspende». `boe/avisos.py` (`python -m boe.avisos`) y un paso en `diario.yml` avisan sin bloquear; hoy 1 aviso: BOE-A-2025-4823, «Se publica el texto revisado». Pruebas: 476 pasan, 23 se saltan sin Node.

**«Después» dice las nulidades y las normas ya no vigentes (en `main` y sin publicar)**: la tarjeta y la ficha no decían nada de las 19 de 3.879 normas que el BOE anota como nulas o no vigentes (9 nulidades, 5 «ha dejado de estar vigente», 5 derogaciones implícitas). La detección se ancla ahora al principio del texto. El guion de prueba de la tarjeta (`e81f7dec`) no definía `window` ni `document.addEventListener`; corregido (no comprobado si habría fallado en la Action).

**Subida del 08/12/2026**: las recomendaciones 4 a 6, la corrección de «Después» (`aa42f69b`) y las anotaciones del BOE (`8c11ab25`, `421b5ace`) quedan en GitHub, sin publicar; donde una entrada de ese día diga «sin subir», ya está subido.

**Recomendaciones 4 a 6 del análisis (en `main` y sin publicar)**: «Detalle y fuente» con rótulo en 18 filas (una línea a 360 px); cifra a la vista en «Qué pasó con los decretos-ley» y «Qué pasó después» (Legislatura, 6,19 pantallas a 390 px); en 205 tarjetas, «En vigor desde …» sustituye a «Después: nada aún», solo si el BOE no registra cambios ni notas y la fecha no es calculada. El revisor detectó antes del commit que la primera versión lo hacía también en normas con nulidad o notas de derogación. Pruebas: 461 pasan, 20 se saltan sin Node.

**Tres arreglos de la web móvil (sin publicar)**: «Cómo leer» sin scroll horizontal (la cadena pasa a vertical hasta 900 px); «cuanto más oscuro» cambia a «cuanto más destaca el cuadrado», que era falso en modo oscuro; la fuente «BOE» queda bajo el dibujo de ley y decreto-ley. Entrada en «Correcciones». Pruebas: 460 pasan, 19 se saltan sin Node.

**Rediseño móvil, R2 rama B (en `main` y subida, sin publicar)**: commits 6b280bbf (duplicados en «Con umbral fijo» y «Legislatura»), ddba05b9 (ficha: línea «Sin datos todavía»), 00c58030 (página propia `correcciones.html`), 6d9f8766 (retirada de «En un vistazo» con redirección desde `vistazo.html`; tres enlaces en «La legislatura»), d29bd58e (arreglos de la revisión), c87686c6 (fuera las aperturas de decretos-ley, Senado y «Qué pasó después»; «La legislatura» con tres bloques que ya no repiten «La legislatura en pocas frases»), 39fad1ce (el dibujo de cuadrados de leyes y decretos-ley vuelve a «Cómo leer»), 41b58145 (en la entradilla de «La legislatura», sin la frase que remitía a otras páginas), 683f9bce (ficha: «Sin datos» sin «todavía»; el resumen dice que ningún veto impidió la publicación). A 390 px: Legislatura 6,72 → 6,00 (meta ≤6, cumplida); Con umbral fijo 4,43 → 3,90 (meta ≤3,6, no cumplida; sin más recortes). Pruebas: 460 pasan, 19 se saltan sin Node.

**Rediseño móvil, R2 rama A (en `main` y subida, sin publicar)**: años sin Presupuestos en tabla (Dinero); una sola tarjeta de norma en portada, buscador y Explorar, con el recorrido en una línea. El encargo pedía cortarlo con «…», pero a 360 px ocultaba derogaciones, Constitucional o pendientes en al menos 83 tarjetas: el último paso y el del Congreso derogado o pendiente no se recortan, y se dice «derogación (total o parcial)». Pie de dato: línea «No dice:» (con dos puntos, para no cambiar el sentido) y fila «Detalle y fuente»; la fuente queda dentro, salvo en «pocas frases». Quitados 4 avisos que repetían las ideas generales. A 390 px: Legislatura 6,72, Umbral 4,43, Dinero 3,06, portada 2,37. Pruebas: 453 pasan, 18 se saltan.

## Hecho el 07/12/2026

**Rediseño móvil, R1 (rama `r1-movil`, sin subir)**: cabecera de una fila con botón «Menú» (`web/menu.js`); portada centrada en la semana; principios en `como.html` y línea al pie; Explorar por alcance con 10 resultados y «Ver las N». Recorte de la portada: «Qué ha pasado con normas anteriores» pasa a Explorar; cifras más cortas; «En un vistazo» en un enlace; fuera el párrafo repetido de fuentes; «Esta semana» solo en la edición más reciente (así deja de quedar fijo en semanas antiguas). Medida: 2,50 pantallas a 390 px, 2,64 a 360 px, semana S48 ~2,7 (con la bienvenida visible, algo más). Pendiente: decisión sobre acortar las cifras de la legislatura (ver ESTADO) y visto bueno de los textos nuevos. Pruebas: 443 pasan, 18 se saltan.

**Fase 3, paso 4: «Lo que la norma encarga» en la legislatura** (cc55b2c9 y 9000dd0e, publicado el 07/12; método en `como.html#encargos-metodo`): apartado en `legislatura.html` con las cifras de `boe/exportar.py` (hasta 25/11/2026). Textos aprobados por la autora. Pruebas: 419 pasan, 17 se saltan.

**Correcciones (ESTADO)**: la frase «40 de 79 plazos tienen fecha y 21 están vencidos» era errónea; de los 74 aceptados, 41 tienen fecha y 20 de plazo máximo han pasado.

**Action del 06/12 fallida y arreglada**: la ejecución programada falló (exit 128) en «Guardar los datos nuevos»: `alerta.indicadores` reescribe `alerta/alerta.html` (versionado, fuera de `datos/`) y `git pull --rebase` se negaba por cambios sin guardar. Arreglo: `git pull --rebase --autostash` en `.github/workflows/diario.yml` (7a370cb1). Relanzada a mano con «publicar»: éxito en ~30 min (`alerta/` ~5 min), commit de datos d5b5f1aa (50 ficheros) y GitHub Pages publicado con todo lo subido, incluidas las miniaturas (comprobado en la web publicada).

**Portada: «En un vistazo» con miniaturas** (85bdbe68): franja con 6 miniaturas esquemáticas, sin cifras, que enlazan a cada tarjeta de `vistazo.html`. `vistazo.js` salta a la tarjeta del hash cuando aparece tras cargar los datos. Entrada del 7/12 en «Correcciones» de `como.html` (ea0676ef). Pruebas: 362 pasan, 17 se saltan.

**Fase 3, «Lo que la norma encarga» (pasos 1 y 2)**: llamada de prueba a la API de consolidada: casi nunca enlaza ley y reglamento («SE DESARROLLA» 3 veces en 3.777 análisis), y en títulos los reglamentos de leyes de la XV casi no existen aún; por eso no hay veredictos de «cumplido/incumplido». `boe/encargos.py` (`python -m boe.encargos`) saca de las 110 leyes, leyes orgánicas y RDL estatales de la XV, desde el XML ya guardado, encargos con plazo (sujeto Gobierno o ministerio, plazo y verbo) y habilitaciones; sin preámbulo; sentido «máximo» o «a partir de»; vencimiento de fecha a fecha (±1 día). Salida: `datos/encargos_candidatos.json`. Decisiones de la autora en `datos/encargos_revisados.json`: 74 encargos con plazo «sí» (revisados uno a uno), 5 «no» y 57 habilitaciones «sí» en bloque; 40 de 79 plazos tienen fecha y 21 están vencidos a 07/12/2026. Decisiones de la autora (07/12): sin veredictos; fecha de vigencia del BOE como respaldo; fechas mostradas como «hacia el…»; «transcurridos N años» como «a partir de»; los actos de gestión (publicar relaciones en sede) quedan fuera. Sin fecha cuando cuenta desde la norma modificada o la entrada en vigor tiene varias fechas (arreglo tras revisor). Commits 9646cc24 en adelante. Pruebas: 399 pasan, 17 se saltan.

**Fase 3, paso 3: «¿Qué encarga y qué ha llegado?» en la ficha** (44e754f5): 48 leyes y RDL; solo 1 tiene una norma cuyo título dice desarrollarla y 40 tienen citas en el preámbulo. En RDL derogados se avisa, sin fechas ni normas posteriores, y el bloque se titula «¿Qué encargaba?». Entrada en «Correcciones». Frase sin resultados propuesta, pendiente de visto bueno de la autora. Anotado sin resolver: «de desarrollo de la Ley X» casaría también en una norma que modifique un reglamento de desarrollo (ningún caso en los datos). Pruebas: 409 pasan, 17 se saltan. Sin subir a GitHub.

**Encargos: citas completas y disposiciones corregidas**: 7 citas que acababan en «:» llevan la lista que sigue (campo `apartados`; `frase` no cambia). La revisión destapó que 17 candidatas tenían el `lugar` equivocado (encabezados de más de 200 caracteres y ordinales con espacio); 16 estaban publicadas. Claves remapeadas en `encargos_revisados.json` sin cambiar decisiones. Aparece una habilitación omitida (BOE-A-2025-15424), aceptada por la autora. Entrada en «Correcciones». Pruebas: 416 pasan, 17 se saltan.

## Hecho el 06/12/2026
**Página «En un vistazo»** (`web/vistazo.html` + `vistazo.js`, maqueta): 6 infografías con cifras solo de `informe.json`,
el índice y `umbrales.json`, con la misma lógica que las páginas de detalle: quién elige a quién; ley frente a
decreto-ley (con pictograma de leyes y decretos-ley); ¿quién decide qué?; ¿hay Presupuestos nuevos?; ¿cuánto tarda el
Constitucional?; ¿lo de ahora es excepcional? Fuera del menú y con `noindex`; la autora decidirá si entra.

**«¿Quién decide qué?» por temas** (`web/decide.js`): 8 temas, con tres tarjetas cada uno (1-2 etiquetas de una leyenda
de 10, frase corta y «De dónde sale»). Textos en `docs/borrador-quien-decide.md`, con las decisiones de la autora: dos
etiquetas como máximo, «Hace la ley» en Instituciones, Vivienda «Por otras vías» con desplegable de las tres vías y los
8 temas en vistazo. En la guía, la tabla anterior queda plegada; en vistazo sustituye al ejemplo fijo. En móvil, tira
deslizable de temas.

**Umbrales**: el cálculo de las tarjetas se ha movido de `umbrales.js` a `informe.js` (`tarjetasUmbral`), sin cambiar
lo que muestra.

**Correcciones**: entrada nueva en «Correcciones» de `como.html` (06/12/2026). Revisión de `revisor`: sin hallazgos
graves; «30 días hábiles» se mantiene (decisión del 24/11).

**Guía reordenada**: empieza por «Cómo funciona, en tres imágenes» (tarjetas «¿Quién elige a quién?» y «Ley o decreto-ley», ahora en `web/funciona.js`, compartido con vistazo), luego «¿Quién decide qué?» y «¿Quién es quién?» con los tres esquemas plegados (`#g-actores-detalle`; guia.js abre el plegable al llegar al ancla). Sin cambios de texto. Novedad añadida a la entrada del 6/12 de «Correcciones».

**El dinero público con «lo esencial»**: cada sección de `dinero.html` empieza por una o dos frases, una imagen sencilla (casillas por ejercicio y pictograma de créditos; barra ingresos/deuda; barra sanidad/educación/resto) y «lo que no dice»; todo lo anterior, sin cambios de texto, en «Más detalle». Funciones comunes en `informe.js` (`pintarImagenSinPresupuestos`, compartida con vistazo; `pintarBarraEsencial`). El Sankey se repinta al abrir su desplegable. Revisor: el tramo de «lo que no dice» sobre la deuda solo sale si hay dato. Página de unos 6.700 px a 1.900. Pruebas: 360 pasan, 17 se saltan.

**Los tribunales: lo esencial primero**: `tribunales.html` en dos bloques («Qué dijeron los tribunales»; «Qué decidió el Tribunal Constitucional», ahora bloque propio con ancla `#sentencias-tc` en su h2). Cada uno empieza por una o dos frases, una imagen sencilla (barra Constitucional/Supremo; pictograma de admisiones con sentencia y regla de días), «lo que no dice», y «Más detalle» con todo lo anterior y la fuente. Dibujo del Constitucional movido a `informe.js` (`pintarImagenTribunales`), compartido con vistazo. Prueba `test_tribunales_se_lee_en_dos_capas_y_comparte_la_imagen_con_vistazo`. Pruebas: 361 pasan, 17 se saltan. La autora aprobó los textos de las tarjetas y de tribunales; subido a GitHub el 06/12/2026 con los tres commits anteriores (5abbab91, 21995be1, 2dcf3d29).

## Hecho el 05/12/2026
**Explicador «¿Quién decide qué?»** (`web/guia.html#g-decide`, backlog 2.5, pieza 2): qué hacen el Estado, las
comunidades y los ayuntamientos en los 8 temas de la web, con el artículo de cada casilla (Constitución 81, 133, 148,
149, 156, 161 y DA 1.ª; Ley de Bases del Régimen Local 7.4, 25.2 y 26.1; Haciendas Locales 59), comprobado contra el
texto consolidado del BOE. Sorpresa: el 25.2 llega ya a la letra q) (Ley 4/2026, discapacidad). `revisor` quitó lo
que iba más allá de la letra (p. ej. «el País Vasco y Navarra tienen un régimen propio», que la DA 1.ª no dice).
Enlaces desde la ficha y la guía; novedad en «Correcciones». Pendiente de la revisión de la autora.

**Fase 2 en la web: «¿A quién obliga y quién la aplica?»**, pregunta nueva de la ficha en dos capas (lo esencial;
en el detalle, el motivo, el «Ámbito de aplicación» copiado, cada regla del 149 con su matiz, el aviso de «depende» y
«Lo que este dato no dice»). `boe.guardar.derivados_de_texto` calcula el campo `competencias` (también en la Action)
y `exportar` lo lleva al detalle de cada ficha. «¿Con qué competencia?» copia la disposición entera cuando sigue en
más apartados (60 normas; antes solo el primero). El bloque competencial ya no sigue por el preámbulo (3 normas
cambian: `estado` 751, `depende` 373, `sin_dato` 1.978). `completar_textos_oficiales` conserva el orden de las claves.
Método en «Cómo se ha hecho» (`#competencias`) y novedad en «Correcciones».

**Fase 2, decisiones de la autora sobre competencias** (`docs/borrador-competencias.md`, apartado 5; aún sin
conectar a la web). Criterio: la opción más neutra, dejando ver que puede haber ambigüedad. «¿Quién la aplica?» tiene
un valor nuevo, `depende`, para las 14 reglas del 149 marcadas [interpretación] (con su matiz en el motivo y el aviso
`AVISO_DEPENDE`: es nuestra lectura y el Tribunal Constitucional puede matizarla) y para títulos que mezclan
repartos (se muestran las partes). Cifras: `estado` 821 → 750, `compartida` 478 → 174, `depende` 375. Los matices
que nombraban comunidades concretas se han dejado en lo que dicen la Constitución y los estatutos. Providencias del
Constitucional: «aún no decide el fondo» y, si se invoca el 161.2, que la norma queda suspendida (23). «sector» dice
que es lectura del epígrafe. `boe.extractos.articulos_149` lee ahora «149.1.21.º y 24.º», «reglas 6.ª… y 14.º»,
«149.1, apartados 1.º y 25.º» y «artículo 149, apartado 1, numerales»; regenerados los `textos_oficiales` (14 normas
completan `competencia.articulos`). Al conectar la web, explicarlo en «Cómo se ha hecho».

**`docs/ESTADO.md` acortado** (9.666 → 5.205 caracteres) para que llegue entero al arrancar una sesión de Claude: antes se
cortaba y no llegaba «Cuidado», que ahora va primero. Fuera los pasos ya hechos; el detalle (cálculos a mano anuales,
recálculo de `alerta/` en la Action, decisiones de «Con umbral fijo» y `censo_madrid/`, dos rarezas), a `docs/REFERENCIA.md`.

**«Con umbral fijo», nueva página de la web** (`web/umbrales.html`, `umbrales.js`). Lleva a la web los tres
indicadores de `alerta/` con el lenguaje que eligió la autora: cada uno dice «por encima» o «por debajo del umbral» y
cuántas veces se superó en toda la serie, sin «alerta», «rojo» ni estado general. `boe.exportar.leer_umbrales` pasa
de `datos/alerta/alerta.json` a `web/datos/umbrales.json` solo lo necesario (votaciones en cifras agregadas, sin el
sentido de cada grupo). Enlace en el menú de todas las páginas, en la portada y en la Guía; método en «Cómo se ha
hecho» y novedad en «Correcciones». La Action recalcula `alerta/` cada domingo antes de exportar; si falla una
fuente, la web sigue con lo de la semana anterior. Estilos de la maqueta pasados a `estilos.css` (la CSP no admite
estilos ni scripts en línea).

**Alerta democrática, prueba de concepto** (`alerta/`, aparte de la web). Sale de la propuesta externa del 30/11
(`CONTEXTO.md`), quedándose solo con lo que dicen las fuentes oficiales. Senado, Tribunal Constitucional, CGPJ/CENDOJ y
Junta Electoral Central pasan a contar como fuentes oficiales en `CLAUDE.md` y en la skill `revisar`. Tres
indicadores con umbrales en `alerta/LIBRO_DE_CODIGOS.md` (v0.1):
- **Decretos-ley por año** desde 1977, con el buscador del BOE. Las páginas ELI no sirven: en 1977 llegan solo a
  junio. Coincide año a año con la serie de la propuesta salvo 2026 (45 frente a 41, dato antiguo) y ocho números
  que el buscador no encuentra. Umbral, percentil 90 de 1983-2015: 21,6. **Rojo**: 45 en 2026.
- **Renovación del CGPJ** (desde 1996, diez y diez vocales el mismo día) **y del Constitucional** (por tercios desde
  1995, con la resta del retraso de la LOTC 16.5 desde la LO 8/2010). CGPJ: 2.064 días de retraso entre 2018 y 2024.
  El tercio del Senado del Constitucional lleva 354 días vencido (16/12/2025), sin alerta hasta pasar de 365.
- **Reformas de la LOREG** (26, según la consolidada), comparadas con las 14 convocatorias de elecciones generales
  desde 1986 (BOE, artículo 2 de cada real decreto). La regla de la propuesta exigía etiquetar a los grupos como
  gobierno u oposición. La autora eligió otra (libro de códigos 0.2): rojo si una reforma entra en vigor menos de un
  año antes de unas generales, con la votación de tres quintos (210) como contexto. **Rojo**: la LO 2/2026 entró en
  vigor el 03/07/2026, 149 días antes de las del 29/11/2026, con 312 votos a favor. Base histórica: 14 de 26 reformas
  cumplen la regla, con gobiernos de todo tipo.

Estado general: alerta (dos en rojo). Descartados: V-Dem y RSF (no oficiales) y el discurso de los dirigentes (por decisión
de la autora, para no interpretar). Junta Electoral Central, CENDOJ y congreso.es responden 403 a las peticiones
automáticas y no se salta el bloqueo. Los nombramientos se guardan sin nombres de personas. Página local
`alerta/alerta.html` (vista previa «alerta», puerto 8010) y `tests/test_alerta.py`.

**Censo electoral de Madrid frente al padrón** (`censo_madrid/`, herramienta aparte de la web; commits `4ad42ae` a
`48e2d96`). Compara por distrito y sección los electores residentes (CER) del fichero de mesas de Interior con los
españoles de 18 o más empadronados (datos.madrid.es). Solo agregados, supresión de celdas de menos de 10 personas y
z-score robusto (mediana y MAD, umbral 3,5) para marcar secciones atípicas. Llegó como parche sin probar contra las
fuentes reales; la revisión y la llamada de prueba encontraron:
- La participación usaba el segundo avance (posiciones 59-65, las 18:00), no el total: ahora votantes = blancos +
  nulos + candidaturas. Confirmado con el `FICHEROS.rtf` que va dentro del ZIP.
- El CERA va al municipio 999, no al distrito 99 (el filtro por municipio ya lo excluía). La sección son tres dígitos
  más un espacio o letra: se toman los tres dígitos.
- El padrón trae la edad «100 o +», que se leía como 0 y dejaba fuera a 1.865 centenarios.
- infoelectoral responde 403 (desafío de Cloudflare) a la descarga automática: el ZIP se baja a mano (README).
- El padrón se publica mes a mes desde 2014; se usa el de enero del año de la elección.

Primer cruce (generales del 23/07/2023): 2.367.120 electores CER frente a 2.352.243 españoles de 18 o más (ratio
1,0063; por distrito, de 1,003 a 1,015); 2.450 secciones cruzan, 1 sin pareja; 20 atípicas, casi todas con más
electores que padrón (hasta +10 %) en Vicálvaro, Hortaleza, Villaverde y Villa de Vallecas. Hipótesis sin comprobar:
vivienda nueva y mudanzas entre el 1 de enero y el cierre del censo. Como las ratios están muy juntas, |z| > 3,5
equivale a desviaciones de solo un 3-4 %. Decisión de la autora: los resultados (`datos/censo_madrid/`) no se
publican ni se versionan (`.gitignore`), porque las cifras por sección marcadas como «atípicas» se prestan a malas
lecturas. Interior (infoelectoral) y el Ayuntamiento de Madrid (datos.madrid.es) pasan a contar como fuentes
oficiales en `CLAUDE.md` y en la skill `revisar`.

## Hecho el 30/11/2026 (aplicado el 05/12/2026)
Formato español en los gráficos (`app.js`): `Chart.defaults.locale = "es-ES"`, ejes lineales y etiquetas de los
tooltips con `miles()` («1.000», «2,5»); los ejes y tooltips con formato propio (porcentajes, millones) no cambian.
Prueba nueva: `test_los_graficos_usan_el_formato_espanol`. Decretos-ley sin votación: `decretosSinVotacion()` en
`app.js` suma a los que constan sin votación en `legislatura_xv.json` los publicados después de la última consulta al
Congreso (total de `cifras_legislatura.rdl` menos convalidados y derogados): 9 en vez de 5. Al regenerar
`boe.legislatura` vuelve sola al dato del Congreso. La portada lo dice en su tarjeta y «La legislatura» usa la misma
cifra en sus tres frases; el resumen nombra también los publicados después de la consulta. Corrección y mejora
anotadas en «Correcciones». Hecho en una sesión externa y entregado como parche.

## Hecho el 29/11/2026
«La legislatura en pocas frases» (`legislatura.js`, `frasesLegislatura`): bloque arriba de `legislatura.html`, una
frase por apartado con enlace (`#informe-meses` es ahora el ancla de «Mes a mes»). Plantillas sobre `informe.json` e
`indice.json` (`legislatura.resumen`), sin IA; una frase sin datos no sale. `boe.informe`: `ritmo.tras_disolucion` (de
la disolución al último día publicado, incluido) y `rdl_cada_30_dias` en cada tramo. Cifras: 18 RDL y 142 RD en 54 días
tras la disolución (10 RDL cada 30 días, frente a 1,7 con el Gobierno formado). Pasada por la lista «Contra las
malinterpretaciones»: el «no dice» avisa de que no compara con otras legislaturas ni explica por qué cambian las cifras.
Nació de una lectura de la legislatura con los datos de la web: falta sobre todo un punto de comparación (la XIV
legislatura calculada igual).

Fase 1 de 4 de «una web más sencilla sin perder el detalle»: bloques en dos capas. Patrón en `estilos.css`
(«Bloques en dos capas»: `.esencial`, `p.no-dice`, `details.mas-detalle`, `p.fuente`, `.ideas-fijas`), pensado
para aplicarlo después a `dinero.html` y `tribunales.html`. Portada: «La legislatura en cifras», «¿Quién decidió?»
y «Qué ha pasado con normas anteriores». «La legislatura»: Quién decidió, Cuándo entran en vigor (bloque propio,
`#vigencia` es ahora la sección), decretos-ley, leyes y Senado, Qué pasó después y correcciones. Lo esencial sale
de cifras que ya estaban en `informe.json`/`indice.json`; nada se borra, pasa a «Más detalle». `informe.js` abre
el `<details>` si un ancla cae dentro y ajusta los gráficos al desplegarlo. Las dos ideas fijas («Más normas no es
mejor gobierno», «Legislar no es aplicar») en la portada, `legislatura.html` y `guia.html`. Lista fija «Contra las
malinterpretaciones» en la skill `revisar` (`references/contenido.md`). Repaso: «se aplican» → «entran en vigor»
en los textos de entrada en vigor y en la guía; fuera «con las Cortes ya disueltas» tras «el mes con más reales
decretos» (se leía como causa); el porcentaje de entrada en vigor dice su total y cuántas quedan sin dato.
Entrada en vigor calculada (`exportar.vigencia_desde_frase`, campo `vigencia_calculada` solo si falta
`fecha_vigencia`): mismo día, día siguiente (en el BOE) o fecha escrita; fuera excepciones, apartados, plazos,
«efectos» y diarios autonómicos. Validada contra `fecha_vigencia`: 1.512 de 1.516 (los 4 distintos, erratas del BOE).
14 fechas nuevas. De las 1.051 normas sin fecha, 1.022 no tienen frase de entrada en vigor (resoluciones, órdenes,
correcciones, tribunales): no se les supone ninguna regla (p. ej. los 20 días del Código Civil).
Tira con más protagonismo (recuadro «En resumen» en la ficha y el titular principal, `tiraEnLinea` en la lista de
«Explorar») y para los acuerdos internacionales: campo `acuerdo` (`guardar.acuerdo_de_texto`: autorización del art.
94.1 y la fórmula «expido el presente instrumento de…», no las cláusulas genéricas; `--acuerdos` completó los 328, 1
XML descargado): 21 con Cortes, 13 ratificaciones, 10 adhesiones, 1 aprobación. La firma sale del título («hecho en…»),
no de `fecha_disposicion` (en un instrumento es la del instrumento). 230 de 283 con fecha entran en vigor antes de
publicarse. Leyes autonómicas: «La aprueba el parlamento» pasa de «sin dato» a hecho.
Arreglo en `informe._RANGO_EN_TITULO`: llevaba un carácter de control (retroceso) en lugar de `` desde 0435bf2 y no
casaba nunca, así que toda corrección de Exteriores sin enlazar contaba como de acuerdo internacional; además incluía
«Acuerdo», que habría contado como «otra» la del acuerdo con la UNESCO. Sin «Acuerdo» y con ``, la cifra publicada
(27 de 28) no cambia.
Correcciones de errores del BOE enlazadas: campo `corrige` (`guardar.corrige_de_raiz`, de
`analisis/referencias/anteriores` con palabra «CORRECCIÓN de errores/erratas»; solo en las correcciones; las ya
guardadas, con `python -m boe.guardar --corrige`: 169, sin descargar nada) y `exportar.enlazar_correcciones` (fecha y
titular de la corregida y `corregida_por` en ella). 164 de errores y 5 de erratas; 153 corregidas están en nuestros
datos. En la web: tira «Norma corregida → Corrección» y correcciones en «¿Qué ha pasado después?» y «Después». Las normas
corregidas de tipo «otra» (p. ej. acuerdos internacionales) siguen sin tira; su «¿Qué ha pasado después?» sí lo dice.
«Correcciones» como línea de tiempo (`como.js`, `pintarCorrecciones`): cada `<li>` de `como.html#correcciones` lleva
`data-tipo` (novedad, correccion, mejora; puesto a mano leyendo las 50 entradas: 28, 13 y 9) y, si una novedad incluye
una corrección, `data-tambien="correccion"` (6). `tests/test_web.py` exige el tipo en cada entrada nueva.
Paso «Después» en el recorrido (`pasoDespues`, `GRUPOS_DESPUES`): Constitucional (con cuántas nulidades), derogación,
recursos (solo si no hay sentencia, porque no se pueden casar uno a uno), cambios, desarrollo y correcciones, contando
normas distintas; no cuenta la publicación de la convalidación ni «Se declara» sin sentencia. Un RDL derogado dice
«el BOE publica su derogación por el Congreso». Sin versión consolidada, «sin dato» (omitido en la tira compacta).
Solo 652 de 3.843 normas tienen versión consolidada. Corregido después: en los RDL derogados, «¿Qué ha pasado
después?» decía «Otra norma la deroga» por la resolución del Congreso que publica la derogación
(`esDerogacionDelCongreso`: RDL derogado + «Se deroga» + texto «por Resolución de…»; 10 RDL con versión consolidada).
«El recorrido» de cada norma (`app.js`, `recorrido` y `pasosRecorrido`): tira de pasos en la ficha y en los titulares
de portada (compacta en los secundarios; en columna en el móvil). Cinco estados (hecho, pendiente, en contra, neutro,
sin dato), con icono y texto para lectores de pantalla, sin rojo. Solo datos ya publicados en la ficha (`congreso`,
`tramitacion`, `senado`, `votacion_ley`, `fecha_vigencia`); sin tira para tribunales y acuerdos. Clase CSS `.tira`
(`.recorrido` ya era de la Guía). Comprobado en el navegador con RDL 6/2023 (convalidado, tramitación caducada),
7/2023 (derogado), 25/2026 (Diputación Permanente), la Ley Orgánica de amnistía (veto levantado) y una ley con
enmiendas del Senado. Sin Node en el portátil: la lógica no tiene prueba automática.
Portada que destaca los puntos fuertes (sin cambiar datos ni páginas): «La legislatura en cifras» en lugar de «Más
allá de la semana» (`portada.js`, `pintarCifrasLegislatura`; datos en `indice.cifras_legislatura`, que
`exportar.cifras_portada` saca de `informe.json` para no cargar sus ~100 KB en la portada; sin datos quedan los enlaces
fijos), línea «quién decidió» bajo cada titular (`lineaDecision`) y línea de fuentes, correcciones y «Avisar de un
error» arriba. En el móvil, las cuatro tarjetas van en una tira que se desliza de lado.
Arreglos de claridad tras la revisión de la web (sin cambiar ningún dato; nota en «Correcciones» de la web):
- Titulares cortos (`boe.resumir.titular_corto`): fuera «, aprobado por el Real Decreto Legislativo N/AAAA» y, si
  el titular no cabe, «Se modifica(n) A, en materia de X» pasa a «Se modifica(n), en materia de X, A» (mismas
  palabras). Cambian 47 titulares de la legislatura; el del RDL 42/2026 pasa de «…aprobado por el Real Decreto
  Legislativo…» a «Se modifican, en materia de adaptación y reducción de jornada, de permisos por duelo…». Las
  frases `textos_oficiales.objeto` no sirven aquí: los reales decretos-ley de la semana no la tienen.
- «¿Quién decidió?» de la portada: decretos-ley «pendientes de convalidar en el Congreso (tiene 30 días hábiles)»
  si todos siguen en plazo (`congreso.estado`); las decisiones de tribunales, aparte y explicadas.
- Ficha y portada: «Lo que dice la propia norma en su preámbulo»; la etiqueta de impacto lleva «(estimación)» y
  enlaza a `como.html#clasificacion`; `dinero.html` aclara que «presupuestado frente a gastado» pendiente es del Estado.

Fase 2, parte de datos (sin conectar a la web; pendiente de la revisión de la autora): `boe/competencias.py`
clasifica cada norma en «¿A quién obliga?» (con reglas sobre rango, epígrafe, título, tribunales y créditos, y el
párrafo «Ámbito de aplicación» copiado tal cual en 477 normas) y «¿Quién la aplica?» (origen y título competencial
del 149.1 CE que cita la norma, con sus apartados de «carácter básico»). Cifras, casos dudosos, tabla del 149.1 y
decisiones en `docs/borrador-competencias.md`; pruebas en `tests/test_competencias.py`.

El commit retenido de las reformas de la Constitución (`9b5e8cd`) se subió sin querer con la fase 1 y se retiró con
`33ec6a8` antes de publicarse en la web: con las votaciones, `git revert 33ec6a8`.

## Hecho el 26/11/2026
Importes de los créditos extraordinarios y suplementos (prioridad 5, pieza 2): `boe/importes_creditos.py` (importe
con su unidad, a dónde va por la clasificación económica, avisos), página de revisión interna
(`boe/pagina_creditos.py`) y, por decisión de la autora, solo la cifra segura de cada norma en su ficha, sin totales.
Código de las votaciones de las 2 reformas de la Constitución (expedientes 100 y 101, por la portada del boletín);
falta el dato (congreso.es respondía 403). Detalle en el backlog, «Pendientes técnicos».
Revisión de legibilidad con el plugin Design: ficha de los créditos más corta y clara; arreglado el bloque que se
cortaba entre apartados (dos cifras incompletas, ahora sin cifra: 103 seguras) y «Los tribunales» (271 → 268).
RDL 8/2023 investigado: la web ya daba el resultado del BOE (convalidado); corregido `boe.importes_creditos`, que
leía el resultado de los decretos-ley de `convalidaciones.json` en vez de `boe.legislatura`.
Entradillas de legislatura, dinero, tribunales y guía acortadas: ya no repiten el índice de la página.
Dinero: aclaración junto a la deuda nueva calculada (no es el déficit: incluye el capítulo 8 neto; ni todo lo que
se pide prestado: el capítulo 9 se refinancia y no sale en el gráfico).
Borrador «El dinero de las comunidades autónomas» (backlog 3.10): `boe/autonomicas.py` (presupuestos y liquidaciones
de Hacienda, población del INE) y `web/comunidades.js`; sin publicar, a la espera del visto bueno.
Comunidades: gráficos y «¿Quién presta el servicio?» (conciertos sanitarios, centros educativos privados; servicios
sociales e infraestructuras por tipo de gasto).

«Qué pasó después: normas cambiadas o derogadas» en «La legislatura» (prioridad 3, cierra el informe de la XV;
incluye «Las leyes que más cambian» de 2.6): `informe.cambios_despues` y `anteriores_cambiadas`, campo `cambia` en
cada norma (`guardar --cambia`, desde el XML del diario) y `boe/citadas.py` (`datos/normas_citadas.json`). Cifras y
sorpresas en el backlog, «Pendientes técnicos».

## Hecho el 25/11/2026
**Hecho el 25/11/2026** (detalle en el backlog): reorganización de la web (prioridad 7: portada ligera, «La legislatura» en tres páginas, menú de seis, «Cómo leer el BOE en llano»); seguridad y privacidad (1b); refresco por turnos de la vida de las
normas en la Action (una de cada 4 consolidadas antiguas por domingo, `consolidada.le_toca`); reintentos ante cortes en
`boe.consolidada` y `boe.congreso`; *vacatio legis* por ministerio (`informe.vigencia_ministerios`); «Qué hizo el
Senado con las leyes» (`boe/senado.py`, `informe.senado_leyes`); sentencias del Constitucional (`boe/sentencias_tc.py`,
`informe.sentencias_tc`); votación de cada ley en el Congreso (`boe/votaciones_leyes.py`, `informe.votos_grupos_leyes`);
vida de las normas de toda la XV (2024, 2025 y 2026-S1 por tandas); estado del arte de lo nuevo (backlog, «Estado del
arte general»: lo del Senado, las sentencias del Constitucional y la *vacatio* por ministerio no lo hace nadie; el voto
por grupo de cada ley, sí, tres webs) y, por eso, índice con subsecciones, la votación de las leyes junto al Senado y el
recuadro de la portada; Sankey de los Presupuestos (`boe/hacienda.py`, `exportar.leer_presupuestos`, en una sesión
paralela) y llamada de prueba de la ejecución presupuestaria (3.9).

## Correcciones registradas (también en la web)
Validador (miles con espacio y números con letra); sumario (cuarta estructura: 12 días y 10 normas perdidas en sep-oct); RDL 26 y 27/2026 (votados por llamamiento, aparecían «sin datos»). 24/11/2026: textos que daban a entender fichas de IA publicadas; sección T sin barra en el gráfico; RDL 8/2023 publicado como derogado por empate (el BOE publicó su convalidación); RDL 24, 25, 28 y 29/2026 «sin votación» (los decidió la Diputación Permanente); decretos-ley de 2023–2026 «pendientes» y sin voto por grupos. 25/11/2026: la Guía decía que «qué pasó después» solo cubría normas desde el 26/08/2026 (también 2023); fechas de «qué ha pasado después» sin año; «PSOE votaron» con un solo grupo; la nota de los tribunales decía que las sentencias del Constitucional «aún no se recogen». Sin nota en la web: un commit de documentación se llevó cambios a medias de otra sesión en `web/como.html` (deshecho y rehecho antes de subir). 29/11/2026: claridad de titulares, «¿Quién decidió?», el preámbulo, la etiqueta de impacto y la nota final de `dinero.html` (ver «Hecho el 29/11/2026»).

07/12/2026 (corregido en local, sin subir): (a) 56 normas autonómicas tenían en el recorrido «aprobada por el parlamento»; (b) `titulo_simplificado` tomaba el «por el que» de normas citadas en el título: cambian 46 titulares (44 estaban mal); (c) aparecía «null» en fichas sin recorrido.

08/12/2026 (corregido en local, sin publicar): el plazo para convalidar un decreto-ley dice siempre «30 días hábiles» (guía, portada, «Cómo se ha hecho» y notas de convalidaciones); decisión de la autora.

## Trabajo hecho del 23 al 24/11/2026 (antiguos «Próximos pasos»)
1. ~~Cerrar mejora 5~~ Hecho: `boe.legislatura` (819 días revisados). Cifras al día en el punto 16 (53 convalidados, 14 derogados, 5 sin votación; el «empate» del RDL 8/2023 era un error: el BOE publicó su convalidación).
2. ~~Versión ligera~~ Hecho (23/11/2026), hoy en `main`:
   - **Ficha en cuatro preguntas** (`web/app.js`): ¿Qué es? · ¿Por qué? · ¿Quién la apoyó? · ¿Qué ha pasado después?, una línea cada una y desplegables. «¿Quién la apoyó?» sin votación: dice quién firma (reales decretos, órdenes, resoluciones no se votan) o que no se recoge (leyes estatales y autonómicas). «A favor/en contra» = voto mayoritario de cada grupo.
   - **Leer y explorar separados**: `index.html` + `portada.js` (titulares, la semana de un vistazo como embudo en dos niveles, mosaico de las normas por tema, «La semana en datos» desplegable, y la gestión interna solo como recuento con enlace a «Explorar» filtrado (`?impacto=Técnico`); gráficos en SVG/HTML sin Chart.js) y `datos.html` + `explorar.js` (hoy: gráfico por sección y lista con filtros). La edición viaja en `?e=`; las fichas se enlazan con `#BOE-…` en ambas páginas. La legislatura tiene su página: `legislatura.html` + `legislatura.js` (no depende de la edición: `PAGINA.sinEdicion` en app.js). Desde el 24/11/2026: «Cómo se ha hecho» en `como.html` + `como.js` (glosario y estado de las fichas; `datos.html#como` redirige) y `guia.html` (estática, sin JS: qué responde cada parte, alcance de los datos, lo que falta; mantenerla al día al añadir o quitar piezas). Explorar ya no tiene la matriz tema × impacto ni las votaciones de la semana (duplicaban el mosaico y la ficha).
   - **Carga**: la portada descarga ~150 KB (antes 1,9 MB).
   - Gráficos en la portada (23/11/2026): **embudo en dos niveles** (barra con todo el BOE de la semana y la astilla de las normas generales; debajo, ampliadas, un cuadrado por norma coloreado por impacto. Sustituyó a una cuadrícula de un punto por publicación, donde las que te afectan —0,9 %— no se veían; quitar los anuncios solo lo subía al 1,6 %) y **mosaico** (un cuadrado por norma, por tema y coloreado por impacto; abre la ficha). Sustituyen a las cifras con barra y a «Por temas». Reparto acordado: la portada engancha (2 gráficos), «Explorar» analiza; como mucho un gráfico por pantalla y con su frase de lectura. Resuelto el 24/11/2026: la matriz de «Explorar» repetía el mosaico y se quitó.
   - **Qué ha pasado con normas anteriores** (portada, 23/11/2026): cada edición lista lo ocurrido esa semana a normas ya publicadas (votaciones del Pleno y acuerdos de la Diputación Permanente sobre RDL; modificaciones, derogaciones, etc. de «vida de la norma»), calculado en `exportar.seguimiento_semanas`. Motivo: quien lee cada semana no vuelve a fichas antiguas. Límite resuelto el 24/11/2026: el hueco S42–S46 se rellenó (ahora hay 14 ediciones, S35–S48).
   - Titulares cortos por reglas en portada y listas (`boe.resumir.titular_corto`, máximo 120 caracteres, sin añadir palabras).
   - Decisión (23/11/2026): `main` es la versión ligera; las variantes anteriores quedan como etiquetas (ver «Repositorio»).
3. ~~Gráficos de la legislatura~~ Hecho (23/11/2026): hoy en «La legislatura», decretos-ley por tema y resultado, y tamaño (normas que modifica) frente a margen. Hallazgo: de los 11 votados en el Pleno que modifican 10+ normas se derogaron 6; de los 45 más pequeños, 8 (pocos casos; no se interpreta el porqué).
4. ~~Estado del arte de «qué hace el Congreso»~~ Hecho (23/11/2026); la fase A queda **aparcada** en el backlog.
5. ~~Publicar la web~~ Hecho: GitHub Pages, repositorio público, licencias MIT y CC BY 4.0.
6. ~~Diseño para el público general~~ Hecho el 24/11/2026 (sección 0 del backlog), todo fusionado en `main`: icono SVG y vista previa al compartir (`web/imagen-compartir.png`, generada con `herramientas/imagen_compartir.py`; URLs absolutas de `hadadepie.github.io/boe-en-llano`; la vista previa de cada ficha sigue siendo la genérica), título de pestaña con el titular, botón «Compartir», bienvenida cerrable, seguimiento agrupado (máx. 4), iconos Lucide por tema, buscador (`buscar.json`), cabecera fija, franja de color por tema, y «Te afecta a ti» renombrado «Afecta a mucha gente». Quedan solo los «más grandes»: tipografía propia (la guía y el RSS ya están).
   - Hueco S42–S46 rellenado y la portada abre la última semana completa mientras la en curso tenga menos de 3 días con datos (`edicionPorDefecto()` en `app.js`). La Action es semanal: la edición en curso se completa cada semana.
7. ~~Decisiones que se votan (2.3 del backlog)~~ Hecho y fusionado el 24/11/2026: filtro «¿Se votó?», línea «¿Quién decidió?» en la portada y explicación en el método. Las cifras de votación de las leyes quedan fuera por ahora (2 de 343 normas son leyes estatales): ver 2.3b.
8. **Todo lo pendiente está en `docs/BACKLOG.md`** (24/11/2026), con el método para cada propuesta (estado del arte → llamada de prueba → prototipo → decidir) y dónde se quedan cortos los datos: mejoras cortas (decretos-ley votados por la Diputación Permanente, sección T, comprobar `buscar.json` en la Action, IA, coaliciones, RSS…), ampliaciones («qué hace el Congreso» A y B, las decisiones que se votan) y proyectos paralelos (Comunidad de Madrid y tiempos de desarrollo autonómico; gasto público; promesas del Plan Anual Normativo frente a lo aprobado; normas en el Tribunal Constitucional; transposición de directivas; empleo público; convenios; consultas públicas). Relaciones público-privadas: solo entre instituciones o en cifras agregadas oficiales (ver backlog).
9. **Prioridades y enfoque** (24/11/2026, confirmadas): tras revisar el estado del arte (cinco webs resumen el BOE a diario con IA; El Congreso en tu mano y Bocal ya cubren las votaciones por grupo), la apuesta es informes y gráficos guiados y competencias, sin enlazar a webs ajenas. Orden: fichas sin IA con «¿Con qué competencia?», ajustes pequeños, informe de la XV legislatura, explicador «¿Quién decide qué?»… Ver «Prioridades» y 2.4–2.5 en `docs/BACKLOG.md`.
10. ~~Fichas sin IA (prioridad 1)~~ Hecho el 24/11/2026: `boe.extractos` copia del texto oficial el objeto, la entrada en vigor y el título competencial (paso `guardar`, campo `textos_oficiales`; recalcular con `python -m boe.guardar --textos`). La ficha muestra «Según la propia norma: …» en «¿Qué es?», «Desde cuándo (copiado de la norma)» si no hay dato de consolidada, y una pregunta nueva «¿Con qué competencia?». Van en `web/datos/normas/<id>.json`, no en la semana (habría pasado de 125 a 159 KB).
11. ~~Ajustes pequeños (prioridad 2)~~ Hecho el 24/11/2026: bienvenida («a quién afecta»), «Repositorio» y «Decisiones» corregidos (repositorio público y web en Pages), canal RSS `web/datos/feed.xml` (`exportar.canal_rss`). Decidido no enlazar a webs ajenas (sus resúmenes no están contrastados, muestran votos que aquí no se enseñan y son proyectos ajenos): solo fuentes oficiales.
12. ~~Índice ligero (preparación del informe de la XV, 2.4)~~ Hecho el 24/11/2026: `indice.json` de 73 a 31 KB y ya no crece con las ediciones (cada una, ~200 bytes; 160 ediciones serían ~32 KB). Lo que más ocupa ahora es la legislatura (27 KB, fija). Siguiente: descarga completa de la XV en `datos/` (decidido junto con la web, no aparte).
13. ~~Descarga de la XV~~ Hecha y fusionada (24/11/2026; la rama `datos/xv-completa` ya no existe): `python -m boe.guardar 2023-08-17 2026-08-24`, registro en `exploracion/descarga_xv.log`, revisión con `exploracion/revisar_descarga.py`. Pruebas previas: septiembre de 2023 (39 normas, Gobierno en funciones) y marzo de 2024 (81). A mitad: 3.094 normas, todas con texto.
14. Hecho mientras descargaba (24/11/2026, con pruebas; la entrada en vigor ya está en el informe, los tribunales aún no en la web): `boe.tribunales` (clasificador de decisiones judiciales: tribunal, tipo, decisión, quién promueve por categoría, norma afectada, suspensión del 161.2; 191 decisiones medidas) guardado al descargar; `boe.vigencia` (*vacatio legis*: 65,7 % al día siguiente, 13,1 % el mismo día, 8,9 % tras un plazo); sección `T` como «TC» en el gráfico por sección (`?v=2026-11-24n`); prueba con Hacienda: el Sankey de los Presupuestos es viable con su Excel consolidado. Prioridades nuevas: tribunales (4) y dinero público (5); ver `docs/BACKLOG.md`.
15. **Informe de la XV, primera parte** (24/11/2026): «La legislatura» empieza con «Quién decidió» (cuatro gráficos y la lista de leyes; `legislatura.js?v=2026-11-24o`, `estilos.css?v=2026-11-24o`). Falta «qué pasó después» (vida de la norma por tandas, tribunales).
16. **Guía y menos duplicados** (24/11/2026): menú con «Guía»; `?v=2026-11-24p`. Visto al revisar: la pieza de votaciones de la portada solo existe en semanas desde septiembre de 2026 (las convalidaciones semanales vienen de `boe.congreso`, que solo cubre las normas recientes; las de toda la XV están en `legislatura_xv.json`). ✅ Hecho el mismo día: `boe.congreso --desde 2023-08-17` (56 votaciones del Pleno con voto por grupos; `DIAS_PLAZO` 60 porque el plazo es en días hábiles) y `boe.tramitacion` (43 decretos-ley tramitados como proyecto de ley, todos «Caducado 04/11/2026»). `boe.legislatura` toma el resultado del acuerdo publicado en el BOE cuando existe (y el órgano, del texto de la resolución) y guarda la `discrepancia` si no coincide con el Congreso (RDL 8/2023: 171-171 en los datos abiertos, convalidado según el BOE). Cifras: 53 convalidados, 14 derogados, 5 sin votación (37–41/2026). **Tras una descarga grande, pasar también `congreso`, `tramitacion` y `legislatura --rehacer`.**
17. **Cómo votó cada grupo** (24/11/2026): `informe.votos_por_grupo` → `informe.json` (`votos_grupos`) → gráfico al 100 % y tabla en «La legislatura». Posición = mayoría del grupo («Dividido» si empatan); Mixto sin desglose por lista (listas de un diputado = historial individual). `?v=2026-11-24r`.
22. **Créditos en la ficha** (24/11/2026, noche): `exportar` lleva `creditos` al detalle de cada norma (no a
    la semana) y la ficha muestra en «¿Qué es?» los párrafos literales («Concede crédito extraordinario ⓘ
    (copiado de la norma, párrafo N)»), un bloque por tipo; sin «un», porque un párrafo puede conceder varios.
21. **El Senado frente al Gobierno y al Congreso** (24/11/2026, noche): `informe.senado` con los 14
    conflictos entre órganos constitucionales (12 del Senado: 6 frente al Gobierno, 6 frente al Congreso;
    2 del Gobierno frente al Senado), motivo por reglas sobre el título.
20. **Ajustes de UX y técnicos** (24/11/2026, noche): cabecera compacta en móvil (fija: 90 px, antes
    ~150; arriba, 136 en vez de 268; el aviso de la edición pasa debajo), índice en «La legislatura»,
    ⓘ del glosario en sus notas (`<span data-termino="…">`, `activarTerminos` en app.js) y siete términos
    nuevos; `herramientas/versionar.py` y `tests/test_web.py`.
19. **Parte 2 del informe y gobernar sin Presupuestos** (24/11/2026, noche): `informe.tramitados_como_ley`,
    `informe.tribunales` (agrupa las normas recurridas por rango, número y fecha: el número solo mezclaba
    leyes autonómicas distintas) e `informe.sin_presupuestos` con `boe.presupuestos` (párrafos de la parte
    dispositiva que conceden créditos; sin sumar importes). La Action no reintenta las no consolidadas ni
    calcula el antes y el después de las antiguas (`versiones --desde`). Selector de semanas por año.
18. **Action protegida** (24/11/2026): `boe.principal` solo consulta la vida de las normas de los últimos 180 días y las que ya tienen vida (antes consultaba todas: con la XV completa habría sido más de 1 h cada domingo y habría cargado de golpe el antes y el después de las antiguas). `boe.consolidada --desde/--hasta` para las tandas.
