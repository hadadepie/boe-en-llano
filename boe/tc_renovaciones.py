"""Histórico AGREGADO de renovaciones del Tribunal Constitucional desde 2010, con trazabilidad.

Uso:
    python -m boe.tc_renovaciones                # descarga lo que falte y escribe datos/tc_renovaciones*.json
    python -m boe.tc_renovaciones --sin-red      # solo con lo ya guardado en datos/crudo/tc_renovaciones/

Fuentes (todas oficiales):
  - las fichas del Tribunal (`magistrados-detalle.aspx?ListItemId=N`): cargos con años, «A propuesta del X» y la
    lista de Reales Decretos de nombramiento y cese (el título del Real Decreto da número y fecha);
  - esos Reales Decretos en el BOE (módulo `boe.lector_decretos`): fecha oficial, «a propuesta del …» y causa del cese.

Qué se hace con cada cosa:
  - El órgano proponente sale del texto del Real Decreto (nombramiento: «y a propuesta del X»; cese: «nombrado a
    propuesta del X»). La cabecera de la ficha solo es respaldo y, si discrepa, se avisa (`avisos`).
  - Solo cuentan los Reales Decretos de Magistrado. Presidente, Vicepresidente, correcciones de errores y personal del
    Tribunal (letrados, Fiscal Jefe…) quedan fuera de los recuentos.
  - Una «renovación» es una fecha con dos o más nombramientos; uno solo es «nombramiento_individual»; solo ceses,
    «cese_sin_nombramiento». Qué vacante cubre cada nombramiento NO se deduce (LOTC art. 16.5): queda como regla.
  - Salidas sin Real Decreto (fallecimiento, renuncia): tipo propio, con la fecha solo si la ficha la da.
  - Duración de cada cargo: de fecha de Real Decreto a fecha de Real Decreto. El cese surte efecto «a partir de la toma
    de posesión de quien hubiera de sucederle», así que NO es el tiempo exacto en el cargo.
  - Sin nombres: solo el ListItemId de la ficha, números de Real Decreto, ids BOE-A y URL de cada dato.

Salidas (en Git): datos/tc_renovaciones.json (agregado) y datos/tc_renovaciones_detalle.json (fichas, mandatos,
Reales Decretos y fichas no parseadas con el motivo). Lo descargado va a datos/crudo/tc_renovaciones/ (fuera de
Git) y no se vuelve a pedir; pausa de 1 s entre peticiones.
"""

import argparse
import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote, urljoin

from boe import descargar, lector_decretos

CARPETA_DATOS = Path("datos")
CARPETA_CRUDO = Path("datos/crudo/tc_renovaciones")
BASE_TC = "https://www.tribunalconstitucional.es"
URL_FICHA = BASE_TC + "/es/tribunal/Composicion-Organizacion/composicion/paginas/magistrados-detalle.aspx?ListItemId={id}"
DESDE = "2010-01-01"  # el histórico agregado empieza en la renovación de diciembre de 2010
MAX_VACIAS_SEGUIDAS = 6  # al pedir fichas nuevas, se para tras tantas seguidas sin ficha
ULTIMA_CONOCIDA = 112
REGLA_VACANTES = ("LOTC art. 16.5: las vacantes por causa distinta de la expiración del plazo se cubren con el mismo "
                  "procedimiento y por el tiempo que restaba al Magistrado anterior; qué vacante cubre cada nombramiento "
                  "individual no se deduce aquí (pendiente).")
# Los PDF de la web del Tribunal suelen llevar apellidos en el nombre del archivo: no se publican (la trazabilidad
# va por la URL de la ficha y, desde 2010, por el BOE). Con True se conservan como `url_documento_tc`.
CONSERVAR_URL_DOCUMENTO_TC = False
SUMARIOS_COMPARTIDOS = descargar.CARPETA_SUMARIOS  # solo lectura: los sumarios que ya guardó la descarga diaria
ORGANO_CORTO = {"Consejo General del Poder Judicial": "CGPJ"}

_FILA = re.compile(r'<li><a target="_blank" href="([^"]*)">(.*?)</a>', re.S)
_RD = re.compile(r"^\s*Real\s+[Dd]ecreto\s+(\d{1,4})/(\d{4})\s*[,.]\s*de\s+(?:de\s+)?(\d{1,2})\s*(?:de\s+)*([A-Za-záéíóú]+)")
_CARGOS = {"magistrad": "magistrado", "presidente": "presidente", "presidenta": "presidente",
           "vicepresidente": "vicepresidente", "vicepresidenta": "vicepresidente", "fiscal": "fiscal"}


def _texto(trozo):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", trozo)).split())


# --- Fichas: descarga y lectura -------------------------------------------------------------------

def _bloque_nombramientos(texto):
    """La pestaña «Nombramientos» de la ficha (hasta la siguiente pestaña), para no leer enlaces de otras."""
    ini = texto.find('id="tab_nombramientos"')
    if ini < 0:
        return ""
    fin = texto.find('role="tabpanel"', ini + 10)
    return texto[ini:fin if fin > 0 else len(texto)]


def _tiene_datos(texto):
    return "cabeceraMagistrado" in texto or bool(_FILA.search(_bloque_nombramientos(texto)))


def descargar_fichas(carpeta=CARPETA_CRUDO / "fichas", hasta=None, refrescar=False, red=True, pausa=descargar.PAUSA_SEGUNDOS, avisos=None):
    """Garantiza en `carpeta` el HTML de las fichas 1..N y devuelve {ListItemId: html}.

    No pide dos veces lo guardado, salvo con `refrescar` y las vacías POSTERIORES a la última ficha con datos
    (así se ven las fichas nuevas). Sin `hasta`, para tras MAX_VACIAS_SEGUIDAS fichas vacías seguidas pasada la
    ULTIMA_CONOCIDA. Sin red, solo lo que hay.
    Un estado distinto de 200 (403, 404, 5xx…) en una ficha anterior a la última con datos se anota en `avisos`
    (lista opcional) como «ficha N: http_NNN»; en las posteriores es lo esperado (ya no hay fichas) y no se avisa."""
    carpeta = Path(carpeta)
    guardadas = {int(p.stem): p for p in carpeta.glob("*.html")}
    ultima_con_datos = max((n for n, p in guardadas.items() if _tiene_datos(p.read_bytes().decode("utf-8", errors="replace"))), default=0)
    fichas, vacias, n = {}, 0, 0
    while True:
        n += 1
        if (hasta and n > hasta) or (not red and n > max(guardadas, default=0)):
            break
        archivo = carpeta / f"{n}.html"
        if red and (refrescar or n not in guardadas or (n > ultima_con_datos and not _tiene_datos(archivo.read_bytes().decode("utf-8", errors="replace")))):
            r = descargar.pedir(URL_FICHA.format(id=n), {"User-Agent": descargar.CABECERAS["User-Agent"]}, pausa)
            if r.status_code == 200:
                carpeta.mkdir(parents=True, exist_ok=True)
                archivo.write_bytes(r.content)
            elif avisos is not None and n <= ultima_con_datos:
                avisos.append(f"ficha {n}: no se ha podido descargar (http_{r.status_code}); no se usa")
        texto = archivo.read_bytes().decode("utf-8", errors="replace") if archivo.exists() else ""
        if texto:
            fichas[n] = texto
        vacias = 0 if _tiene_datos(texto) else vacias + 1
        if not hasta and n >= ULTIMA_CONOCIDA and vacias >= MAX_VACIAS_SEGUIDAS:
            break
    return fichas


def clasificar_item(texto):
    """Qué es cada línea de «Nombramientos» de una ficha: Real Decreto (tipo, cargo, número, fecha) u otra cosa."""
    texto = " ".join((texto or "").split())
    m = _RD.match(texto)
    if m:
        nombre_mes = m.group(4).lower()  # «21 defebrero»: se ha visto pegado
        mes = lector_decretos.MESES.get(nombre_mes) or lector_decretos.MESES.get(nombre_mes[2:] if nombre_mes.startswith("de") else nombre_mes)
        t = lector_decretos._tipo(texto)
        c = re.search(r"(?:nombr[ae]|como)\s+(?:a\s+)?(Magistrad|Presidente|Presidenta|Vicepresidente|Vicepresidenta|Fiscal)", texto, re.I)
        try:
            fecha = date(int(m.group(2)), mes, int(m.group(3))).isoformat() if mes else None
        except ValueError:
            fecha = None
        return {"tipo": t if t != "otro" else "rd_otro", "cargo": _CARGOS[c.group(1).lower()] if c else None,
                "numero": f"{int(m.group(1))}/{m.group(2)}", "fecha": fecha}
    fecha = lector_decretos.fecha_de(texto)
    if re.match(r"Correcci[oó]n de errores", texto, re.I):
        return {"tipo": "correccion_errores", "cargo": None, "numero": None, "fecha": None}
    if re.search(r"falleci", texto, re.I):
        return {"tipo": "fallecimiento", "cargo": "magistrado", "numero": None, "fecha": fecha}
    if re.match(r"Renuncia", texto, re.I):
        return {"tipo": "renuncia", "cargo": "magistrado", "numero": None, "fecha": fecha}
    if re.match(r"(Resoluci|Orden|Acuerdo|Nombramiento|Real Decreto)", texto, re.I) or re.search(r"\bnombr", texto, re.I):
        return {"tipo": "personal", "cargo": None, "numero": None, "fecha": fecha}
    return {"tipo": "otro", "cargo": None, "numero": None, "fecha": fecha}


def parsear_ficha(ficha_id, texto):
    """HTML de una ficha -> {ficha, url, cabecera, cargo_magistrado, organo_cabecera, items}. Sin nombres."""
    cab = re.search(r'<div class="cabeceraMagistrado"[^>]*>(.*?)</div>', texto, re.S)
    cabecera = cab.group(1) if cab else ""
    cargos = [_texto(c) for c in re.findall(r"<h4 class=\"cargo\d?\">(.*?)</h4>", cabecera, re.S)]
    prop = re.search(r'<p class="propuesta[^"]*">(.*?)</p>', cabecera, re.S)
    organo, _ = lector_decretos.organo_de(_texto(prop.group(1)) if prop else "")
    bloque = _bloque_nombramientos(texto)
    items = []
    for k, (href, titulo) in enumerate(_FILA.findall(bloque), 1):
        d = clasificar_item(_texto(titulo))
        boe = re.search(r"BOE-A-\d{4}-\d+", href)
        d.update({"id": f"{ficha_id}-{k}", "url_tc": quote(urljoin(BASE_TC, html.unescape(href).strip()), safe="/:%?=&"),
                  "boe_id_enlace": boe.group(0) if boe else None})
        items.append(d)
    return {"ficha": ficha_id, "url": URL_FICHA.format(id=ficha_id), "cabecera": bool(cab), "cargos": cargos,
            "cargo_magistrado": next((c for c in cargos if c.lower().startswith("magistrad")), None),
            "organo_cabecera": organo, "items": items}


def motivo_no_parseada(f):
    """Por qué una ficha no es de un Magistrado (o None si lo es)."""
    if any(i["tipo"] == "nombramiento" and i["cargo"] == "magistrado" for i in f["items"]):
        return None
    if any(i["cargo"] == "fiscal" for i in f["items"]):
        return ("fiscal", "Fiscal Jefe de la Fiscalía ante el Tribunal Constitucional: no es Magistrado")
    if any(i["tipo"] == "personal" for i in f["items"]):
        return ("personal_tribunal", "Personal del Tribunal (nombramiento por Resolución, Orden o Acuerdo): no es Magistrado")
    if f["cabecera"]:
        return ("sin_datos", "La ficha existe (hay cabecera) pero sin cargo ni nombramientos publicados")
    return ("inexistente", "La página no devuelve ficha (sin cabecera ni nombramientos)")


# --- Reales Decretos: BOE ---------------------------------------------------------------------------

def resolver_decretos(eventos, carpeta=CARPETA_CRUDO, red=True, pausa=descargar.PAUSA_SEGUNDOS):
    """Añade a los eventos de Magistrado desde DESDE los datos del BOE: id, fecha oficial, órgano, fórmula y causa."""
    for e in eventos:
        if e["tipo"] not in ("nombramiento", "cese") or e["cargo"] != "magistrado" or not e["numero"]:
            continue
        if not e["fecha"] or e["fecha"] < DESDE:
            continue
        id_boe = e["boe_id_enlace"] or lector_decretos.localizar_decreto(
            e["numero"], e["fecha"], carpeta / "sumarios", (SUMARIOS_COMPARTIDOS,), red, pausa=pausa)
        e["boe_id"] = id_boe
        rd = lector_decretos.leer_decreto(id_boe, carpeta / "decretos", red, pausa) if id_boe else None
        if not rd:
            continue
        e.update({"url_boe": rd["url"], "fecha_publicacion": rd["fecha_publicacion"], "organo_proponente": rd["organo_proponente"],
                  "fuente_organo": "rd_boe" if rd["organo_proponente"] else None, "formula": rd["formula"], "causa": rd["causa"]})
        if rd["fecha"] != e["fecha"]:
            e["aviso"] = f"fecha en la ficha {e['fecha']} y en el BOE {rd['fecha']}: se usa la del BOE"
            e["fecha"] = rd["fecha"]
    return eventos


# --- Construcción -------------------------------------------------------------------------------------

def _orden(e):
    # a igual fecha, primero los ceses (un cese por expiración y el nuevo nombramiento salen el mismo día)
    return (e["fecha"] or "9999", 0 if e["tipo"] == "cese" else 1, e["id"])


def _mandatos(ficha_id, eventos, avisos):
    """Pares nombramiento -> cese/salida de un Magistrado, con duración de Real Decreto a Real Decreto."""
    rd = sorted((e for e in eventos if e["tipo"] in ("nombramiento", "cese")), key=_orden)
    sin_rd = [e for e in eventos if e["tipo"] in ("fallecimiento", "renuncia")]
    mandatos, abierto = [], None
    for e in rd:
        if e["tipo"] == "nombramiento":
            if abierto:
                avisos.append(f"ficha {ficha_id}: nombramiento {e['numero']} sin cese del anterior")
                mandatos.append(abierto)
            abierto = {"desde": e["fecha"], "evento_desde": e["id"], "url_desde": e.get("url_boe") or e["url_ficha"]}
        elif abierto:
            abierto.update({"hasta": e["fecha"], "evento_hasta": e["id"], "url_hasta": e.get("url_boe") or e["url_ficha"],
                            "fin": "cese_rd", "causa_cese": e.get("causa")})
            mandatos.append(abierto)
            abierto = None
        else:
            avisos.append(f"ficha {ficha_id}: cese {e['numero']} sin nombramiento en la ficha")
    for s in sin_rd:
        if abierto and "hasta" not in abierto:
            abierto.update({"hasta": s["fecha"], "evento_hasta": s["id"], "url_hasta": s["url_ficha"], "fin": s["tipo"]})
            mandatos.append(abierto)
            abierto = None
        elif mandatos:
            mandatos[-1].setdefault("salidas_sin_rd", []).append({"tipo": s["tipo"], "fecha": s["fecha"], "url": s["url_ficha"]})
    if abierto:
        mandatos.append(abierto)
    for n, m in enumerate(mandatos, 1):
        m["id"] = f"{ficha_id}-m{n}"
        m.setdefault("hasta", None)
        m.setdefault("fin", None)
        m["en_cargo"] = m["fin"] is None
        d, h = m["desde"], m["hasta"]
        m["dias_entre_fechas_rd"] = (date.fromisoformat(h) - date.fromisoformat(d)).days if d and h else None
        m["anios_entre_fechas_rd"] = round(m["dias_entre_fechas_rd"] / 365.25, 1) if m["dias_entre_fechas_rd"] is not None else None
    return mandatos


def _anios_cabecera(f):
    return sorted(int(a) for a in re.findall(r"\d{4}", f["cargo_magistrado"] or ""))


def _comprobar_anios(f, mandatos, avisos):
    """Los años de «Magistrado (…)» de la ficha deben coincidir con las fechas de los Reales Decretos."""
    if not f["cargo_magistrado"]:
        avisos.append(f"ficha {f['ficha']}: sin cabecera con los años del cargo; solo se usan los Reales Decretos")
        return
    if any(not m["desde"] or (not m["en_cargo"] and not m["hasta"]) for m in mandatos):
        avisos.append(f"ficha {f['ficha']}: algún mandato sin fecha completa; años de la cabecera no comprobables")
        return
    derivados = sorted(int(x[:4]) for m in mandatos for x in (m["desde"], m["hasta"]) if x)
    if derivados != _anios_cabecera(f):
        avisos.append(f"ficha {f['ficha']}: años de la cabecera {_anios_cabecera(f)} y de los Reales Decretos {derivados} no coinciden")


def construir(fichas, carpeta=CARPETA_CRUDO, red=True, pausa=descargar.PAUSA_SEGUNDOS, avisos_previos=()):
    """Fichas (id -> html) -> (agregado, detalle). `avisos_previos`: avisos de la descarga, que pasan al detalle."""
    detalle_fichas, no_parseadas, eventos_todos, avisos = [], [], [], list(avisos_previos)
    for ficha_id in sorted(fichas):
        f = parsear_ficha(ficha_id, fichas[ficha_id])
        motivo = motivo_no_parseada(f)
        if motivo:
            no_parseadas.append({"ficha": ficha_id, "url": f["url"], "motivo": motivo[0], "explicacion": motivo[1]})
            continue
        eventos = [i for i in f["items"] if i["tipo"] != "correccion_errores"]
        for e in eventos:
            e.update({"ficha": ficha_id, "url_ficha": f["url"], "organo_proponente": None, "fuente_organo": None})
        resolver_decretos(eventos, carpeta, red, pausa)
        avisos += [f"ficha {ficha_id}: Real Decreto {e['numero']}: {e['aviso']}" for e in eventos if e.get("aviso")]
        mag = [e for e in eventos if e["cargo"] == "magistrado" and e["tipo"] in ("nombramiento", "cese", "fallecimiento", "renuncia")]
        # respaldo: la cabecera, solo si la ficha tiene un único nombramiento de Magistrado (si no, no se sabe de cuál habla)
        nombr = [e for e in mag if e["tipo"] == "nombramiento"]
        if len(nombr) == 1 and f["organo_cabecera"] and not nombr[0]["organo_proponente"]:
            nombr[0].update({"organo_proponente": f["organo_cabecera"], "fuente_organo": "ficha"})
        resueltos = [e for e in mag if e["fuente_organo"] == "rd_boe"]
        if f["organo_cabecera"] and resueltos and resueltos[-1]["organo_proponente"] != f["organo_cabecera"]:
            avisos.append(f"ficha {ficha_id}: la cabecera dice {f['organo_cabecera']} y el Real Decreto {resueltos[-1]['numero']} "
                          f"dice {resueltos[-1]['organo_proponente']}; se usa el del Real Decreto")
        if f["organo_cabecera"] is None:
            avisos.append(f"ficha {ficha_id}: la cabecera no trae «A propuesta del…»")
        mandatos = _mandatos(ficha_id, mag, avisos)
        for e in eventos:
            doc = e.pop("url_tc")
            if CONSERVAR_URL_DOCUMENTO_TC:
                e["url_documento_tc"] = doc
        _comprobar_anios(f, mandatos, avisos)
        for e in eventos:
            if e["cargo"] in ("presidente", "vicepresidente"):
                e["fuera_de_recuento"] = "Presidente/Vicepresidente: cargo dentro del Tribunal, no entrada ni salida"
        detalle_fichas.append({"ficha": ficha_id, "url": f["url"], "cargos_ficha": f["cargos"], "organo_cabecera": f["organo_cabecera"],
                               "mandatos": mandatos, "eventos": eventos})
        eventos_todos += eventos
    agregado = _agregar(detalle_fichas, eventos_todos, no_parseadas, avisos)
    detalle = {"nota": agregado["nota"], "fichas": detalle_fichas, "no_parseadas": no_parseadas, "avisos": avisos}
    return agregado, detalle


def _por_organo(eventos):
    cuenta = {}
    for e in eventos:
        o = ORGANO_CORTO.get(e["organo_proponente"], e["organo_proponente"]) or "pendiente"
        cuenta[o] = cuenta.get(o, 0) + 1
    return dict(sorted(cuenta.items()))


def _agregar(fichas, eventos, no_parseadas, avisos):
    magistrados = [e for e in eventos if e["cargo"] == "magistrado" and e["tipo"] in ("nombramiento", "cese") and e["fecha"] and e["fecha"] >= DESDE]
    fechas = sorted({e["fecha"] for e in magistrados})
    renovaciones = []
    for fecha in fechas:
        entran = [e for e in magistrados if e["fecha"] == fecha and e["tipo"] == "nombramiento"]
        salen = [e for e in magistrados if e["fecha"] == fecha and e["tipo"] == "cese"]
        tipo = "renovacion" if len(entran) >= 2 else "nombramiento_individual" if entran else "cese_sin_nombramiento"
        reelegidos = sorted({e["ficha"] for e in entran} & {e["ficha"] for e in salen})

        def lado(es):
            return {"n": len(es), "por_organo": _por_organo(es), "fichas": [e["ficha"] for e in es],
                    "decretos": [{"ficha": e["ficha"], "numero": e["numero"], "boe_id": e.get("boe_id"), "url": e.get("url_boe") or e["url_ficha"],
                                  "organo_fuente": e["fuente_organo"], "causa": e.get("causa")} for e in es]}
        renovaciones.append({"fecha": fecha, "tipo": tipo, "entran": lado(entran), "salen": lado(salen),
                             "reelegidos_mismo_dia": reelegidos, "entran_nuevos": len(entran) - len(reelegidos)})
    en_cargo = [m for f in fichas for m in f["mandatos"] if m["en_cargo"] and m["desde"]]
    vigentes = [e for f in fichas for e in f["eventos"] if e["id"] in {m["evento_desde"] for m in f["mandatos"] if m["en_cargo"]}]
    sin_rd = [{"ficha": e["ficha"], "tipo": e["tipo"], "fecha": e["fecha"], "url": e["url_ficha"]}
              for e in eventos if e["tipo"] in ("fallecimiento", "renuncia")
              and ((e["fecha"] or "") >= DESDE or (not e["fecha"] and any(x["fecha"] and x["fecha"] >= DESDE for x in eventos if x["ficha"] == e["ficha"])))]
    grupos = {}
    for n in no_parseadas:
        grupos.setdefault(n["motivo"], []).append(n["ficha"])
    return {
        "nota": "Histórico agregado de renovaciones del Tribunal Constitucional desde 2010. Sin nombres: ficha = ListItemId de la "
                "web del Tribunal. Fechas de Real Decreto; duración de fecha de RD a fecha de RD (no es el tiempo exacto en el cargo).",
        "fuentes": {"fichas": "https://www.tribunalconstitucional.es/es/tribunal/Composicion-Organizacion/composicion/paginas/magistrados-detalle.aspx?ListItemId=N",
                    "decretos": "https://www.boe.es (xml.php?id=BOE-A-… y sumarios de la API de datos abiertos)"},
        "criterio": {"renovacion": "fecha con dos o más nombramientos de Magistrado", "nombramiento_individual": "un solo nombramiento ese día",
                     "cese_sin_nombramiento": "solo ceses ese día", "organo": "del texto del Real Decreto; la cabecera de la ficha, solo de respaldo",
                     "vacantes": REGLA_VACANTES,
                     "salen": "`salen` solo cuenta ceses por Real Decreto (no fallecimientos ni renuncias sin él); que entren más de "
                              "los que salen en una fecha no significa nada por sí mismo; no se afirma qué vacante cubre cada entrada "
                              "(LOTC, art. 16.5)"},
        "renovaciones": renovaciones,
        "salidas_sin_real_decreto": sin_rd,
        "en_cargo": {"n": len(en_cargo), "por_organo": _por_organo(vigentes), "fichas": sorted(f["ficha"] for f in fichas if any(m["en_cargo"] for m in f["mandatos"]))},
        "fichas_magistrado": len(fichas),
        "fichas_no_parseadas": {"n": len(no_parseadas), "por_motivo": dict(sorted(grupos.items()))},
        "avisos": len(avisos),
    }


def procesar(carpeta_datos=CARPETA_DATOS, carpeta_crudo=CARPETA_CRUDO, red=True, refrescar=False, hasta=None,
             pausa=descargar.PAUSA_SEGUNDOS):
    carpeta_crudo = Path(carpeta_crudo)
    avisos_descarga = []
    fichas = descargar_fichas(carpeta_crudo / "fichas", hasta, refrescar, red, pausa, avisos_descarga)
    agregado, detalle = construir(fichas, carpeta_crudo, red, pausa, avisos_descarga)
    carpeta_datos = Path(carpeta_datos)
    carpeta_datos.mkdir(parents=True, exist_ok=True)
    for nombre, datos in (("tc_renovaciones.json", agregado), ("tc_renovaciones_detalle.json", detalle)):
        (carpeta_datos / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return agregado, detalle


def main():
    p = argparse.ArgumentParser(description="Histórico agregado de renovaciones del Tribunal Constitucional (desde 2010).")
    p.add_argument("--sin-red", action="store_true", help="no descargar nada: solo lo ya guardado")
    p.add_argument("--refrescar", action="store_true", help="volver a pedir todas las fichas")
    p.add_argument("--hasta", type=int, help="última ficha a mirar (por defecto, sigue hasta varias vacías seguidas)")
    a = p.parse_args()
    agregado, detalle = procesar(red=not a.sin_red, refrescar=a.refrescar, hasta=a.hasta)
    print(f"Fichas de Magistrado: {agregado['fichas_magistrado']}; no parseadas: {agregado['fichas_no_parseadas']['n']} "
          f"{ {k: len(v) for k, v in agregado['fichas_no_parseadas']['por_motivo'].items()} }; avisos: {agregado['avisos']}")
    for r in agregado["renovaciones"]:
        print(f"  {r['fecha']} {r['tipo']:<24} entran {r['entran']['n']} {r['entran']['por_organo']}  salen {r['salen']['n']} {r['salen']['por_organo']}")
    print(f"  En cargo: {agregado['en_cargo']['n']} {agregado['en_cargo']['por_organo']}")


if __name__ == "__main__":
    main()
