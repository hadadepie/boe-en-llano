"""Reglas del juego: reformas de la Ley Orgánica del Régimen Electoral General (LOREG), desde el BOE.

Uso: python -m alerta.reglas

- Qué normas han cambiado la LOREG: el análisis oficial de la norma consolidada (BOE-A-1985-11672), apartado
  «posteriores», con las relaciones que cambian el texto (modifica, añade, deroga, da nueva redacción, suprime).
  Las sentencias del Constitucional que anulan artículos van aparte: no son reformas aprobadas por las Cortes.
- Cómo se votaron: solo para la XV legislatura, con `datos/congreso/votaciones_leyes.json` (votación final en el
  Pleno, cifras por grupo). Para legislaturas anteriores haría falta congreso.es, que responde 403 (05/12/2026).
  No se etiqueta a ningún grupo como gobierno u oposición: se dan los grupos a favor, en contra y en abstención.
"""

import json
import re
from collections import Counter
from pathlib import Path

from boe.consolidada import descargar_analisis, leer_analisis

CARPETA_DATOS = Path("datos")
LOREG = "BOE-A-1985-11672"
CAMBIA = ("SE MODIFICA", "SE AÑADE", "SE DEROGA", "SE DA NUEVA REDACCIÓN", "SE SUPRIME", "SE SUSTITUYE")
NORMA = re.compile(r"por (Ley(?: Orgánica)? \d+/\d{4}, de \d{1,2} de \w+|Real Decreto-ley \d+/\d{4}, de \d{1,2} de \w+)")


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
    for f in filas:
        if f["anio"] >= 2023:
            f["votacion"] = votacion_xv(f["id"], carpeta_datos)
    return {"fuente": "BOE, legislación consolidada: análisis de la LOREG", "norma": LOREG,
            "url": f"https://www.boe.es/buscar/act.php?id={LOREG}", "reformas": filas}


def main():
    datos = calcular()
    salida = CARPETA_DATOS / "alerta" / "reglas.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in datos["reformas"]:
        v = f.get("votacion")
        extra = f"  votación: {v['a_favor']} sí, {v['en_contra']} no; grupos a favor {v['grupos_a_favor']} de {v['grupos']}" if v else ""
        print(f"  {f['anio']} {f['id']:18} {f['norma'] or '?'}{extra}")
    print(f"{len(datos['reformas'])} normas; guardado en {salida}")


if __name__ == "__main__":
    main()
