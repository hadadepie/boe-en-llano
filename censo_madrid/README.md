# Censo electoral de Madrid frente al padrón

Herramienta aparte de la web (no se publica en ella). Compara, por **distrito** y **sección censal** de la ciudad de Madrid, los electores residentes (CER) de una elección con los **españoles de 18 o más años empadronados**. Una ratio cercana a 1 indica que el censo cuadra con el padrón; las secciones muy alejadas de la mediana se marcan para revisarlas.

Solo datos públicos, oficiales y agregados. No maneja ni publica datos personales.

## Fuentes

| Dato | Fuente oficial | Detalle |
|---|---|---|
| Censo por mesa | Ministerio del Interior, infoelectoral (área de descargas) | Fichero `MESA`, registro 09 |
| Población por sección, edad y nacionalidad | Ayuntamiento de Madrid, datos.madrid.es | Padrón municipal (actual e histórico) |

El voto CERA (residentes en el extranjero) se excluye: no figura en el padrón.

## Uso

Desde la raíz del repositorio, con el entorno del proyecto (solo necesita `requests`):

```bash
python -m censo_madrid.validar                         # generales del 23J de 2023
python -m censo_madrid.validar --listar-padron         # ver los CSV del padrón publicados
python -m censo_madrid.validar --padron URL_O_RUTA     # si no encuentra solo el de ese año
python -m censo_madrid.validar --eleccion municipales --mes 05
```

Las descargas se guardan en `datos/crudo/censo_madrid/` (fuera de Git, no se descargan dos veces) y los resultados en `datos/censo_madrid/<eleccion>_<año>_<mes>/`: `informe.md`, `por_distrito.csv`, `por_seccion.csv`, `secciones_sin_pareja.csv` y `metadatos.json`.

## Método

- **Generales mejor que municipales**: en generales el CER solo incluye españoles, igual que el denominador. En municipales votan también extranjeros con derecho a voto y la ratio sale algo por encima de 1 sin que sea un error.
- **Fechas**: el padrón es a 1 de enero y el censo se cierra semanas antes de la elección; se usa el padrón del mismo año y se acepta ese pequeño desfase.
- **Secciones**: sus límites cambian entre años. Las que no cruzan van a `secciones_sin_pareja.csv`.
- **Atípicas**: z-score robusto (mediana y MAD), umbral 3,5 (`--umbral-z`).
- **Privacidad**: se suprimen las celdas con menos de 10 personas (`--min-celda`).

## Lo que este dato no dice

Es un indicio estadístico agregado, no una prueba de errores individuales. Antes de publicar conclusiones, contrastarlas con la Oficina del Censo Electoral (INE) o el Ayuntamiento.

## Pruebas

`pytest -q --tb=short tests/test_censo_madrid.py` (datos sintéticos con el formato real).
