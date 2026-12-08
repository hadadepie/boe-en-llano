"""La vida de cada norma, según la legislación consolidada del BOE.

Uso:
    python -m boe.consolidada                                   # todas las normas de datos/normas
    python -m boe.consolidada --desde 2023-08-17 --hasta 2023-12-31   # una tanda (por fecha de publicación)

La Action semanal (boe.principal) solo consulta las normas de los últimos DIAS_SEMANAL días y,
por turnos, las antiguas que ya tienen «vida» (cada una, cada TURNOS_ANTIGUAS semanas): no guarda
datos/crudo/, así que consultar las 3.774 normas de la XV cada domingo serían más de una hora de
peticiones. Las antiguas se cargan por tandas, a mano.

Para cada norma consulta el análisis jurídico oficial del BOE
(https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/{id}/analisis):
  - nota de entrada en vigor (redactada por el BOE, p. ej. "Entrada en vigor el
    3 de septiembre de 2026"), que da un "desde cuándo" oficial sin IA;
  - referencias anteriores: qué cambia esta norma en otras (MODIFICA, AÑADE…);
  - referencias posteriores: qué le ha pasado después (SE MODIFICA, SE DEROGA,
    SE PUBLICA Acuerdo de convalidación, corrección de errores…), cada una con el código
    del catálogo del BOE (boe.relaciones).

De las consolidadas consulta además los metadatos (…/id/{id}/metadatos) y guarda en «marcas» si el
BOE la da por derogada, anulada o con la vigencia agotada; las usa boe.avisos. Si esa consulta falla o
no trae esos campos, se conservan las marcas que ya tenía. Ante un error de red o del servidor (tras los
reintentos) no se vuelven a pedir metadatos en esa ejecución.

Las referencias posteriores cambian con el tiempo, así que la respuesta en crudo
se renueva cada DIAS_CACHE días. Las normas que el BOE no consolida (muchas
resoluciones y órdenes de trámite) devuelven 404: no tienen "vida".
Solo se reflejan las relaciones expresas que recoge el BOE.
"""

import argparse
import json
import re
import zlib
from datetime import date, datetime
from pathlib import Path

import requests

from boe import descargar, relaciones

URL_METADATOS = "https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/{id}/metadatos"
# «marcas» de la vida de la norma → campo de los metadatos ("S" o "N").
MARCAS = {"derogada": "estatus_derogacion", "anulada": "estatus_anulacion", "vigencia_agotada": "vigencia_agotada"}
URL_ANALISIS = "https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/{id}/analisis"
URL_NORMA = "https://www.boe.es/buscar/act.php?id={id}"
CARPETA_DATOS = Path("datos")
PAUSA_SEGUNDOS = 1.0
DIAS_CACHE = 7
DIAS_CACHE_404 = 2
CABECERAS = {"Accept": "application/json", "User-Agent": "boe-en-llano/0.1 (proyecto educativo)"}

# Relaciones de "anteriores" que indican un cambio real en otra norma (no meras citas).
CAMBIOS = ("MODIFICA", "AÑADE", "DEROGA", "SUPRIME", "SUSTITUYE", "DEJA SIN EFECTO", "PRORROGA", "SUSPENDE")
_MESES = "enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre"
_RE_FECHA = re.compile(rf"de (\d{{1,2}}) de ({_MESES}) de (\d{{4}})")


def _lista(x):
    return x if isinstance(x, list) else ([] if x is None else [x])


def _textos(valor, clave):
    """Textos bajo `clave` en una estructura que puede ser dict, lista o texto suelto."""
    if valor is None:
        return []
    if isinstance(valor, str):
        return [valor]
    if isinstance(valor, list):
        return [t for v in valor for t in _textos(v, clave)]
    if isinstance(valor, dict):
        return _textos(valor.get(clave), clave) if clave in valor else []
    return []


def _unir(valor):
    """Un dict a partir de un dict, una lista de dicts o nada (la API usa las tres formas)."""
    if isinstance(valor, dict):
        return valor
    resultado = {}
    for v in _lista(valor):
        if isinstance(v, dict):
            for k, x in v.items():
                resultado[k] = _lista(resultado.get(k)) + _lista(x)
    return resultado


_limpiar = relaciones.limpiar


def _fecha_iso(texto):
    m = _RE_FECHA.search(texto or "")
    if not m:
        return None
    mes = _MESES.split("|").index(m.group(2)) + 1
    return f"{m.group(3)}-{mes:02d}-{int(m.group(1)):02d}"


def descargar_analisis(identificador, carpeta_datos=CARPETA_DATOS, hoy=None, pausa=PAUSA_SEGUNDOS):
    """Análisis oficial de una norma (dict) o None si el BOE no la consolida.

    Se guarda en datos/crudo/consolidada/ y se reutiliza durante DIAS_CACHE días.
    """
    hoy = hoy or date.today()
    archivo = Path(carpeta_datos) / "crudo" / "consolidada" / f"{identificador}.json"
    if archivo.exists():
        antiguedad = (hoy - datetime.fromtimestamp(archivo.stat().st_mtime).date()).days
        guardado = json.loads(archivo.read_text(encoding="utf-8"))
        # Un 404 puede ser solo que el BOE aún no la ha consolidado (tarda unos días): se reintenta antes.
        if antiguedad < (DIAS_CACHE_404 if guardado.get("no_consolidada") else DIAS_CACHE):
            return None if guardado.get("no_consolidada") else guardado
    # Con reintentos ante cortes y errores 5xx del BOE (un timeout suelto paraba la tanda de 2024).
    respuesta = descargar.pedir(URL_ANALISIS.format(id=identificador), CABECERAS, pausa=pausa)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    if respuesta.status_code == 404:
        archivo.write_text(json.dumps({"no_consolidada": True}), encoding="utf-8")
        return None
    respuesta.raise_for_status()
    datos = respuesta.json()
    archivo.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return datos


def descargar_metadatos(identificador, carpeta_datos=CARPETA_DATOS, hoy=None, pausa=PAUSA_SEGUNDOS):
    """Metadatos oficiales de una norma consolidada, guardados en datos/crudo/consolidada_metadatos/
    y reutilizados durante DIAS_CACHE días. Un error del BOE se lanza y no se guarda."""
    hoy = hoy or date.today()
    archivo = Path(carpeta_datos) / "crudo" / "consolidada_metadatos" / f"{identificador}.json"
    if archivo.exists() and (hoy - datetime.fromtimestamp(archivo.stat().st_mtime).date()).days < DIAS_CACHE:
        return json.loads(archivo.read_text(encoding="utf-8"))
    respuesta = descargar.pedir(URL_METADATOS.format(id=identificador), CABECERAS, pausa=pausa)
    respuesta.raise_for_status()
    datos = respuesta.json()
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return datos


def leer_marcas(datos):
    """{derogada, anulada, vigencia_agotada} o None si la respuesta no trae esos campos."""
    bloque = datos.get("data") if isinstance(datos, dict) else None
    bloque = bloque[0] if isinstance(bloque, list) and bloque else bloque
    if not isinstance(bloque, dict) or any(bloque.get(campo) not in ("S", "N") for campo in MARCAS.values()):
        return None
    return {marca: bloque[campo] == "S" for marca, campo in MARCAS.items()}


def leer_analisis(datos):
    """Convierte la respuesta oficial en lo que muestra la web."""
    bloque = (datos or {}).get("data")
    bloque = bloque[0] if isinstance(bloque, list) and bloque else (bloque or {})
    notas = [_limpiar(n) for n in _textos(bloque.get("notas"), "nota") if n]
    referencias = _unir(bloque.get("referencias"))

    def filas(clave, sub):
        return [r for b in _lista(referencias.get(clave)) for r in _lista((b or {}).get(sub))]

    modifica = []
    for r in filas("anteriores", "anterior"):
        relacion = _limpiar((r.get("relacion") or {}).get("texto")).upper()
        if relacion.startswith(CAMBIOS):
            modifica.append({"relacion": relacion.capitalize(), "texto": _limpiar(r.get("texto")),
                             "id": r.get("id_norma")})
    despues = []
    for r in filas("posteriores", "posterior"):
        relacion = r.get("relacion") or {}
        texto = _limpiar(r.get("texto"))
        hecho = {"relacion": relaciones.normalizar(relacion.get("texto")), "texto": texto,
                 "id": r.get("id_norma"), "fecha": _fecha_iso(texto)}
        if relacion.get("codigo"):
            hecho["codigo"] = str(relacion["codigo"])
        despues.append(hecho)
    despues.sort(key=lambda x: (x["fecha"] or "9999", x["relacion"]))
    vigor = next((n for n in notas if re.search(r"vigor|efectos", n, re.IGNORECASE)), None)
    return {"entrada_en_vigor": vigor, "notas": notas, "modifica": modifica, "despues": despues}


def _es_caida(error):
    """¿Error de red o del servidor? Un 404 u otro 4xx, o una respuesta ilegible, son cosa de esa norma."""
    if isinstance(error, ValueError):  # el JSON ilegible de requests es también RequestException
        return False
    estado = getattr(getattr(error, "response", None), "status_code", None)
    return estado is None or estado >= 500


def vida_de(norma, carpeta_datos=CARPETA_DATOS, hoy=None, caidos=None):
    """`caidos`: conjunto compartido por una ejecución; si tiene algo, no se piden más metadatos."""
    datos = descargar_analisis(norma["id"], carpeta_datos, hoy)
    if datos is None:
        return {"consolidada": False, "consultado": (hoy or date.today()).isoformat()}
    vida = {"consolidada": True, "consultado": (hoy or date.today()).isoformat(),
            "enlace": URL_NORMA.format(id=norma["id"]), **leer_analisis(datos)}
    marcas = None
    if not caidos:
        try:
            marcas = leer_marcas(descargar_metadatos(norma["id"], carpeta_datos, hoy))
        except (requests.RequestException, ValueError) as error:  # sin metadatos no se para la cadena
            print(f"    sin metadatos de {norma['id']} ({error.__class__.__name__}): se conservan las marcas que tenía")
            if caidos is not None and _es_caida(error):
                caidos.add("metadatos")
                print("    no se piden más metadatos en esta ejecución")
    marcas = marcas or (norma.get("vida") or {}).get("marcas")
    if marcas:
        vida["marcas"] = marcas
    return vida


DIAS_SEMANAL = 180  # ventana de la Action semanal (ver arriba)
# Las consolidadas antiguas (fuera de la ventana) se refrescan por turnos: cada semana, una de cada
# TURNOS_ANTIGUAS, así cada una se revisa cada TURNOS_ANTIGUAS semanas y la Action no crece con cada
# tanda cargada (con toda la XV serían ~800 normas, más de una hora de peticiones cada domingo).
TURNOS_ANTIGUAS = 4


def le_toca(identificador, hoy, turnos=TURNOS_ANTIGUAS):
    """¿Le toca a esta norma antigua refrescarse la semana de `hoy`? Fijo por norma (CRC32 del id,
    no `hash()`, que cambia en cada ejecución) y rotando por semanas seguidas."""
    return zlib.crc32(identificador.encode()) % turnos == (hoy.toordinal() // 7) % turnos


def procesar(carpeta_datos=CARPETA_DATOS, hoy=None, desde=None, hasta=None, con_vida=False, turnos=TURNOS_ANTIGUAS):
    """Actualiza «vida» de las normas publicadas entre `desde` y `hasta` (AAAA-MM-DD, incluidos).

    con_vida=True: además, las consolidadas que ya tienen «vida» aunque queden fuera de las fechas
    (la Action semanal las refresca para «qué ha pasado después»), por turnos (`le_toca`). Las que el
    BOE no consolida (~78 %) no se reintentan fuera de la ventana: una norma antigua no pasa a consolidarse."""
    carpeta_datos = Path(carpeta_datos)
    hoy_turno = hoy or date.today()
    cambiadas = 0
    caidos = set()
    for archivo in sorted((carpeta_datos / "normas").glob("*.json")):
        norma = json.loads(archivo.read_text(encoding="utf-8"))
        fecha = norma.get("fecha_publicacion") or ""
        en_fechas = (not desde or fecha >= desde) and (not hasta or fecha <= hasta)
        antigua_que_toca = (con_vida and (norma.get("vida") or {}).get("consolidada")
                            and le_toca(norma["id"], hoy_turno, turnos))
        if not en_fechas and not antigua_que_toca:
            continue
        nueva = vida_de(norma, carpeta_datos, hoy, caidos)
        anterior = {k: v for k, v in (norma.get("vida") or {}).items() if k != "consultado"}
        if {k: v for k, v in nueva.items() if k != "consultado"} != anterior:
            norma["vida"] = nueva
            archivo.write_text(json.dumps(norma, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            cambiadas += 1
    return cambiadas


def main():
    parser = argparse.ArgumentParser(description="Vida de cada norma según la legislación consolidada del BOE.")
    parser.add_argument("--desde", help="AAAA-MM-DD: solo normas publicadas desde esa fecha")
    parser.add_argument("--hasta", help="AAAA-MM-DD: solo normas publicadas hasta esa fecha")
    args = parser.parse_args()
    print(f"Normas con la vida actualizada: {procesar(desde=args.desde, hasta=args.hasta)}")


if __name__ == "__main__":
    main()
