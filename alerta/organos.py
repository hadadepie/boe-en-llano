"""Renovaciones del CGPJ y del Tribunal Constitucional, y días de retraso, desde el BOE.

Uso: python -m alerta.organos            (≈2 min la primera vez; después lee lo guardado)

Reglas legales (texto en el BOE):
- CGPJ: mandato de cinco años (LOPJ, art. 568.1, BOE-A-1985-12666). Una renovación completa es el día en que se
  publican a la vez los dos reales decretos «por el que se nombran Vocales del Consejo General del Poder Judicial a
  propuesta del Congreso» y «… del Senado», con diez vocales cada uno. Antes de 1996 el BOE no trae el texto de esos
  decretos (solo el PDF) y no se puede comprobar cuántos nombran (el par de 1994 parece una sustitución parcial):
  la serie empieza en 1996.
- Tribunal Constitucional: mandato de nueve años, renovación por terceras partes cada tres (Constitución, art. 159.3,
  BOE-A-1978-31229). Cada tercio lo propone un órgano: el Congreso (4), el Senado (4) o el Gobierno (2) y el CGPJ (2).
  Una renovación de un tercio es un grupo de dos o más nombramientos del mismo proponente en menos de 120 días
  (Gobierno y CGPJ cuentan juntos). Los nombramientos sueltos (vacantes) no son renovación. Quién propone lo dice el
  texto de cada real decreto, que el BOE trae desde 1995: la serie empieza en 1995.
  Desde el 05/11/2010 (LOTC, art. 16.5, añadido por la LO 8/2010, BOE-A-2010-16973) «a los nuevos que fuesen
  designados se les restará del mandato el tiempo de retraso»: para un tercio renovado tarde desde esa fecha, el fin
  del mandato es el fin anterior más nueve años, no su nombramiento más nueve.

Retraso: días entre el fin del mandato (renovación anterior + 5 o 9 años) y la publicación de la siguiente. Se mide con
la fecha del real decreto de nombramiento, no con la toma de posesión, que el BOE no publica de la misma forma.
Solo se guardan fecha, referencia BOE y órgano proponente: ningún nombre de persona.
"""

import json
import re
from datetime import date, timedelta
from pathlib import Path

from alerta.decretos import buscar, parametros, resultados
from boe.descargar import descargar_norma_xml

CARPETA_DATOS = Path("datos")
LOTC_16_5 = date(2010, 11, 5)  # LO 8/2010 (BOE-A-2010-16973), en vigor el día de su publicación
FECHA = re.compile(r"^Real Decreto \d+/\d{4}, de (\d{1,2}) de (\w+)(?: de (\d{4}))?")
MESES = {m: i for i, m in enumerate(("enero febrero marzo abril mayo junio julio agosto septiembre octubre "
                                      "noviembre diciembre").split(), 1)}
PROPONENTE = re.compile(r"a propuesta del? (Congreso de los Diputados|Senado|Gobierno|Consejo General del Poder Judicial)")
CORTO = {"Congreso de los Diputados": "Congreso", "Senado": "Senado", "Gobierno": "Gobierno",
         "Consejo General del Poder Judicial": "CGPJ"}
TERCIO = {"Congreso": "Congreso", "Senado": "Senado", "Gobierno": "Gobierno y CGPJ", "CGPJ": "Gobierno y CGPJ"}


def _parametros_seccion2(texto, hasta):
    p = parametros("1979-01-01", hasta, texto)
    del p["dato[0][1]"]
    p["dato[0][2]"] = "2"
    return p


def fecha_del_titulo(titulo, referencia):
    """Fecha del real decreto («Real Decreto 755/2024, de 24 de julio…»); el año, del número o de la referencia."""
    m = FECHA.match(titulo)
    if not m:
        raise ValueError(f"{referencia}: no se lee la fecha en «{titulo[:80]}»")
    anio = int(m.group(3) or re.search(r"/(\d{4}),", titulo).group(1))
    return date(anio, MESES[m.group(2).lower()], int(m.group(1)))


def _hasta(hoy):
    return hoy.isoformat()


def nombramientos_cgpj(carpeta_datos=CARPETA_DATOS, hoy=None):
    hoy = hoy or date.today()
    texto = buscar("organos_cgpj", _parametros_seccion2("Vocales Consejo General Poder Judicial propuesta",
                                                        _hasta(hoy)), carpeta_datos, refrescar=True)
    salida = []
    for titulo, ref in resultados(texto):
        m = re.search(r"nombran? Vocales del Consejo General del Poder Judicial,? a propuesta del? "
                      r"(Congreso de los Diputados|Senado)", titulo)
        if titulo.startswith("Real Decreto") and m:
            salida.append({"fecha": fecha_del_titulo(titulo, ref).isoformat(), "id": ref,
                           "proponente": CORTO[m.group(1)], "vocales": vocales_en_texto(ref, carpeta_datos)})
    return salida


def vocales_en_texto(referencia, carpeta_datos=CARPETA_DATOS):
    """Cuántas personas nombra el real decreto («don …», «doña …» en su texto); None si el BOE no trae texto."""
    xml = descargar_norma_xml(referencia, Path(carpeta_datos) / "crudo" / "normas")
    if "<texto" not in xml:
        return None
    texto = re.sub(r"<[^>]+>", " ", xml[xml.find("<texto"):])
    return len(re.findall(r"\b(?:Don|Doña|don|doña) (?=[^\W\d_])(?![a-zñ])", texto)) or None


def renovaciones_cgpj(nombramientos):
    """Fechas con diez vocales del Congreso y diez del Senado nombrados el mismo día (renovación completa)."""
    por_fecha = {}
    for n in nombramientos:
        if n["vocales"] == 10:
            por_fecha.setdefault(n["fecha"], {})[n["proponente"]] = n["id"]
    return [{"fecha": f, "ids": [v["Congreso"], v["Senado"]]}
            for f, v in sorted(por_fecha.items()) if {"Congreso", "Senado"} <= set(v)]


def nombramientos_tc(carpeta_datos=CARPETA_DATOS, hoy=None):
    hoy = hoy or date.today()
    salida = []
    for genero in ("Magistrado", "Magistrada"):
        texto = buscar(f"organos_tc_{genero.lower()}",
                       _parametros_seccion2(f"nombra {genero} Tribunal Constitucional", _hasta(hoy)),
                       carpeta_datos, refrescar=True)
        for titulo, ref in resultados(texto):
            if not (titulo.startswith("Real Decreto") and f"nombra {genero} del Tribunal Constitucional" in titulo):
                continue
            xml = descargar_norma_xml(ref, Path(carpeta_datos) / "crudo" / "normas")
            m = PROPONENTE.search(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml)))
            salida.append({"fecha": fecha_del_titulo(titulo, ref).isoformat(), "id": ref,
                           "proponente": CORTO[m.group(1)] if m else None})
    return sorted(salida, key=lambda n: (n["fecha"], n["id"]))


def renovaciones_tc(nombramientos, ventana=120):
    """Grupos de 2 o más nombramientos del mismo tercio en menos de `ventana` días."""
    por_tercio = {}
    for n in nombramientos:
        if n["proponente"]:  # antes de 1995 el BOE no trae el texto y no se sabe quién propuso
            por_tercio.setdefault(TERCIO[n["proponente"]], []).append(n)
    salida = []
    for tercio, lista in por_tercio.items():
        grupo = []
        for n in lista + [None]:
            if n and (not grupo or date.fromisoformat(n["fecha"]) - date.fromisoformat(grupo[0]["fecha"])
                      <= timedelta(days=ventana)):
                grupo.append(n)
                continue
            if len(grupo) >= 2:
                salida.append({"tercio": tercio, "fecha": grupo[-1]["fecha"], "ids": [g["id"] for g in grupo]})
            grupo = [n] if n else []
    return sorted(salida, key=lambda r: r["fecha"])


def _sumar_anios(d, anios):
    try:
        return d.replace(year=d.year + anios)
    except ValueError:  # 29 de febrero
        return d.replace(year=d.year + anios, day=28)


def retrasos(renovaciones, anios, hoy, clave=None, resta_retraso_desde=None):
    """Para cada renovación (salvo la primera de su serie): fin del mandato anterior y días de retraso (0 si a tiempo).

    Si el mandato vigente ya ha vencido, añade una fila «pendiente» con los días que lleva vencido hasta `hoy`.
    """
    series = {}
    for r in renovaciones:
        series.setdefault(r.get(clave) if clave else "", []).append(r)
    salida = []
    for nombre, lista in series.items():
        fin_previo = None
        for anterior, siguiente in zip(lista, lista[1:] + [None]):
            desde = date.fromisoformat(anterior["fecha"])
            # Con resta del retraso (TC desde la LO 8/2010), el mandato de quien entra tarde acaba cuando habría
            # acabado si hubiera entrado a tiempo: fin anterior + años de mandato.
            if resta_retraso_desde and fin_previo and desde >= resta_retraso_desde and desde > fin_previo:
                fin = _sumar_anios(fin_previo, anios)
            else:
                fin = _sumar_anios(desde, anios)
            fin_previo = fin
            fila = {"serie": nombre, "mandato_desde": anterior["fecha"], "fin_mandato": fin.isoformat()}
            if siguiente:
                hecha = date.fromisoformat(siguiente["fecha"])
                fila.update(renovado=siguiente["fecha"], ids=siguiente["ids"], dias_retraso=max(0, (hecha - fin).days))
            elif hoy > fin:
                fila.update(renovado=None, pendiente=True, dias_retraso=(hoy - fin).days)
            else:
                continue
            salida.append(fila)
    return sorted(salida, key=lambda f: f["fin_mandato"])


def calcular(carpeta_datos=CARPETA_DATOS, hoy=None):
    hoy = hoy or date.today()
    cgpj = renovaciones_cgpj(nombramientos_cgpj(carpeta_datos, hoy))
    tc_nombramientos = nombramientos_tc(carpeta_datos, hoy)
    tc = renovaciones_tc(tc_nombramientos)
    return {
        "consultado": hoy.isoformat(),
        "fuente": "BOE, buscador de la sección II (reales decretos de nombramiento) y texto de cada nombramiento del TC",
        "cgpj": {"mandato_anios": 5, "norma": "BOE-A-1985-12666", "renovaciones": cgpj,
                 "retrasos": retrasos(cgpj, 5, hoy)},
        "tc": {"mandato_anios": 9, "norma": "BOE-A-1978-31229", "nombramientos": tc_nombramientos,
               "resta_retraso": {"norma": "BOE-A-2010-16973", "desde": LOTC_16_5.isoformat()},
               "renovaciones": tc, "retrasos": retrasos(tc, 9, hoy, clave="tercio", resta_retraso_desde=LOTC_16_5)},
    }


def main():
    datos = calcular()
    salida = CARPETA_DATOS / "alerta" / "organos.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    for organo in ("cgpj", "tc"):
        print(organo.upper())
        for f in datos[organo]["retrasos"]:
            print(f"  {f['serie'] or '—':16} fin {f['fin_mandato']} -> {f.get('renovado') or 'pendiente':10} "
                  f"{f['dias_retraso']:5} días")
    print(f"Guardado en {salida}")


if __name__ == "__main__":
    main()
