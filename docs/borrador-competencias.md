# Borrador para revisar: «¿A quién obliga?» y «¿Quién la aplica?» (fase 2)

Borrador del 29/11/2026, **pendiente de la revisión de la autora**. Código: `boe/competencias.py` (pruebas en
`tests/test_competencias.py`). Todavía no está conectado a `boe/exportar.py` ni a la web. Para repetir las cifras:
`python -m boe.competencias` (lee los XML de `datos/crudo/normas/`, unos 2 minutos, no escribe nada).

Marcas: **[CE]** = lo dice el texto del artículo 149 de la Constitución. **[interpretación]** = lo decidimos nosotros
al resumir la regla en una sola casilla; es lo que hay que revisar.

## 1. De dónde sale cada dato

- **Todas** las normas guardadas (3.843) son de la sección I del BOE («Disposiciones generales»): `boe.guardar` solo
  descarga esa sección. Los nombramientos (II) y los anuncios (III y siguientes) no están en los datos, así que la
  sección no distingue nada.
- **¿A quién obliga?** sale de los metadatos oficiales del BOE: rango, epígrafe, título, la clasificación de tribunales
  (`boe.tribunales`) y de créditos (`boe.presupuestos`). Además, cuando la norma tiene un párrafo «Ámbito de
  aplicación», se guarda copiado tal cual (477 normas): es la respuesta con las palabras de la propia norma.
- **¿Quién la aplica?** sale del origen (estatal o autonómico) y del título competencial que la norma dice usar (la
  disposición final «se dicta al amparo del artículo 149.1.Xª…», ya extraída en `textos_oficiales.competencia`),
  más los apartados que la siguen («Los artículos 3 y 4 tienen carácter básico»). Es lo que **afirma la norma**; una
  comunidad puede discutirlo y lo decide el Tribunal Constitucional.

## 2. ¿A quién obliga? Valores y cifras reales (3.843 normas)

| Valor | Texto propuesto | Normas | % | Regla (en este orden) |
|---|---|---:|---:|---|
| `corrige` | Corrige otra norma | 169 | 4,4 | rango «Corrección (errores o erratas)» |
| `tribunal` | Es una decisión de un tribunal | 268 | 7,0 | tiene `tribunal` (165 son providencias que solo admiten a trámite) |
| `exterior` | Al Estado ante otros países | 328 | 8,5 | rango «Acuerdo Internacional» (art. 96.1 CE: publicado, forma parte del derecho español) |
| `informa` | No obliga: solo informa | 100 | 2,6 | notas diplomáticas y avisos de tratados (28); publicación de la convalidación o derogación de un real decreto-ley (72) |
| `administraciones` | A las administraciones o instituciones públicas | 300 | 7,8 | créditos extraordinarios o suplementos (51); título de organización interna: estructura orgánica, crea un comité, estatuto de un organismo, cierre del ejercicio, acuñación de moneda (237); reglamentos de parlamentos (12) |
| `caso_concreto` | A una persona o entidad concreta | 5 | 0,1 | «por el que se concede el Collar…» (Toisón de Oro) |
| `ayuda` | Reparte dinero público: obliga a quien lo recibe | 454 | 11,8 | epígrafe «Subvenciones» o «Ayudas», o «concesión directa» / «bases reguladoras» en el título |
| `sector` | A un sector concreto | 253 | 6,6 | precios de tabaco, productos petrolíferos y gas (226); circulares del Banco de España, la CNMV o la CNMC (27) |
| `general` | A quien esté en la situación que regula | 1.614 | 42,0 | rango de ley (leyes, leyes orgánicas y forales, decretos-ley, decretos legislativos, decretos-ley forales: 571; reformas de la Constitución: 2) o reglamento (real decreto, orden, decreto: 1.041) que no ha casado antes |
| `sin_dato` | Sin dato | 352 | 9,2 | resoluciones (327), instrucciones (12) y acuerdos (13) que no casan con nada: el rango no basta |

Casos dudosos vistos al revisar muestras:
- **«general» es el cajón grande** (42 %). Es correcto en derecho (una norma general obliga a quien esté en su
  supuesto), pero no dice *a quién*. Ahí ayuda el párrafo «Ámbito de aplicación» (356 de las 1.614 lo tienen), p. ej.
  BOE-A-2024-11377 (drones): «Este real decreto es aplicable en territorio y espacio aéreo de soberanía española a: a)
  Los UAS civiles…». Algunas «general» son en realidad organización o personal del Estado que el título no delata: el
  reglamento de los centros docentes de la Policía (BOE-A-2024-814), los currículos de formación militar, el
  reglamento de ascensos de la Guardia Civil (BOE-A-2024-1307).
- **Resoluciones sin dato** (327): muy distintas entre sí (actualizar un anexo del Tesoro, modelos de cuentas del
  Registro Mercantil, poder calorífico del gas BOE-A-2025-25590, carácter oficial de títulos universitarios). No se
  fuerza una categoría.
- **Tabaco y carburantes como «sector»**: los precios que publica el Comisionado para el Mercado de Tabacos o la
  Dirección General de Política Energética los aplican quienes venden; el comprador solo los paga. Es una lectura del
  epígrafe, no del texto.
- **Providencias del Constitucional** que admiten un recurso del Gobierno contra una ley autonómica: si invoca el
  artículo 161.2 CE, la ley queda suspendida. Hoy se dice «aún no decide nada», que es verdad para el fondo pero no para
  la suspensión. Ver decisiones.

## 3. ¿Quién la aplica? Valores y cifras reales

| Valor | Texto propuesto | Normas | Regla |
|---|---|---:|---|
| `comunidad` | La comunidad autónoma | 567 | origen «Autonómico» (la norma es de la propia comunidad) |
| `estado` | El Estado | 821 | concesión directa de una ayuda (402); organización del Estado o su gasto (277); caso concreto (5); autoorganización, arts. 97 o 103 CE (4); título competencial solo con reglas «Estado» de la tabla (133) |
| `compartida` | El Estado fija lo común; las comunidades lo desarrollan o lo aplican | 478 | la norma dice que es básica (25) o su título cita al menos una regla «compartida» de la tabla (453) |
| `sin_dato` | Sin dato | 1.977 | no es una norma que se aplique por sí misma: correcciones, tribunales, avisos, tratados (865); la norma no dice con qué competencia se dicta (1.108); cita solo una ley, no la Constitución (4) |

De las 2.411 normas **estatales** que se aplican por sí mismas, 1.299 (54 %) tienen respuesta y 1.112 quedan sin dato,
casi todas porque no traen título competencial: resoluciones (533), órdenes (354), reales decretos (177). El título
competencial lo traen casi todos los reales decretos-ley (75 de 76) y reales decretos (766 de 1.071), pocas órdenes
(180 de 641) y casi ninguna resolución (2 de 621). De las 21 leyes estatales ordinarias del periodo, 16 lo traen.

Casos dudosos:
- **El 149.1.13.ª** (bases de la economía) es la regla más citada (357 normas) y la que el Estado usa para sus propias
  ayudas. Con la tabla sale «compartida»; 31 normas son «compartida» solo por ella. P. ej. las bases reguladoras de
  ayudas agrícolas (BOE-A-2024-14078): muchas las gestionan las comunidades, otras el ministerio. Las concesiones
  directas ya se marcan «estado» antes de mirar el título, así que no caen aquí.
- **Mezclas**: 97 normas citan reglas de los dos tipos; basta una «compartida» para que salga «compartida» (p. ej. el
  reglamento de extranjería BOE-A-2024-24099: 149.1.2.ª, Estado, y 149.1.7.ª, laboral, que ejecutan las comunidades).
- **Carácter básico** solo aparece de forma explícita en 26 títulos competenciales (25 aplicables). Las 316 que
  mencionan «básico» lo hacen al describir la regla («bases y coordinación…»), no al declararse básicas.
- **Ayuntamientos**: no hay ninguna señal fiable en los metadatos ni en el título competencial (el 149.1 no habla de
  ellos; sus competencias salen de la Ley de Bases de Régimen Local, arts. 25 y 26). No se propone valor
  «ayuntamientos» automático: va al explicador «¿Quién decide qué?», escrito a mano.

Fallos del extractor existente que se han visto (no se han tocado, son de `boe/extractos.py`): no lee «149.1.21.º» (con
º en vez de ª) ni «artículo 149, apartado 1, numerales 15.ª y 16.ª». `competencias.reglas_149` sí los lee, pero el campo
`textos_oficiales.competencia.articulos` de esas normas está incompleto (afecta al menos a BOE-A-2024-18617 y
BOE-A-2025-15652).

## 4. Tabla de competencias: artículo 149.1 CE → quién la aplica

Columna «Normas»: cuántas de las 1.075 con título competencial citan la regla (una norma puede citar varias).
«Estado» = el artículo da al Estado la materia entera. «Compartida» = el artículo da al Estado solo las bases, la
legislación básica o la legislación «sin perjuicio de su ejecución» por las comunidades.

| Regla | Materia (resumida del artículo) | Reparto | Normas | Nota |
|---|---|---|---:|---|
| 1.ª | Condiciones básicas que garanticen la igualdad en los derechos y deberes | Compartida | 119 | [interpretación] «condiciones básicas»: el resto de la materia es de quien la tenga |
| 2.ª | Nacionalidad, inmigración, emigración, extranjería y asilo | Estado | 19 | [CE] |
| 3.ª | Relaciones internacionales | Estado | 44 | [CE] |
| 4.ª | Defensa y Fuerzas Armadas | Estado | 11 | [CE] |
| 5.ª | Administración de Justicia | Estado | 31 | [interpretación] la mayoría de las comunidades gestionan los medios materiales y el personal de la justicia |
| 6.ª | Legislación mercantil, penal y penitenciaria; legislación procesal | Estado | 40 | [interpretación] es «legislación»: la aplican tribunales y registros; Cataluña y el País Vasco gestionan sus prisiones |
| 7.ª | Legislación laboral, sin perjuicio de su ejecución por las comunidades | Compartida | 100 | [CE] el Estado legisla, las comunidades ejecutan |
| 8.ª | Legislación civil, sin perjuicio de los derechos civiles forales o especiales | Estado | 30 | [interpretación] las comunidades con derecho civil propio legislan sobre él |
| 9.ª | Propiedad intelectual e industrial | Estado | 3 | [CE] |
| 10.ª | Régimen aduanero y arancelario; comercio exterior | Estado | 15 | [CE] |
| 11.ª | Sistema monetario; bases de la ordenación del crédito, la banca y los seguros | Compartida | 30 | [interpretación] mezcla: lo monetario es del Estado, las bases del crédito y los seguros, compartidas |
| 12.ª | Pesas y medidas; hora oficial | Estado | 4 | [CE] |
| 13.ª | Bases y coordinación de la planificación general de la actividad económica | Compartida | 357 | [interpretación] el Estado la usa también para sus propias ayudas, que gestiona él (ver casos dudosos) |
| 14.ª | Hacienda general y deuda del Estado | Estado | 59 | [CE] |
| 15.ª | Fomento y coordinación general de la investigación científica y técnica | Compartida | 100 | [interpretación] el Estado fomenta y coordina; las comunidades también investigan y financian |
| 16.ª | Sanidad exterior; bases y coordinación general de la sanidad; productos farmacéuticos | Compartida | 99 | [interpretación] mezcla: sanidad exterior y fármacos (legislación) del Estado; la sanidad la gestionan las comunidades |
| 17.ª | Legislación básica y régimen económico de la Seguridad Social, sin perjuicio de la ejecución de sus servicios por las comunidades | Compartida | 76 | [interpretación] así lo dice el artículo, pero las pensiones y prestaciones las gestiona el Estado (INSS, TGSS) |
| 18.ª | Bases del régimen jurídico de las administraciones y de sus funcionarios; procedimiento común; expropiación; contratos; responsabilidad | Compartida | 84 | [CE] la aplican todas las administraciones |
| 19.ª | Pesca marítima, sin perjuicio de la ordenación del sector por las comunidades | Estado | 14 | [interpretación] la ordenación del sector pesquero es compartida (las normas suelen decir «legislación básica de ordenación del sector pesquero» y entonces salen «compartida») |
| 20.ª | Marina mercante, puertos y aeropuertos de interés general, espacio aéreo, meteorología | Estado | 31 | [CE] |
| 21.ª | Ferrocarriles y transportes de más de una comunidad; comunicaciones; tráfico; correos y telecomunicaciones | Estado | 71 | [interpretación] el tráfico lo gestionan también Cataluña y el País Vasco |
| 22.ª | Aguas que pasan por más de una comunidad; instalaciones eléctricas que afectan a otra | Estado | 18 | [CE] |
| 23.ª | Legislación básica de medio ambiente (las comunidades pueden proteger más); montes y vías pecuarias | Compartida | 97 | [CE] |
| 24.ª | Obras públicas de interés general o de más de una comunidad | Estado | 18 | [CE] |
| 25.ª | Bases del régimen minero y energético | Compartida | 75 | [CE] |
| 26.ª | Armas y explosivos | Estado | 3 | [CE] |
| 27.ª | Normas básicas de prensa, radio, televisión y medios de comunicación | Compartida | 5 | [CE] |
| 28.ª | Patrimonio cultural frente a la exportación y el expolio; museos, bibliotecas y archivos del Estado | Estado | 7 | [interpretación] el artículo permite que las comunidades gestionen esos museos y archivos |
| 29.ª | Seguridad pública, con las policías autonómicas | Estado | 48 | [interpretación] el País Vasco, Cataluña y Navarra tienen policía propia |
| 30.ª | Títulos académicos y profesionales; normas básicas de la educación (art. 27) | Compartida | 150 | [CE] las comunidades gestionan la educación |
| 31.ª | Estadística para fines estatales | Estado | 12 | [CE] |
| 32.ª | Autorización de referendos | Estado | 0 | [CE] |
| 149.2 | El servicio de la cultura | Compartida | 47 | [interpretación] competencia concurrente: Estado y comunidades |

## 5. Decisiones para la autora

1. **Los textos de cada valor** (columna «Texto propuesto»). En especial «A quien esté en la situación que regula»
   para `general`: es exacto pero poco concreto; la alternativa es mostrar siempre el párrafo «Ámbito de aplicación»
   cuando exista y el texto genérico solo cuando no.
2. **El 149.1.13.ª**: ¿«compartida» (lo que dice la Constitución) o «sin dato» cuando sea la única regla citada?
   Afecta a 31 normas.
3. **Las mezclas** (97): ¿basta una regla compartida para «compartida», o se muestran las dos partes?
4. **Las reglas [interpretación] de la tabla**, sobre todo 5.ª, 17.ª, 21.ª y 29.ª, donde el texto del artículo y la
   práctica no coinciden.
5. **Providencias con suspensión del 161.2**: ¿un valor propio o una nota en la ficha del tribunal?
6. **«sector» para tabaco y carburantes**: lectura del epígrafe; alternativa, dejarlo en «general».
7. **Ayuntamientos**: confirmar que no se intenta automáticamente y va solo al explicador.
8. **Corregir `boe/extractos.articulos_149`** con las dos formas que no lee (º y «apartado 1, numerales») y regenerar
   `textos_oficiales`, o dejarlo dentro de `competencias.reglas_149`.
