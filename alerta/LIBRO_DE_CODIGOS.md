# Alerta democrática: libro de códigos

**Versión 0.2, 05/12/2026.** Prueba de concepto, no se publica en la web. Los umbrales se fijaron conociendo los
valores actuales (vienen de la propuesta del 30/11/2026), así que no es un prerregistro puro. Desde esta versión
quedan congelados: cualquier cambio sube la versión y se anota abajo con su motivo.

## Reglas comunes

- **Solo fuentes oficiales** (CLAUDE.md). Cada dato enlaza a su documento: referencia BOE-A-… o votación del Congreso.
- **Las mismas reglas para cualquier gobierno.** Ningún indicador nombra partidos ni personas, y ninguno compara
  un gobierno con otro: cada valor se mide contra un umbral fijo.
- **Lo que se mide son hechos publicados** (normas, nombramientos, votaciones), no intenciones ni discursos. El
  indicador «Discurso de los dirigentes» de la propuesta se descarta para no tener que interpretar.

## Indicadores

### 1. Gobernar por decreto
- **Dato**: reales decretos-ley de cada año en el BOE (`alerta/decretos.py`). Se cuentan los que tienen
  publicación propia en la sección I. Los números que el buscador no encuentra se anotan y no se suponen.
- **Umbral rojo**: más decretos-ley en el año que el percentil 90 de 1983-2015, con interpolación lineal
  (el método por defecto de `statistics.quantiles(..., method="inclusive")`).
- **Año en curso**: se compara lo que lleva el año con el umbral anual; puede pasar a rojo, nunca volver.
- **Lo que no dice**: el número no dice si cada decreto-ley era urgente ni si el Congreso lo convalidó.

### 2. Órganos de control: renovación a tiempo
- **Dato**: reales decretos de nombramiento en el BOE (`alerta/organos.py`). CGPJ, mandato de 5 años (LOPJ, art.
  568.1), desde 1996. Tribunal Constitucional, renovación por tercios cada 3 años con mandato de 9 (Constitución,
  art. 159.3), desde 1995. Desde el 05/11/2010, el mandato de quien entra tarde en el Constitucional se acorta en el
  retraso (LOTC, art. 16.5).
- **Umbral rojo**: un mandato vencido hace más de 12 meses sin renovar.
- **Lo que no dice**: el retraso no dice por qué ocurre ni a quién corresponde. El acuerdo lo necesitan varias
  fuerzas parlamentarias.

### 3. Reglas del juego: reformas de la ley electoral
- **Dato**: normas que cambian la LOREG, según su análisis consolidado en el BOE (`alerta/reglas.py`), y, en la XV,
  su votación final por grupos.
- **Umbral rojo**: una reforma de la LOREG que entró en vigor en los últimos 12 meses y menos de 365 días antes de
  las siguientes elecciones generales. La entrada en vigor sale del metadato `fecha_vigencia` del BOE, y la fecha de
  las elecciones, del artículo 2 del real decreto de convocatoria. La regla se inspira en el Código de buenas
  prácticas en materia electoral de la Comisión de Venecia, aplicado a cualquier cambio y no solo a los «elementos
  fundamentales», para no tener que interpretar.
- **Contexto, no cambia el estado**: la votación final en el Congreso (solo la XV) y si llegó a tres quintos (210 de
  350), la mayoría que piden la reforma de la Constitución (art. 167) y la elección de magistrados del Constitucional
  y vocales del CGPJ.
- **Base histórica**: desde 1985, 14 de las 26 reformas entraron en vigor menos de un año antes de unas generales,
  con gobiernos de todo tipo. El rojo es, por tanto, frecuente: marca una práctica habitual, no una excepción. La autora decidió mantener la regla así (05/12/2026).
- **Lo que no dice**: cuenta cualquier cambio, también los técnicos, y no dice si la reforma afectó a esas
  elecciones. Una ley orgánica solo necesita 176 votos, así que aprobarla con menos de 210 no es irregular.

## Descartados en esta versión, y por qué
- **Calidad democrática (V-Dem) y libertad de prensa (RSF)**: no son fuentes oficiales.
- **Discurso de los dirigentes**: obliga a interpretar.
- **Registro de la Junta Electoral Central**: es fuente oficial, pero juntaelectoralcentral.es responde 403 a las
  peticiones automáticas (05/12/2026), y no se salta el bloqueo. Lo mismo pasa con el buscador del CENDOJ y con
  congreso.es.

## Regla general
- **Alerta**: dos o más indicadores en rojo en los últimos 12 meses.
- **Vigilancia**: uno en rojo.
- **Sin alerta**: ninguno en rojo.

En la web (decisión de la autora, 05/12/2026) no se usan «alerta», «vigilancia» ni «rojo», y no hay estado general:
cada indicador dice «Por encima del umbral» o «Por debajo del umbral» y cuántas veces se superó en toda la serie. La
regla general queda solo aquí y en «Cómo se ha hecho».

## Cambios
- 0.1 (05/12/2026): primera versión, sobre la propuesta del 30/11/2026.
- 0.2 (05/12/2026): «Reglas del juego» pasa de la regla de la propuesta («sin ningún grupo de la oposición»), que
  exigía etiquetar a los grupos, a la de la reforma a menos de un año de unas elecciones generales, con la votación de
  tres quintos como contexto. Decisión de la autora.
