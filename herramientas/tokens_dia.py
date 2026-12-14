"""Mide el uso de tokens de Claude Code por día y modelo, leyendo los transcripts del proyecto.

Solo lectura: no modifica nada. Recorre los `.jsonl` de la carpeta de transcripts
(`~/.claude/projects/<carpeta-del-proyecto>`), cuenta cada respuesta una sola vez y muestra, por día
(zona Europe/Madrid) y modelo, separando sesión principal y subagentes: respuestas, entrada,
cache creada, cache leída y salida; y al final los mensajes de la usuaria por día.

Uso:
    python herramientas/tokens_dia.py [--desde AAAA-MM-DD] [--proyecto CARPETA]
"""

import argparse
import collections
import datetime as dt
import json
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def carpeta_transcripts():
    """Carpeta por defecto: ~/.claude/projects/<ruta del proyecto con : \\ / como guiones>."""
    nombre = str(RAIZ).replace(":", "-").replace("\\", "-").replace("/", "-")
    return Path(os.path.expanduser("~")) / ".claude" / "projects" / nombre


def madrid(ts):
    """Fecha (AAAA-MM-DD) en Europe/Madrid de un instante UTC ISO (`2026-12-13T23:30:00Z`)."""
    u = dt.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S")
    y = u.year

    def ultimo_domingo(mes):
        d = dt.datetime(y, mes + 1, 1) - dt.timedelta(days=1) if mes < 12 else dt.datetime(y, 12, 31)
        return d - dt.timedelta(days=(d.weekday() + 1) % 7)

    ini = ultimo_domingo(3).replace(hour=1)  # 01:00 UTC, último domingo de marzo
    fin = ultimo_domingo(10).replace(hour=1)  # 01:00 UTC, último domingo de octubre
    return (u + dt.timedelta(hours=2 if ini <= u < fin else 1)).strftime("%Y-%m-%d")


def leer(carpeta):
    """(usos, usuaria, ficheros, invalidas): usos = {id: (origen, dia, modelo, [in, cache_c, cache_l, out])}."""
    usos, usuaria, invalidas = {}, {}, 0
    ficheros = sorted(Path(carpeta).rglob("*.jsonl"))
    for f in ficheros:
        origen = "sub" if "subagents" in f.parts else "main"
        with open(f, encoding="utf-8", errors="replace") as fh:
            for linea in fh:
                if '"timestamp"' not in linea or ('"usage"' not in linea and '"type":"user"' not in linea):
                    continue
                try:
                    d = json.loads(linea)
                except ValueError:
                    invalidas += 1
                    continue
                ts = d.get("timestamp")
                if not ts:
                    continue
                m = d.get("message") or {}
                if d.get("type") == "assistant" and isinstance(m.get("usage"), dict):
                    mid = m.get("id") or d.get("requestId")
                    if not mid:
                        invalidas += 1
                        continue
                    u = m["usage"]
                    cur = (origen, madrid(ts), m.get("model", "?"),
                           [u.get("input_tokens", 0) or 0, u.get("cache_creation_input_tokens", 0) or 0,
                            u.get("cache_read_input_tokens", 0) or 0, u.get("output_tokens", 0) or 0])
                    prev = usos.get(mid)
                    # una respuesta sale en varias líneas (un bloque por línea): se queda la de más salida
                    if prev is None or cur[3][3] > prev[3][3]:
                        usos[mid] = cur
                elif d.get("type") == "user" and d.get("uuid"):
                    c = m.get("content")
                    if isinstance(c, str) and c.strip():
                        usuaria.setdefault(d["uuid"], madrid(ts))
                    elif isinstance(c, list) \
                            and any(isinstance(b, dict) and b.get("type") == "text" for b in c) \
                            and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        usuaria.setdefault(d["uuid"], madrid(ts))
    return usos, usuaria, len(ficheros), invalidas


def agregar(usos, usuaria, desde=""):
    """({(dia, origen, modelo): [n, in, cache_c, cache_l, out]}, {dia: mensajes de la usuaria})."""
    tabla = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for origen, dia, modelo, v in usos.values():
        if dia < desde:
            continue
        t = tabla[(dia, origen, modelo)]
        t[0] += 1
        for i in range(4):
            t[i + 1] += v[i]
    msgs = collections.Counter(dia for dia in usuaria.values() if dia >= desde)
    return tabla, msgs


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--proyecto", default=str(carpeta_transcripts()), help="carpeta con los transcripts (.jsonl)")
    p.add_argument("--desde", default="", help="primer día a incluir (AAAA-MM-DD)")
    a = p.parse_args()
    usos, usuaria, nficheros, invalidas = leer(a.proyecto)
    tabla, msgs = agregar(usos, usuaria, a.desde)
    print(f"ficheros={nficheros} respuestas_unicas={len(usos)} lineas_invalidas={invalidas}")
    print("dia | origen | modelo | respuestas | entrada | cache_creada | cache_leida | salida")
    for (dia, origen, modelo), (n, i, cc, cl, o) in sorted(tabla.items()):
        print(f"{dia} | {origen} | {modelo} | {n} | {i} | {cc} | {cl} | {o}")
    print("mensajes de la usuaria por dia:", dict(sorted(msgs.items())))


if __name__ == "__main__":
    main()
