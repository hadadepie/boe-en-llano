# Alerta democrática: libro de códigos

**Versión 0.1, 05/12/2026.** Prueba de concepto, no se publica en la web. Los umbrales se fijaron conociendo los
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
- **Umbral (propuesta)**: «reforma electoral sin ningún grupo de la oposición». **Sin aplicar**: exige decidir qué
  grupos son gobierno y cuáles oposición, y el proyecto no pone etiquetas. Queda pendiente una regla sin
  etiquetas (por ejemplo, una mayoría mínima de la Cámara); hasta entonces solo se muestran los datos.
- **Lo que no dice**: una reforma no es buena ni mala por cómo se votó.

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

## Cambios
- 0.1 (05/12/2026): primera versión, sobre la propuesta del 30/11/2026.
