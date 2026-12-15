"""Prototipo: «capa 1, lo esencial» de cada norma, por reglas (sin IA) y con medida de cobertura.

Filas: Qué / A quién / Cuándo / Cuánto / Plazo. Cada fila es una CITA LITERAL del texto oficial
(un trozo de un párrafo, nunca reescrito) con el número de párrafo (1-based, el de boe.resumir.parrafos).
Si no hay evidencia, la fila queda vacía (None). Nada se inventa ni se copia «un párrafo cualquiera».

Uso:
    python herramientas/prototipo_capa1.py            # todas las normas de datos/normas con texto en datos/crudo/normas
    python herramientas/prototipo_capa1.py --fecha 2026-12-15

SOLO LECTURA: no descarga nada, no ejecuta ningún modelo y no escribe en datos/. El informe va a
exploracion_resumen/capa1_cobertura_AAAA-MM-DD.md y .json (carpeta ignorada por git).
"""

import argparse
import json
import random
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


RAIZ = Path(__file__).resolve().parent.parent
CARPETA_NORMAS = RAIZ / "datos" / "normas"
CARPETA_XML = RAIZ / "datos" / "crudo" / "normas"
CARPETA_SALIDA = RAIZ / "exploracion_resumen"
MAQUETA = RAIZ / "Maqueta lectura por capas.html"

SEMILLA = 20261215      # igual que experimento_resumen
N_EJEMPLOS = 25
IDS_MAQUETA = ["BOE-A-2026-23896", "BOE-A-2026-24187", "BOE-A-2026-23894"]


# ---------- Lectura (sin boe.guardar, que necesita requests) ----------

def texto_de_xml(xml):
    """Igual que boe.guardar.texto_de_xml: un párrafo por línea (la <texto> que cuelga del documento)."""
    nodo = ET.fromstring(xml).find("texto")
    if nodo is None:
        return ""
    parrafos = ("".join(p.itertext()).strip() for p in nodo)
    return "\n".join(p for p in parrafos if p)


def texto_en_cache(identificador, carpeta_xml=CARPETA_XML):
    """Texto oficial desde datos/crudo (nunca descarga). '' si no está o no se puede leer."""
    archivo = Path(carpeta_xml) / f"{identificador}.xml"
    if not archivo.exists():
        return ""
    try:
        return texto_de_xml(archivo.read_text(encoding="utf-8"))
    except Exception:
        return ""


# La lógica de las filas vive en boe/capa1.py (la usa también la cadena de datos); aquí quedan la cobertura y el informe.
from boe.capa1 import (  # noqa: E402,F401
    CAP_CITA, ETIQUETAS, FILAS, MIN_TEXTO, cita_en, cita_literal, extraer, fila, fila_a_quien, fila_cuando,
    fila_cuanto, fila_plazo, fila_que, frases, importes, inicio_cuanto_plazo, inicio_dispositivo,
    normalizar_espacios, parrafos_modelo)


# ---------- Maqueta ----------

_FILA_MAQUETA = re.compile(r"<dt>(.*?)</dt><dd>«(.*?)»\s*<span class=\"par\">párrafo (\d+)</span>", re.S)
_BASE_MAQUETA = {"Qué": "que", "Qué es": "que", "A quién": "a_quien", "Cuándo": "cuando",
                 "Cuánto": "cuanto", "Cuánto (comercialización)": "cuanto", "Plazo": "plazo"}


def leer_maqueta(ruta=MAQUETA):
    """{id: {fila: [(etiqueta, cita, parrafo)]}} extraído del HTML de la maqueta (no escrito a mano)."""
    ruta = Path(ruta)
    if not ruta.exists():
        return {}
    html = ruta.read_text(encoding="utf-8")
    res = {}
    for m in re.finditer(r'<h4>Capa 1 · Lo esencial</h4><dl class="esencial">(.*?)</dl>', html, re.S):
        ids = re.findall(r"BOE-A-\d{4}-\d+", html[:m.start()])
        if not ids:
            continue
        filas = {}
        for et, cita, par in _FILA_MAQUETA.findall(m.group(1)):
            clave = _BASE_MAQUETA.get(et.strip())
            if clave:
                filas.setdefault(clave, []).append((et.strip(), cita.strip(), int(par)))
        res[ids[-1]] = filas
    return res


def comparar_con_maqueta(maqueta, resultados):
    """Por norma y fila: lo que da el prototipo frente a lo de la maqueta (sin ajustar reglas para que encajen)."""
    salida = {}
    for ident, filas in maqueta.items():
        r = resultados.get(ident)
        salida[ident] = {}
        for clave in FILAS:
            esperado = filas.get(clave, [])
            mia = (r or {}).get("filas", {}).get(clave)
            item = {"maqueta": [{"etiqueta": e, "cita": c, "parrafo": p} for e, c, p in esperado],
                    "prototipo": mia and mia.get("cita") and {"cita": mia["cita"], "parrafo": mia["parrafo"]}}
            if esperado and mia and mia.get("cita"):
                item["mismo_parrafo"] = any(mia["parrafo"] == p for _, _, p in esperado)
                item["contiene_cita_maqueta"] = any(
                    normalizar_espacios(c) in normalizar_espacios(mia["cita"]) for _, c, _ in esperado)
            salida[ident][clave] = item
    return salida


# ---------- Cobertura ----------

def analizar(normas, texto_de, min_texto=MIN_TEXTO):
    """Resultados por norma: {id: {rango, texto_suficiente, filas, citas_no_literales}}."""
    res = {}
    for norma in normas:
        texto = texto_de(norma["id"]) or ""
        r = {"rango": norma.get("rango") or "(sin rango)", "titulo": norma.get("titulo"),
             "texto_suficiente": len(texto) >= min_texto, "filas": {}, "citas_no_literales": 0}
        if r["texto_suficiente"]:
            r["filas"] = extraer(norma, texto)
            r["citas_no_literales"] = sum(
                1 for f in r["filas"].values() if f and "cita" in f and not cita_literal(texto, f))
            r["acuerdo_numeracion"] = _acuerdo(norma, r["filas"])
        res[norma["id"]] = r
    return res


def _acuerdo(norma, filas):
    """Numeración frente a lo ya clasificado en la ficha: textos_oficiales.entrada_en_vigor / objeto."""
    oficiales = norma.get("textos_oficiales") or {}
    salida = {}
    for clave_of, clave in (("entrada_en_vigor", "cuando"), ("objeto", "que")):
        p = (oficiales.get(clave_of) or {}).get("parrafo")
        if p and filas.get(clave):
            salida[clave] = filas[clave]["parrafo"] == p
    return salida


def _cuenta(items):
    """% de normas con cada fila (y combinaciones) sobre las que tienen texto suficiente."""
    n = len(items)
    # Una fila cuenta solo si lleva cita literal: lo «clasificado» de A quién (competencias) va aparte.
    def con_cita(r, c):
        return bool((r["filas"].get(c) or {}).get("cita"))
    cont = {c: sum(1 for r in items if con_cita(r, c)) for c in FILAS}
    cont["a_quien_literal"] = cont["a_quien"]
    cont["a_quien_o_competencias"] = sum(1 for r in items if r["filas"].get("a_quien"))
    cont["las_cinco"] = sum(1 for r in items if all(con_cita(r, c) for c in FILAS))
    cont["ninguna"] = sum(1 for r in items if not any(con_cita(r, c) for c in FILAS))
    return {"normas": n, **{k: {"n": v, "pct": round(100 * v / n, 1) if n else 0.0} for k, v in cont.items()}}


def cobertura(resultados, min_normas_rango=30):
    con_texto = [r for r in resultados.values() if r["texto_suficiente"]]
    por_rango = {}
    for r in con_texto:
        por_rango.setdefault(r["rango"], []).append(r)
    grupos, otros = {}, []
    for rango, items in sorted(por_rango.items()):
        if len(items) >= min_normas_rango:
            grupos[rango] = _cuenta(items)
        else:
            otros += items
    if otros:
        grupos["Otros rangos (menos de %d normas)" % min_normas_rango] = _cuenta(otros)
    acuerdos = {}
    for r in con_texto:
        for clave, ok in r.get("acuerdo_numeracion", {}).items():
            a = acuerdos.setdefault(clave, {"comparadas": 0, "iguales": 0})
            a["comparadas"] += 1
            a["iguales"] += bool(ok)
    return {
        "total_normas": len(resultados),
        "sin_texto_suficiente": len(resultados) - len(con_texto),
        "con_texto_suficiente": len(con_texto),
        "global": _cuenta(con_texto),
        "por_rango": grupos,
        "citas_no_literales": sum(r["citas_no_literales"] for r in con_texto),
        "acuerdo_con_ficha": acuerdos,
    }


def ejemplos(resultados, n=N_EJEMPLOS, semilla=SEMILLA):
    ids = sorted(i for i, r in resultados.items() if r["texto_suficiente"])
    elegidos = random.Random(semilla).sample(ids, min(n, len(ids)))
    return [{"id": i, "rango": resultados[i]["rango"], "titulo": resultados[i]["titulo"],
             "filas": resultados[i]["filas"]} for i in elegidos]


# ---------- Informe ----------

def _fila_md(f):
    if not f:
        return "(vacía)"
    extra = f" · clasificado: {f['clasificado']['texto']}" if f.get("clasificado") else ""
    if "cita" not in f:
        return f"(sin cita literal){extra}"
    return f"«{f['cita']}» (párrafo {f['parrafo']}{', recortada' if f.get('truncada') else ''}){extra}"


def informe_md(datos):
    cob = datos["cobertura"]
    L = [f"# Capa 1 por reglas: cobertura ({datos['fecha']})", "",
         "Prototipo sin IA. Citas literales del texto oficial; fila vacía si no hay evidencia.", "",
         f"- Normas: {cob['total_normas']}; sin texto suficiente (sin XML en caché o < {MIN_TEXTO} caracteres): "
         f"{cob['sin_texto_suficiente']}; analizadas: {cob['con_texto_suficiente']}.",
         f"- Citas que NO son subcadena de su párrafo: **{cob['citas_no_literales']}** (debe ser 0).",
         "- Acuerdo de la numeración con la ficha: " + (", ".join(
             f"{k}: {v['iguales']}/{v['comparadas']}" for k, v in cob["acuerdo_con_ficha"].items()) or "sin datos"), "",
         "## Cobertura (% de normas con la fila no vacía)", "",
         "Nota: «A quién (etiqueta genérica, no es cita)» sale casi siempre al 100 % porque es la clasificación ya "
         "hecha, no una cita del texto; no es mérito de la capa 1. La medida que cuenta es «A quién (literal)».", "",
         "| Grupo | Normas | Qué | A quién (literal) | A quién (etiqueta genérica, no es cita) | Cuándo | Cuánto | Plazo | Las 5 | Ninguna |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for nombre, c in [("**Global**", cob["global"]), *cob["por_rango"].items()]:
        L.append(f"| {nombre} | {c['normas']} | " + " | ".join(
            f"{c[k]['pct']}" for k in ["que", "a_quien_literal", "a_quien_o_competencias", "cuando", "cuanto",
                                       "plazo", "las_cinco", "ninguna"]) + " |")
    L += ["", f"## {len(datos['ejemplos'])} ejemplos aleatorios (semilla {SEMILLA}) para revisar a mano", ""]
    for e in datos["ejemplos"]:
        L.append(f"### {e['id']} · {e['rango']}")
        L.append(f"{(e['titulo'] or '')[:200]}")
        for c in FILAS:
            L.append(f"- **{ETIQUETAS[c]}**: {_fila_md(e['filas'].get(c))}")
        L.append("")
    L += ["## Las 3 normas de la maqueta frente al prototipo", ""]
    for ident, filas in datos["maqueta"].items():
        L.append(f"### {ident}")
        for c in FILAS:
            it = filas[c]
            esp = " / ".join(f"{e}: «{ci}» (p. {p})" for e, ci, p in
                             [(x["etiqueta"], x["cita"], x["parrafo"]) for x in it["maqueta"]]) or "(no está en la maqueta)"
            mia = it["prototipo"]
            L.append(f"- **{ETIQUETAS[c]}** maqueta: {esp}")
            L.append(f"  - prototipo: " + (f"«{mia['cita']}» (p. {mia['parrafo']})" if mia else "(vacía)")
                     + (f" · mismo párrafo: {it['mismo_parrafo']}, contiene la cita de la maqueta: "
                        f"{it['contiene_cita_maqueta']}" if "mismo_parrafo" in it else ""))
        L.append("")
    return "\n".join(L) + "\n"


def escribir_informe(datos, carpeta_salida):
    carpeta = Path(carpeta_salida)
    carpeta.mkdir(parents=True, exist_ok=True)
    base = carpeta / f"capa1_cobertura_{datos['fecha']}"
    base.with_suffix(".json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    base.with_suffix(".md").write_text(informe_md(datos), encoding="utf-8")
    return base


def leer_normas(carpeta=CARPETA_NORMAS):
    return [json.loads(a.read_text(encoding="utf-8")) for a in sorted(Path(carpeta).glob("*.json"))]


def ejecutar(carpeta_normas=CARPETA_NORMAS, carpeta_xml=CARPETA_XML, carpeta_salida=CARPETA_SALIDA,
             maqueta=MAQUETA, fecha=None):
    normas = leer_normas(carpeta_normas)
    resultados = analizar(normas, lambda i: texto_en_cache(i, carpeta_xml))
    datos = {"fecha": fecha or date.today().isoformat(), "semilla": SEMILLA,
             "cobertura": cobertura(resultados), "ejemplos": ejemplos(resultados),
             "maqueta": comparar_con_maqueta(leer_maqueta(maqueta), resultados)}
    return datos, escribir_informe(datos, carpeta_salida)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fecha", help="AAAA-MM-DD del informe (por defecto, hoy)")
    args = ap.parse_args()
    datos, base = ejecutar(fecha=args.fecha)
    cob = datos["cobertura"]
    g = cob["global"]
    print(f"Normas {cob['total_normas']} (sin texto suficiente {cob['sin_texto_suficiente']}); "
          f"analizadas {g['normas']}; citas no literales: {cob['citas_no_literales']}")
    print("Cobertura global %: " + ", ".join(f"{ETIQUETAS[c]} {g[c]['pct']}" for c in FILAS)
          + f"; A quién literal {g['a_quien_literal']['pct']}; las 5 {g['las_cinco']['pct']}; ninguna {g['ninguna']['pct']}")
    print(f"Informe: {base}.md / .json")


if __name__ == "__main__":
    main()
