"""Cuántas fichas enseñan la misma frase en «Qué» (Lo esencial) y en «¿Qué es?». Solo lee datos/normas/.

Uso: python herramientas/medir_repeticiones_ficha.py
"""

import collections
import difflib
import glob
import json
import re

MIN_FILAS_CAPA1 = 3   # web/app.js: sin «Qué», con menos filas no se enseña «Lo esencial»


def espacios(t):
    return " ".join((t or "").split())


def sin_numeracion(t):   # sinNumeracion() de web/app.js
    return re.sub(r"^(?:\d+\.|[a-z]\))\s+", "", t or "")


def primera_frase(t, maximo=230):   # primeraFrase() de web/app.js
    t = espacios(t)
    m = re.search(r"\.\s", t)
    frase = t[:m.start() + 1] if m and m.start() > 40 else t
    return re.sub(r"\s\S*$", "", frase[:maximo]) + "…" if len(frase) > maximo else frase


def limpio(t):
    return espacios(sin_numeracion(t)).rstrip("….: ").lower()


def clase(a, b):
    if a == b:
        return "igual"
    if a in b or b in a:
        return "contenido"
    comun = difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match().size
    parte = comun / max(1, min(len(a), len(b)))
    return "casi" if parte >= .8 else "parcial" if parte >= .4 else "distinto"


def main():
    tot = collections.Counter()
    for ruta in glob.glob("datos/normas/*.json"):
        with open(ruta, encoding="utf-8") as f:
            n = json.load(f)
        capa1 = n.get("capa1") or {}
        que = capa1.get("que")
        objeto = (n.get("textos_oficiales") or {}).get("objeto")
        tot["normas"] += 1
        tot["con fila Qué"] += bool(que)
        tot["con objeto"] += bool(objeto)
        tot["Qué acaba en dos puntos"] += bool(que) and que["cita"].strip().endswith(":")
        if not (que and objeto) or (n.get("ficha") or {}).get("estado") == "ok":
            continue
        tot["se ven las dos"] += 1
        k = clase(limpio(primera_frase(sin_numeracion(objeto["texto"]))), limpio(que["cita"]))
        tot[k] += 1
        if k in ("igual", "contenido", "casi"):
            tot["repiten"] += 1
            tot["repiten y sin Qué se quedan sin bloque"] += len(capa1) - 1 < MIN_FILAS_CAPA1
            if "parrafo" in objeto:
                tot["repiten y mismo párrafo"] += objeto["parrafo"] == que["parrafo"]
    for k, v in tot.items():
        print(f"{v:5}  {k}")


if __name__ == "__main__":
    main()
