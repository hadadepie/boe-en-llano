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

**El ZIP de Interior hay que bajarlo a mano.** infoelectoral está tras Cloudflare y responde 403 a las
descargas automáticas (comprobado el 05/12/2026). Se descarga desde el navegador (área de descargas →
la elección → «Mesas»), se guarda en `datos/crudo/censo_madrid/02202307_MESA.zip` (el script lo usa si
existe) o se pasa con `--mesas RUTA`. El padrón sí se descarga solo.

Las descargas se guardan en `datos/crudo/censo_madrid/` (fuera de Git, no se descargan dos veces) y los resultados en `datos/censo_madrid/<eleccion>_<año>_<mes>/`: `informe.md`, `por_distrito.csv`, `por_seccion.csv`, `secciones_sin_pareja.csv` y `metadatos.json`. Los resultados también quedan fuera de Git (`.gitignore`): se generan en local y no se publican, porque las cifras por sección marcadas como «atípicas» se prestan a malas lecturas fuera de contexto.

## Método

- **Generales mejor que municipales**: en generales el CER solo incluye españoles, igual que el denominador. En municipales votan también extranjeros con derecho a voto y la ratio sale algo por encima de 1 sin que sea un error.
- **Fechas**: datos.madrid.es publica el padrón mes a mes; se usa el de enero del año de la elección (para 2023, el archivo `209163-225`, con datos a 1 de enero) y se acepta el desfase con el cierre del censo. Comprobado: 3.352.448 empadronados y 2.352.243 españoles de 18 o más en 2.451 secciones de los 21 distritos.
- **Fichero de mesas**: posiciones comprobadas con el `FICHEROS.rtf` que va dentro del ZIP. Votantes = blancos + nulos + candidaturas (las posiciones 52-65 son los avances de participación). El CERA va al municipio 999. La sección son tres dígitos más un cuarto carácter (espacio o letra) que se ignora.
- **Edad**: el padrón trae la edad en un tramo abierto «100 o +», que cuenta como adulto.
- **Secciones**: sus límites cambian entre años. Las que no cruzan van a `secciones_sin_pareja.csv`.
- **Atípicas**: z-score robusto (mediana y MAD), umbral 3,5 (`--umbral-z`).
- **Privacidad**: se suprimen las celdas con menos de 10 personas (`--min-celda`).

## Lo que este dato no dice

Es un indicio estadístico agregado, no una prueba de errores individuales. Antes de publicar conclusiones, contrastarlas con la Oficina del Censo Electoral (INE) o el Ayuntamiento.

## Pruebas

`pytest -q --tb=short tests/test_censo_madrid.py` (datos sintéticos con el formato real).
