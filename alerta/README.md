# Alerta democrática (prueba de concepto)

Herramienta aparte de la web: no se publica en ella. Mide con umbrales fijos, iguales para cualquier gobierno, si se
cumplen algunas reglas del funcionamiento institucional. Solo usa fuentes oficiales y no nombra partidos ni personas.
El método está en [`LIBRO_DE_CODIGOS.md`](LIBRO_DE_CODIGOS.md) (versión, umbrales, qué se descarta y por qué).

## Indicadores

| Indicador | Fuente oficial | Desde |
|---|---|---|
| Gobernar por decreto: decretos-ley al año frente al percentil 90 de 1983-2015 | BOE, buscador de la sección I | 1977 |
| Órganos de control: días con el mandato vencido (CGPJ y Tribunal Constitucional) | BOE, reales decretos de nombramiento | 1995-1996 |
| Reglas del juego: reformas de la LOREG a menos de un año de unas generales; en la XV, su votación como contexto | BOE (consolidada y convocatorias de elecciones) y Congreso (`datos/congreso/votaciones_leyes.json`) | 1985 |

## Uso

Desde la raíz del repositorio, con el entorno del proyecto:

```bash
python -m alerta.decretos      # ≈1 min la primera vez: datos/alerta/decretos_ley_por_anio.json
python -m alerta.organos       # ≈2 min la primera vez: datos/alerta/organos.json
python -m alerta.reglas        # datos/alerta/reglas.json
python -m alerta.indicadores   # estados (datos/alerta/alerta.json) y página local alerta/alerta.html
```

Lo descargado se guarda en `datos/crudo/alerta/` y `datos/crudo/normas/`, y no se vuelve a pedir (salvo los años
recientes). La página se ve con la vista previa «alerta» de `.claude/launch.json` (puerto 8010).

## Límites conocidos

- **Junta Electoral Central, CENDOJ y Congreso** responden 403 a las peticiones automáticas (05/12/2026). Sin ellos
  no hay registro de la Junta Electoral ni votaciones anteriores a la XV.
- **Decretos-ley**: el buscador no encuentra ocho números (27, 28 y 38/1977; 13, 17, 26 y 47/1978; 17/1979; 2/1986).
  Se anotan y no se cuentan. Ninguno cae en el periodo del umbral salvo el 2/1986, y el umbral no cambia.
- **Órganos de control**: antes de 1995-1996 el BOE no trae el texto de los nombramientos (solo el PDF), así que no se
  puede saber quién propuso a cada magistrado ni cuántos vocales nombra cada decreto. Se mide la fecha del real
  decreto, no la toma de posesión.
- **Reglas del juego**: cuenta cualquier cambio de la LOREG, también los técnicos. Desde 1985, 14 de 26 reformas
  entraron en vigor a menos de un año de unas generales, así que el rojo es frecuente. La votación solo existe para la
  XV.
