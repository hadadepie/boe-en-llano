"""Reglas del juego: reformas de la Ley Orgánica del Régimen Electoral General (LOREG), desde el BOE.

Uso: python -m alerta.reglas

- Qué normas han cambiado la LOREG: el análisis oficial de la norma consolidada (BOE-A-1985-11672), apartado
  «posteriores», con las relaciones que cambian el texto (modifica, añade, deroga, da nueva redacción, suprime).
  Las sentencias del Constitucional que anulan artículos van aparte: no son reformas aprobadas por las Cortes.
- Cómo se votaron: solo para la XV legislatura, con `datos/congreso/votaciones_leyes.json` (votación final en el
  Pleno, cifras por grupo). Para legislaturas anteriores haría falta congreso.es, que responde 403 (05/12/2026).
  No se etiqueta a ningún grupo como gobierno u oposición: se dan los grupos a favor, en contra y en abstención.
- Cuándo entró en vigor cada reforma: metadato `fecha_vigencia` del XML del BOE (si falta, la fecha de publicación,
  y se marca).
- Elecciones generales: los reales decretos «de disolución del Congreso de los Diputados y del Senado y de
  convocatoria de elecciones» (buscador del BOE, sección I); el día de la votación, de su artículo 2 («se celebrarán
  el domingo …»). El de 1986 está en mayúsculas y sin tildes.
"""

import json
import re
from collections import Counter
from pathlib import Path

from datetime import date

from alerta.decretos import buscar, parametros, resultados
from boe.consolidada import descargar_analisis, leer_analisis
from boe.descargar import descargar_norma_xml

CARPETA_DATOS = Path("datos")
LOREG = "BOE-A-1985-11672"
CAMBIA = ("SE MODIFICA", "SE AÑADE", "SE DEROGA", "SE DA NUEVA REDACCIÓN", "SE SUPRIME", "SE SUSTITUYE")
NORMA = re.compile(r"por (Ley(?: Orgánica)? \d+/\d{4}, de \d{1,2} de \w+|Real Decreto-ley \d+/\d{4}, de \d{1,2} de \w+)")


MESES = {m: i for i, m in enumerate(("enero febrero marzo abril mayo junio julio agosto septiembre octubre "
                                      "noviembre diciembre").split(), 1)}
DIA_ELECCION = re.compile(r"celebrar[aá]n el domingo (\d{1,2}) de (\w+)(?: de(?:l)? (\d{4}))?", re.IGNORECASE)
CONVOCATORIA = "de disolución del Congreso de los Diputados y del Senado y de convocatoria de elecciones"


def _texto(xml):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml[xml.find("<texto"):])) if "<texto" in xml else ""


def _fecha_meta(xml, campo):
    m = re.search(rf"<{campo}>(\d{{8}})<", xml)
    return date(int(m.group(1)[:4]), int(m.group(1)[4:6]), int(m.group(1)[6:])) if m else None


def dia_de_la_eleccion(xml):
    """Fecha de la votación según el artículo 2 de la convocatoria; sin año escrito, el de la publicación."""
    m = DIA_ELECCION.search(_texto(xml))
    if not m:
        return None
    anio = int(m.group(3)) if m.group(3) else _fecha_meta(xml, "fecha_publicacion").year
    return date(anio, MESES[m.group(2).lower()], int(m.group(1)))


def elecciones_generales(carpeta_datos=CARPETA_DATOS, hoy=None):
    hoy = hoy or date.today()
    texto = buscar("convocatorias_generales", parametros("1985-06-20", hoy.isoformat(),
                   "disolución Congreso Diputados Senado convocatoria elecciones"), carpeta_datos, refrescar=True)
    salida = []
    for titulo, ref in resultados(texto):
        if titulo.startswith("Real Decreto") and CONVOCATORIA in titulo:
            xml = descargar_norma_xml(ref, Path(carpeta_datos) / "crudo" / "normas")
            dia = dia_de_la_eleccion(xml)
            if not dia:
                raise ValueError(f"{ref}: no se lee el día de las elecciones")
            salida.append({"id": ref, "convocatoria": _fecha_meta(xml, "fecha_publicacion").isoformat(),
                           "elecciones": dia.isoformat()})
    return sorted(salida, key=lambda e: e["elecciones"])


def entrada_en_vigor(id_boe, carpeta_datos=CARPETA_DATOS):
    """(fecha, de_donde): `fecha_vigencia` del BOE o, si falta, la de publicación."""
    xml = descargar_norma_xml(id_boe, Path(carpeta_datos) / "crudo" / "normas")
    vigor = _fecha_meta(xml, "fecha_vigencia")
    return (vigor, "BOE") if vigor else (_fecha_meta(xml, "fecha_publicacion"), "publicación")


def antes_de_elecciones(vigor, elecciones):
    """La primera elección general posterior a `vigor` y los días que faltaban, o (None, None) si no hay."""
    siguiente = next((e for e in elecciones if date.fromisoformat(e["elecciones"]) > vigor), None)
    if not siguiente:
        return None, None
    return siguiente, (date.fromisoformat(siguiente["elecciones"]) - vigor).days


def reformas(analisis):
    """[{id, norma, anio, cambios}] de las normas que cambian el texto de la LOREG, por orden de referencia."""
    por_norma = {}
    for d in leer_analisis(analisis)["despues"]:
        relacion = d["relacion"].upper()
        if not relacion.startswith(CAMBIA) or not (d["id"] or "").startswith("BOE-A-"):
            continue
        m = NORMA.search(d["texto"])
        fila = por_norma.setdefault(d["id"], {"id": d["id"], "norma": m.group(1) if m else None,
                                             "anio": int(d["id"].split("-")[2]), "cambios": 0})
        fila["cambios"] += 1
    return sorted(por_norma.values(), key=lambda f: (f["anio"], int(f["id"].split("-")[3])))


def sentido_del_grupo(votos):
    """«a favor», «en contra», «abstención» o «no vota»: lo que votó la mayoría del grupo."""
    nombre = {"Sí": "a favor", "No": "en contra", "Abstención": "abstención", "No vota": "no vota"}
    return nombre.get(max(votos, key=votos.get), "otro")


def votacion_xv(id_boe, carpeta_datos=CARPETA_DATOS):
    """Resumen agregado de la votación final de una ley de la XV, o None si no está en nuestros datos."""
    leyes = json.loads((Path(carpeta_datos) / "congreso" / "votaciones_leyes.json").read_text(encoding="utf-8"))["leyes"]
    for ley in leyes:
        final = ley.get("final") or {}
        if id_boe in (ley.get("boe") or []) and final.get("por_grupo"):
            sentidos = Counter(sentido_del_grupo(v) for v in final["por_grupo"].values())
            t = final["totales"]
            return {"fecha": final["fecha"], "fuente": final["fuente"], "a_favor": t["afavor"], "en_contra": t["enContra"],
                    "abstenciones": t["abstenciones"], "grupos": len(final["por_grupo"]),
                    "grupos_a_favor": sentidos["a favor"], "grupos_en_contra": sentidos["en contra"],
                    "grupos_abstencion": sentidos["abstención"]}
    return None


def calcular(carpeta_datos=CARPETA_DATOS):
    analisis = descargar_analisis(LOREG, carpeta_datos)
    if not analisis:
        raise ValueError(f"{LOREG}: el BOE no devuelve el análisis de la LOREG")
    filas = reformas(analisis)
    elecciones = elecciones_generales(carpeta_datos)
    for f in filas:
        vigor, origen = entrada_en_vigor(f["id"], carpeta_datos)
        titulo = re.search(r"<titulo>([^<]*)", descargar_norma_xml(f["id"], Path(carpeta_datos) / "crudo" / "normas"))
        corto = re.match(r"^(.*?, de \d{1,2} de \w+)", titulo.group(1)) if titulo else None
        f["norma"] = corto.group(1) if corto else f["norma"]
        siguiente, dias = antes_de_elecciones(vigor, elecciones)
        f.update(vigor=vigor.isoformat(), vigor_segun=origen,
                 elecciones=siguiente["elecciones"] if siguiente else None,
                 convocatoria_id=siguiente["id"] if siguiente else None, dias_antes=dias)
        if f["anio"] >= 2023:
            f["votacion"] = votacion_xv(f["id"], carpeta_datos)
    return {"fuente": "BOE, legislación consolidada: análisis de la LOREG; convocatorias de elecciones generales",
            "norma": LOREG, "url": f"https://www.boe.es/buscar/act.php?id={LOREG}",
            "elecciones": elecciones, "reformas": filas}


def main():
    datos = calcular()
    salida = CARPETA_DATOS / "alerta" / "reglas.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in datos["reformas"]:
        v = f.get("votacion")
        extra = f"  votación: {v['a_favor']} sí, {v['en_contra']} no; grupos a favor {v['grupos_a_favor']} de {v['grupos']}" if v else ""
        cerca = f"  vigor {f['vigor']} ({f['vigor_segun']}), {f['dias_antes']} días antes de las del {f['elecciones']}"             if f["elecciones"] else f"  vigor {f['vigor']}, sin elecciones después"
        print(f"  {f['anio']} {f['id']:18} {f['norma'] or '?'}{cerca}{extra}")
    print(f"{len(datos['reformas'])} normas; guardado en {salida}")


if __name__ == "__main__":
    main()
