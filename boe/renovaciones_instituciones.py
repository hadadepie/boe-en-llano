"""Histórico de renovaciones del CGPJ, el Fiscal General, el Tribunal de Cuentas y el Defensor del Pueblo desde 2012.

Datos curados a mano y comprobados contra el BOE (`https://www.boe.es/diario_boe/xml.php?id=<ID>`): fecha de
publicación, tipo y id de cada disposición. Sin red y sin nombres de personas.

Uso:
    python -m boe.renovaciones_instituciones     # escribe datos/renovaciones_instituciones.json

Cada evento es una disposición publicada, no una «renovación» deducida: lo que no está localizado en el BOE no se rellena.
"""

import json
from pathlib import Path

CARPETA_DATOS = Path("datos")
URL_BOE = "https://www.boe.es/diario_boe/txt.php?id={id}"
DESDE = "2012-01-01"


def _e(fecha, tipo, *ids, nota=None):
    ev = {"fecha": fecha, "tipo": tipo, "ids": list(ids)}
    if nota:
        ev["nota"] = nota
    return ev


INSTITUCIONES = [
    {"clave": "cgpj", "nombre": "Consejo General del Poder Judicial",
     "mandato": "«El Consejo General del Poder Judicial se renovará en su totalidad cada cinco años, contados desde la fecha de su constitución.» (LOPJ, art. 568.1)",
     "decide": "Los vocales los eligen las Cortes (10 cada Cámara, art. 567); el presidente, el propio Consejo (art. 586).",
     "nota_tramos": "Entre 2018 y 2024 el Consejo siguió en funciones: el mandato de 5 años venció en diciembre de 2018 (LOPJ, art. 570.2) y la Ley Orgánica 4/2021 (BOE-A-2021-4907, 30/03/2021) limitó sus funciones.",
     "eventos": [
         _e("2012-07-21", "presidencia", "BOE-A-2012-9777"),
         _e("2013-12-03", "vocales", "BOE-A-2013-12634", "BOE-A-2013-12635"),
         _e("2013-12-11", "presidencia", "BOE-A-2013-12919"),
         _e("2024-07-25", "vocales", "BOE-A-2024-15351", "BOE-A-2024-15352"),
         _e("2024-09-04", "presidencia", "BOE-A-2024-17786"),
     ]},
    {"clave": "fiscal_general", "nombre": "Fiscal General del Estado",
     "mandato": "Mandato de 4 años (EOMF, art. 31). Cesa cuando cesa el Gobierno que lo propuso y no es renovable salvo que haya ejercido menos de 2 años.",
     "decide": "El Gobierno propone, oído el Consejo General del Poder Judicial, y el Rey nombra por Real Decreto.",
     "eventos": [
         _e("2012-01-28", "nombramiento", "BOE-A-2012-1321"),
         _e("2014-12-20", "cese", "BOE-A-2014-13264"),
         _e("2015-01-10", "nombramiento", "BOE-A-2015-225"),
         _e("2016-11-26", "nombramiento", "BOE-A-2016-11134"),
         _e("2017-12-08", "nombramiento", "BOE-A-2017-14419"),
         _e("2018-07-03", "nombramiento", "BOE-A-2018-9225"),
         _e("2020-02-26", "nombramiento", "BOE-A-2020-2672"),
         _e("2022-08-02", "nombramiento", "BOE-A-2022-12946"),
         _e("2023-12-28", "cese", "BOE-A-2023-26469"),
         _e("2023-12-28", "nombramiento", "BOE-A-2023-26470"),
         _e("2025-12-10", "cese", "BOE-A-2025-25142"),
         _e("2025-12-10", "nombramiento", "BOE-A-2025-25144"),
     ]},
    {"clave": "tribunal_cuentas_presidencia", "nombre": "Tribunal de Cuentas: presidencia",
     "mandato": "Mandato de 3 años (LO 2/1982, art. 29).",
     "decide": "Se nombra por Real Decreto.",
     "eventos": [
         _e("2012-07-26", "presidencia", "BOE-A-2012-9986"),
         _e("2015-07-25", "presidencia", "BOE-A-2015-8344"),
         _e("2018-07-25", "presidencia", "BOE-A-2018-10463"),
         _e("2021-11-20", "presidencia", "BOE-A-2021-19074"),
         _e("2024-11-21", "presidencia", "BOE-A-2024-24221"),
     ]},
    {"clave": "tribunal_cuentas_consejeros", "nombre": "Tribunal de Cuentas: consejeros",
     "mandato": "Mandato de 9 años (LO 2/1982, art. 30).",
     "decide": "Los designan los Plenos del Congreso y del Senado, por acuerdo (no por Real Decreto).",
     "nota_tramos": "El hueco hasta 2021 lo cubre el mandato de 9 años (LO 2/1982, art. 30); no se ha rastreado el BOE entre 2012 y 2021.",
     "eventos": [
         _e("2012-07-21", "consejeros", "BOE-A-2012-9788", "BOE-A-2012-9789"),
         _e("2021-11-18", "consejeros", "BOE-A-2021-18906", "BOE-A-2021-18907"),
     ]},
    {"clave": "defensor_pueblo", "nombre": "Defensor del Pueblo",
     "mandato": "Mandato de 5 años (LO 3/1981, art. 2.1).",
     "decide": "Lo eligen las Cortes.",
     "nota_tramos": "Entre 2017 y 2021 el cargo estuvo vacante (BOE-A-2017-8477) y el Adjunto primero lo ejerció en funciones hasta el 18/11/2021.",
     "eventos": [
         _e("2012-07-21", "nombramiento", "BOE-A-2012-9790"),
         _e("2017-07-20", "vacante", "BOE-A-2017-8477", nota="Solo declara la vacante; no es una renovación."),
         _e("2021-11-18", "nombramiento", "BOE-A-2021-18905"),
         _e("2026-11-18", "vacante", "BOE-A-2026-24124", nota="La Presidencia del Congreso declara la vacante por expiración del plazo; los Adjuntos asumen el cargo de forma interina."),
     ]},
    {"clave": "tc_presidencia", "nombre": "Tribunal Constitucional: presidencia y vicepresidencia",
     "mandato": "Mandato de 3 años, con una sola reelección (LOTC, art. 9.3 y 9.4).",
     "decide": "El Pleno del Tribunal los elige entre sus miembros y los nombra el Rey.",
     "nota_tramos": "Solo se recogen los Reales Decretos de noviembre de 2021 (cese de la presidencia y la vicepresidencia, y nombramiento de las nuevas); no se ha rastreado el BOE para otras fechas.",
     "eventos": [
         _e("2021-11-18", "cese", "BOE-A-2021-18897", "BOE-A-2021-18899"),
         _e("2021-11-23", "presidencia", "BOE-A-2021-19202", "BOE-A-2021-19203",
            nota="Un Real Decreto nombra al Presidente y otro al Vicepresidente."),
     ]},
]


def construir():
    """El JSON completo: cada evento lleva sus ids BOE con su URL."""
    salida = []
    for inst in INSTITUCIONES:
        eventos = []
        for ev in inst["eventos"]:
            fila = {"fecha": ev["fecha"], "tipo": ev["tipo"],
                    "boe": [{"id": i, "url": URL_BOE.format(id=i)} for i in ev["ids"]]}
            if ev.get("nota"):
                fila["nota"] = ev["nota"]
            eventos.append(fila)
        fila_inst = {"clave": inst["clave"], "nombre": inst["nombre"], "mandato": inst["mandato"],
                     "decide": inst["decide"], "eventos": sorted(eventos, key=lambda e: e["fecha"])}
        if inst.get("nota_tramos"):
            fila_inst["nota_tramos"] = inst["nota_tramos"]
        salida.append(fila_inst)
    return {"desde": DESDE, "instituciones": salida}


def escribir(carpeta=CARPETA_DATOS):
    destino = Path(carpeta) / "renovaciones_instituciones.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(construir(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return destino


if __name__ == "__main__":
    print(escribir())
