"""Detecta en los sumarios de la semana posibles renovaciones nuevas de instituciones (T10).

Uso:
    python -m boe.renovaciones_detectar --desde 2024-07-22 --hasta 2024-07-28 [--carpeta datos]

Paso barato de `boe.principal`: filtra por título los sumarios YA descargados (`datos/crudo/sumarios/`), sin
peticiones nuevas, y anota en `datos/alerta/renovaciones_posibles.json` lo que parece el nombramiento o el cese de una
cabeza de las instituciones de `boe.renovaciones_instituciones` y del Tribunal Constitucional.

No publica nada ni toca la tabla de renovaciones: es un aviso interno para la alerta (`alerta.indicadores`), a
revisar a mano. Cuando la autora añada el dato a la tabla, la alerta deja de mostrarlo sola (se compara por id BOE).

Solo se guardan fecha de publicación, id BOE, institución, tipo y enlace; nunca el título, que trae nombres de personas.

Criterios (todos anclados al inicio del título y con masculino y femenino):
- CGPJ: «Real Decreto … por el que se nombran Vocales del Consejo General del Poder Judicial …» y «… se nombra
  Presidente/Presidenta del Tribunal Supremo y del Consejo General del Poder Judicial». El nombramiento de un solo
  «Vocal» (sustitución, p. ej. BOE-A-2015-633) no es una renovación y no se detecta.
- Fiscal General del Estado: Real Decreto de nombramiento o de cese. Los «Decretos» del propio Fiscal General (nombran
  fiscales delegados) no empiezan por «Real Decreto» y no cuentan.
- Tribunal de Cuentas: Real Decreto que nombra Presidente/Presidenta, y Acuerdos de los Plenos del Congreso o del
  Senado por los que se designan Consejeros de Cuentas.
- Defensor del Pueblo: «Nombramiento por el Congreso de los Diputados y el Senado … para el cargo de Defensor del
  Pueblo». La declaración de vacante y los Adjuntos no cuentan.
- Tribunal Constitucional: Real Decreto que nombra, o declara el cese de, Magistrado/Magistrada, Presidente/Presidenta
  o Vicepresidente/Vicepresidenta del Tribunal.
"""

import argparse
import json
import os
import re
from datetime import date, timedelta
from pathlib import Path

from boe import descargar
from boe.renovaciones_instituciones import INSTITUCIONES

CARPETA_DATOS = Path("datos")
NOMBRE_ARCHIVO = "renovaciones_posibles.json"
URL_BOE = "https://www.boe.es/buscar/doc.php?id={id}"
ESTADO = "posible renovación nueva"
NOTA = ("Posibles renovaciones detectadas por el título en los sumarios de la semana. Sin revisar: no se publica nada "
        "hasta añadirlas a boe/renovaciones_instituciones.py con el visto bueno de la autora. Sin nombres de personas.")

_RD = r"^Real Decreto \d+/\d{4}, de [^,]+, por el que se "
_CARGO_TC = r"(?:Magistrad[oa]|(?:Vice)?[Pp]residente|(?:Vice)?[Pp]residenta) del Tribunal Constitucional"

# (institución —clave de renovaciones_instituciones o «tc»—, tipo, patrón)
CRITERIOS = [
    ("cgpj", "vocales", re.compile(_RD + r"nombran Vocales del Consejo General del Poder Judicial")),
    ("cgpj", "presidencia", re.compile(_RD + r"nombra (?:Presidente|Presidenta) (?:del Tribunal Supremo y )?del Consejo General del Poder Judicial")),
    ("fiscal_general", "nombramiento", re.compile(_RD + r"nombra Fiscal General del Estado")),
    ("fiscal_general", "cese", re.compile(_RD + r"(?:declara|dispone) el cese .{0,160}? como Fiscal General del Estado")),
    ("tribunal_cuentas_presidencia", "presidencia", re.compile(_RD + r"nombra (?:Presidente|Presidenta) del Tribunal de Cuentas")),
    ("tribunal_cuentas_consejeros", "consejeros",
     re.compile(r"^Acuerdo de [^,]+, del Pleno del (?:Congreso de los Diputados|Senado), por el que se designan? "
                r"Consejer[oa]s? (?:de Cuentas|del Tribunal de Cuentas)")),
    ("defensor_pueblo", "nombramiento",
     re.compile(r"^Nombramiento por el Congreso de los Diputados y el Senado, .{0,200}? para el cargo de Defensor(?:a)? del Pueblo")),
    ("tc", "nombramiento", re.compile(_RD + r"nombra " + _CARGO_TC)),
    ("tc", "cese", re.compile(_RD + r"(?:declara|dispone) el cese .{0,160}? como " + _CARGO_TC)),
]


def clasificar_titulo(titulo):
    """(institución, tipo) si el título encaja con algún criterio; None si no."""
    titulo = " ".join((titulo or "").split())
    return next(((inst, tipo) for inst, tipo, patron in CRITERIOS if patron.search(titulo)), None)


def detectar_en_sumario(sumario):
    """Posibles renovaciones de un sumario: [{id, fecha, institucion, tipo}] (sin título: trae nombres)."""
    fecha = sumario["data"]["sumario"]["metadatos"]["fecha_publicacion"]
    fecha = f"{fecha[:4]}-{fecha[4:6]}-{fecha[6:]}"
    salida = []
    for seccion in descargar.secciones(sumario):
        for item in descargar.extraer_items(seccion):
            encaje = clasificar_titulo(item["titulo"])
            if encaje:
                salida.append({"id": item["identificador"], "fecha": fecha, "institucion": encaje[0], "tipo": encaje[1]})
    return salida


def ids_conocidos(carpeta_datos=CARPETA_DATOS):
    """Ids BOE que ya están en las tablas curadas (instituciones y Tribunal Constitucional); solo lectura."""
    ids = {i for inst in INSTITUCIONES for ev in inst["eventos"] for i in ev["ids"]}
    tc = Path(carpeta_datos) / "tc_renovaciones.json"
    if tc.exists():
        ids |= set(re.findall(r"BOE-A-\d{4}-\d+", tc.read_text(encoding="utf-8")))
    return ids


def leer(carpeta_datos=CARPETA_DATOS):
    archivo = Path(carpeta_datos) / "alerta" / NOMBRE_ARCHIVO
    if not archivo.exists():
        return []
    try:
        posibles = json.loads(archivo.read_text(encoding="utf-8")).get("posibles", [])
        if not isinstance(posibles, list):
            raise TypeError("«posibles» no es una lista")
        for p in posibles:
            p["id"]
        return posibles
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as e:
        print(f"Aviso: {archivo} no se puede leer ({type(e).__name__}); se ignora.")
        return []


def pendientes(carpeta_datos=CARPETA_DATOS):
    """Lo anotado que aún no está en las tablas curadas: es lo que enseña la alerta."""
    conocidos = ids_conocidos(carpeta_datos)
    return [p for p in leer(carpeta_datos) if p["id"] not in conocidos]


def procesar(desde, hasta, carpeta_datos=CARPETA_DATOS, hoy=None):
    """Lee los sumarios guardados de `desde` a `hasta` (sin descargar) y suma a la lista lo nuevo; devuelve lo nuevo."""
    hoy = hoy or date.today()
    carpeta_datos = Path(carpeta_datos)
    anotados = leer(carpeta_datos)
    vistos = {p["id"] for p in anotados}
    nuevos = []
    dia = desde
    while dia <= hasta:
        archivo = carpeta_datos / "crudo" / "sumarios" / f"{dia:%Y%m%d}.json"
        dia += timedelta(days=1)
        if not archivo.exists():
            continue
        try:  # un sumario ilegible no para a los demás
            encontrados = detectar_en_sumario(json.loads(archivo.read_text(encoding="utf-8")))
        except (ValueError, KeyError, TypeError):
            continue
        for p in encontrados:
            if p["id"] not in vistos:
                vistos.add(p["id"])
                nuevos.append({**p, "url": URL_BOE.format(id=p["id"]), "estado": ESTADO, "detectado": hoy.isoformat()})
    if nuevos:
        destino = carpeta_datos / "alerta" / NOMBRE_ARCHIVO
        destino.parent.mkdir(parents=True, exist_ok=True)
        todos = sorted(anotados + nuevos, key=lambda p: (p["fecha"], p["id"]))
        temporal = destino.with_suffix(".json.tmp")
        temporal.write_text(json.dumps({"nota": NOTA, "posibles": todos}, ensure_ascii=False, indent=1) + "\n",
                            encoding="utf-8")
        os.replace(temporal, destino)
    conocidos = ids_conocidos(carpeta_datos)
    for p in nuevos:
        marca = "ya está en las tablas" if p["id"] in conocidos else ESTADO.upper()
        print(f"  {p['fecha']} {p['id']} {p['institucion']} ({p['tipo']}): {marca}")
    return nuevos


def main():
    parser = argparse.ArgumentParser(description="Busca posibles renovaciones nuevas en los sumarios guardados.")
    parser.add_argument("--desde", required=True, help="AAAA-MM-DD")
    parser.add_argument("--hasta", required=True, help="AAAA-MM-DD")
    parser.add_argument("--carpeta", default=str(CARPETA_DATOS), help="carpeta de datos (por defecto datos/)")
    args = parser.parse_args()
    nuevos = procesar(date.fromisoformat(args.desde), date.fromisoformat(args.hasta), args.carpeta)
    print(f"{len(nuevos)} coincidencias nuevas.")


if __name__ == "__main__":
    main()
