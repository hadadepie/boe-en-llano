"""
Validación agregada del censo electoral de la ciudad de Madrid.

Compara, por distrito y por sección censal, los electores residentes (CER) de
una elección con los españoles de 18 o más años empadronados. Solo usa datos
públicos y agregados de fuentes oficiales; no maneja ni produce datos personales.

Fuentes:
  - Ministerio del Interior (infoelectoral, área de descargas): fichero MESA,
    registro 09 (datos de cada mesa, con su censo).
  - Ayuntamiento de Madrid (datos.madrid.es): Padrón municipal por sección
    censal, edad y nacionalidad.

Uso (desde la raíz del repositorio):
  python -m censo_madrid.validar                       # generales 23J 2023
  python -m censo_madrid.validar --listar-padron
  python -m censo_madrid.validar --padron RUTA_O_URL
  python -m censo_madrid.validar --eleccion municipales --mes 05
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import statistics
import time
import zipfile
from collections import defaultdict
from pathlib import Path

import requests

URL_MESAS = "https://infoelectoral.interior.gob.es/estaticos/docxl/apliextr/{tipo}{anno}{mes}_MESA.zip"
CKAN_API = "https://datos.madrid.es/api/3/action/package_show?id={id}"
PADRON_ACTUAL = "200076-0-padron"
PADRON_HISTORICO = "209163-0-padron-municipal-historico"

TIPOS = {"generales": "02", "municipales": "04", "europeas": "07"}
PROV_MADRID, MUN_MADRID = "28", "079"
# El voto de residentes en el extranjero (CERA) va al municipio 999 (FICHEROS.rtf del ZIP),
# así que el filtro por municipio ya lo deja fuera.

CRUDO = Path("datos/crudo/censo_madrid")
SALIDA = Path("datos/censo_madrid")

DISTRITOS = {
    1: "Centro", 2: "Arganzuela", 3: "Retiro", 4: "Salamanca", 5: "Chamartín",
    6: "Tetuán", 7: "Chamberí", 8: "Fuencarral-El Pardo", 9: "Moncloa-Aravaca",
    10: "Latina", 11: "Carabanchel", 12: "Usera", 13: "Puente de Vallecas",
    14: "Moratalaz", 15: "Ciudad Lineal", 16: "Hortaleza", 17: "Villaverde",
    18: "Villa de Vallecas", 19: "Vicálvaro", 20: "San Blas-Canillejas", 21: "Barajas",
}

_sesion = requests.Session()
_sesion.headers["User-Agent"] = "boe-en-llano/0.1 (proyecto educativo)"


def _get(url: str, timeout: int = 120) -> requests.Response:
    time.sleep(1)  # pausa entre peticiones (norma del proyecto)
    r = _sesion.get(url, timeout=timeout)
    r.raise_for_status()
    return r


# ---------------------------------------------------------------- descargas

def descargar(url: str, destino: Path) -> Path:
    """Descarga a disco salvo que ya esté guardado (no se descarga dos veces)."""
    if destino.exists() and destino.stat().st_size > 0:
        print(f"  (ya guardado) {destino}")
        return destino
    print(f"  Descargando {url}")
    contenido = _get(url).content
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(contenido)
    return destino


def recursos_padron() -> list[dict]:
    recursos = []
    for ds in (PADRON_HISTORICO, PADRON_ACTUAL):
        try:
            for res in _get(CKAN_API.format(id=ds), timeout=60).json()["result"]["resources"]:
                res["_dataset"] = ds
                recursos.append(res)
        except Exception as exc:  # el portal reorganiza su catálogo a veces
            print(f"  Aviso: no se pudo leer el catálogo {ds}: {exc}")
    return recursos


def elegir_padron(anno: str, recursos: list[dict]) -> tuple[str, str]:
    """El CSV del padrón cuyo nombre o URL menciona el año (prefiere enero)."""
    def es_csv(r):
        return "csv" in (r.get("format") or "").lower() or r.get("url", "").lower().endswith(".csv")

    def puntos(r):
        texto = f"{r.get('name', '')} {r.get('description', '')} {r.get('url', '')}".lower()
        return (anno in texto) * 10 + ("enero" in texto or f"{anno}01" in texto)

    csvs = sorted((r for r in recursos if es_csv(r)), key=puntos, reverse=True)
    if not csvs or puntos(csvs[0]) < 10:
        raise SystemExit(
            f"No encontré el padrón de {anno} en datos.madrid.es.\n"
            "Ejecuta con --listar-padron y pasa el CSV elegido con --padron RUTA_O_URL.")
    return csvs[0].get("name", ""), csvs[0]["url"]


# ------------------------------------------------ datos electorales (reg. 09)

# Diseño de registro del fichero 09 (posiciones 1-based e inclusivas).
CAMPOS_09 = {
    "provincia": (12, 13), "municipio": (14, 16), "distrito": (17, 18),
    "seccion": (19, 22), "mesa": (23, 23), "censo_ine": (24, 30),
    "blancos": (66, 72), "nulos": (73, 79), "candidaturas": (80, 86),
}
# Las posiciones 52-65 son los avances de participación (votantes a media jornada),
# no el total: los votantes finales son blancos + nulos + votos a candidaturas.


def parsear_registro_09(texto: str) -> list[dict]:
    filas = []
    for linea in texto.splitlines():
        if len(linea) < 86:
            continue
        f = {k: linea[a - 1:b] for k, (a, b) in CAMPOS_09.items()}
        for k in ("censo_ine", "blancos", "nulos", "candidaturas"):
            f[k] = int(f[k]) if f[k].strip().isdigit() else 0
        f["votantes"] = f["blancos"] + f["nulos"] + f["candidaturas"]
        filas.append(f)
    return filas


def leer_mesas(zip_path: Path) -> list[dict]:
    with zipfile.ZipFile(zip_path) as z:
        nombres = [n for n in z.namelist() if Path(n).name.upper().startswith("09")]
        if not nombres:
            raise SystemExit(f"El ZIP {zip_path} no contiene el fichero 09 de mesas.")
        return parsear_registro_09(z.read(nombres[0]).decode("latin-1"))


def electores_madrid(mesas: list[dict]) -> dict[tuple[int, int], dict]:
    """Electores residentes (CER) y votantes de Madrid ciudad por (distrito, sección)."""
    agg = defaultdict(lambda: {"electores_cer": 0, "votantes": 0, "mesas": 0})
    for m in mesas:
        if m["provincia"] != PROV_MADRID or m["municipio"] != MUN_MADRID:
            continue
        # Sección: tres dígitos y un cuarto carácter (espacio, letra o dígito) que el padrón no tiene.
        clave = (int(m["distrito"]), int(m["seccion"][:3]))
        agg[clave]["electores_cer"] += m["censo_ine"]
        agg[clave]["votantes"] += m["votantes"]
        agg[clave]["mesas"] += 1
    if not agg:
        raise SystemExit("No hay mesas del municipio de Madrid en el fichero.")
    return dict(agg)


# -------------------------------------------------------------------- padrón

def _normalizar(col: str) -> str:
    col = col.strip().upper()
    for a, b in (("Ñ", "N"), ("Á", "A"), ("É", "E"), ("Í", "I"), ("Ó", "O"), ("Ú", "U")):
        col = col.replace(a, b)
    return {"COD_DIST_SECCI": "COD_DIST_SECCION"}.get(col, col)


def _entero(valor) -> int:
    valor = (valor or "").strip()
    return int(valor) if valor.isdigit() else 0


def _edad(valor) -> int | None:
    """Edad del padrón: «33» o el tramo abierto «100 o +» (se toma 100)."""
    digitos = ""
    for c in (valor or "").strip():
        if not c.isdigit():
            break
        digitos += c
    return int(digitos) if digitos else None


def leer_padron(contenido: bytes) -> list[dict]:
    for enc in ("utf-8-sig", "latin-1"):
        try:
            texto = contenido.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    muestra = texto[:2000]
    sep = ";" if muestra.count(";") > muestra.count(",") else ","
    lector = csv.DictReader(io.StringIO(texto), delimiter=sep)
    lector.fieldnames = [_normalizar(c) for c in lector.fieldnames]
    requeridas = {"COD_DISTRITO", "COD_SECCION", "COD_EDAD_INT",
                  "ESPANOLESHOMBRES", "ESPANOLESMUJERES"}
    faltan = requeridas - set(lector.fieldnames)
    if faltan:
        raise SystemExit(f"Al padrón le faltan columnas: {sorted(faltan)}.\n"
                         f"Columnas encontradas: {lector.fieldnames}")
    return list(lector)


def espanoles_adultos(filas: list[dict], edad_min: int = 18) -> dict[tuple[int, int], int]:
    agg = defaultdict(int)
    for f in filas:
        d, s = f["COD_DISTRITO"].strip(), f["COD_SECCION"].strip()
        if not (d.isdigit() and s.isdigit()):
            continue
        edad = _edad(f["COD_EDAD_INT"])
        if edad is None or edad < edad_min:
            continue
        agg[(int(d), int(s))] += _entero(f["ESPANOLESHOMBRES"]) + _entero(f["ESPANOLESMUJERES"])
    return dict(agg)


# --------------------------------------------------------------- indicadores

def indicadores(electores: dict, padron: dict, umbral_z: float = 3.5, min_celda: int = 10):
    """Devuelve (por_distrito, por_seccion, sin_pareja)."""
    comunes = sorted(electores.keys() & padron.keys())
    sin_pareja = sorted(electores.keys() ^ padron.keys())

    secciones = []
    for d, s in comunes:
        e, p = electores[(d, s)], padron[(d, s)]
        secciones.append({"distrito": d, "seccion": s, "electores_cer": e["electores_cer"],
                          "espanoles_18_mas": p, "votantes": e["votantes"],
                          "ratio": e["electores_cer"] / p if p else None})

    # z-score robusto (mediana y MAD) sobre las secciones publicables
    validas = [r["ratio"] for r in secciones
               if r["ratio"] is not None and min(r["electores_cer"], r["espanoles_18_mas"]) >= min_celda]
    med = statistics.median(validas) if validas else 0
    mad = statistics.median(abs(x - med) for x in validas) if validas else 0

    distritos = defaultdict(lambda: {"secciones": 0, "electores_cer": 0, "espanoles_18_mas": 0,
                                     "votantes": 0, "secciones_atipicas": 0})
    for r in secciones:
        pequena = min(r["electores_cer"], r["espanoles_18_mas"]) < min_celda
        z = 0.6745 * (r["ratio"] - med) / mad if (mad and r["ratio"] is not None) else 0.0
        r["z_robusto"] = None if pequena else round(z, 3)
        r["atipica"] = (not pequena) and abs(z) > umbral_z
        r["participacion"] = (round(r["votantes"] / r["electores_cer"], 4)
                              if r["electores_cer"] and not pequena else None)
        if r["ratio"] is not None:
            r["ratio"] = None if pequena else round(r["ratio"], 4)

        t = distritos[r["distrito"]]
        t["secciones"] += 1
        for k in ("electores_cer", "espanoles_18_mas", "votantes"):
            t[k] += r[k]
        t["secciones_atipicas"] += r["atipica"]
        if pequena:  # supresión de celdas pequeñas antes de publicar
            r["electores_cer"] = r["espanoles_18_mas"] = r["votantes"] = None

    por_distrito = []
    for d in sorted(distritos):
        t = distritos[d]
        por_distrito.append({
            "distrito": d, "nombre": DISTRITOS.get(d, ""), **t,
            "ratio": round(t["electores_cer"] / t["espanoles_18_mas"], 4) if t["espanoles_18_mas"] else None,
            "participacion": round(t["votantes"] / t["electores_cer"], 4) if t["electores_cer"] else None,
        })
    return por_distrito, secciones, sin_pareja


def _miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def informe(por_distrito, secciones, sin_pareja, meta: dict) -> str:
    te = sum(d["electores_cer"] for d in por_distrito)
    tp = sum(d["espanoles_18_mas"] for d in por_distrito)
    lineas = [
        f"# Censo electoral de Madrid frente al padrón ({meta['eleccion']} {meta['anno']}-{meta['mes']})",
        "",
        "Indicio estadístico agregado, no prueba de errores individuales.",
        "",
        f"- Padrón usado: {meta['padron']}",
        f"- Electores residentes (CER) en las secciones que cruzan: {_miles(te)}",
        f"- Españoles de 18 o más años empadronados: {_miles(tp)}",
        f"- Ratio global: {te / tp:.4f}" if tp else "- Ratio global: sin dato",
        f"- Secciones que cruzan: {len(secciones)}; sin pareja (cambios de límites): {len(sin_pareja)}",
        f"- Secciones atípicas (|z robusto| > {meta['umbral_z']}): {sum(r['atipica'] for r in secciones)}",
        "",
        "## Por distrito",
        "",
        "| Distrito | Electores CER | Españoles 18+ | Ratio | Participación | Secc. atípicas |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for d in por_distrito:
        ratio = f"{d['ratio']:.4f}" if d["ratio"] is not None else "sin dato"
        part = f"{d['participacion']:.1%}" if d["participacion"] is not None else "sin dato"
        lineas.append(f"| {d['distrito']:02d} {d['nombre']} | {_miles(d['electores_cer'])} | "
                      f"{_miles(d['espanoles_18_mas'])} | {ratio} | {part} | {d['secciones_atipicas']} |")
    lineas += [
        "",
        "## Lo que este dato no dice",
        "",
        "- Una ratio cercana a 1 indica que el censo de residentes cuadra con el padrón.",
        "- Desviaciones pequeñas son normales: el padrón es a 1 de enero y el censo se cierra",
        "  semanas antes de la elección (jóvenes que cumplen 18, cambios de domicilio pendientes).",
        "- En municipales también votan extranjeros con derecho a voto: la ratio sale algo por encima de 1.",
        "- Una sección atípica es un punto para mirar con más detalle, no un error confirmado.",
        "- Las celdas con menos de 10 personas se suprimen para evitar re-identificación.",
    ]
    return "\n".join(lineas) + "\n"


def _guardar_csv(ruta: Path, filas: list[dict]):
    with ruta.open("w", newline="", encoding="utf-8") as f:
        if not filas:
            return
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)


# ---------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--eleccion", default="generales", choices=sorted(TIPOS))
    ap.add_argument("--anno", default="2023")
    ap.add_argument("--mes", default="07", help="Mes de la elección, MM (23J 2023 = 07)")
    ap.add_argument("--mesas", help="ZIP MESA ya descargado a mano")
    ap.add_argument("--padron", help="Ruta o URL del CSV del padrón")
    ap.add_argument("--listar-padron", action="store_true", help="Lista los CSV del padrón publicados")
    ap.add_argument("--umbral-z", type=float, default=3.5)
    ap.add_argument("--min-celda", type=int, default=10)
    ap.add_argument("--salida", default=str(SALIDA))
    args = ap.parse_args(argv)

    if args.listar_padron:
        for r in recursos_padron():
            print(f"- [{r['_dataset']}] {r.get('name')} ({r.get('format')})\n  {r.get('url')}")
        return

    tipo = TIPOS[args.eleccion]
    salida = Path(args.salida) / f"{args.eleccion}_{args.anno}_{args.mes}"
    salida.mkdir(parents=True, exist_ok=True)

    print("1/3 Datos electorales (Ministerio del Interior)")
    zip_path = Path(args.mesas) if args.mesas else descargar(
        URL_MESAS.format(tipo=tipo, anno=args.anno, mes=args.mes),
        CRUDO / f"{tipo}{args.anno}{args.mes}_MESA.zip")
    electores = electores_madrid(leer_mesas(zip_path))
    print(f"  {len(electores)} secciones, {_miles(sum(e['electores_cer'] for e in electores.values()))} electores CER")

    print("2/3 Padrón (Ayuntamiento de Madrid)")
    if args.padron:
        etiqueta = args.padron
        contenido = (_get(args.padron, 300).content if args.padron.startswith("http")
                     else Path(args.padron).read_bytes())
    else:
        etiqueta, url = elegir_padron(args.anno, recursos_padron())
        print(f"  Elegido: {etiqueta}")
        contenido = descargar(url, CRUDO / f"padron_{args.anno}.csv").read_bytes()
    padron = espanoles_adultos(leer_padron(contenido))
    print(f"  {len(padron)} secciones, {_miles(sum(padron.values()))} españoles de 18 o más")

    print("3/3 Indicadores")
    por_distrito, secciones, sin_pareja = indicadores(electores, padron, args.umbral_z, args.min_celda)
    meta = {"eleccion": args.eleccion, "anno": args.anno, "mes": args.mes,
            "padron": etiqueta, "umbral_z": args.umbral_z, "min_celda": args.min_celda}
    _guardar_csv(salida / "por_distrito.csv", por_distrito)
    _guardar_csv(salida / "por_seccion.csv", secciones)
    _guardar_csv(salida / "secciones_sin_pareja.csv",
                 [{"distrito": d, "seccion": s} for d, s in sin_pareja])
    (salida / "informe.md").write_text(informe(por_distrito, secciones, sin_pareja, meta), encoding="utf-8")
    (salida / "metadatos.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Listo: {salida}")


if __name__ == "__main__":
    main()
