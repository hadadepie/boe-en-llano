"""Paso 5: preparar los archivos que lee la web (carpeta web/datos/).

Uso:
    python -m boe.exportar

Junta datos/recuentos.json y datos/normas/*.json, agrupa las secciones como se
muestran en la web (la V suma V.A + V.B + V.C) y calcula la cabecera.

Para que la portada cargue poco, el resultado se parte en tres niveles:
- web/datos/indice.json: la lista ligera de ediciones (id, etiqueta, fechas,
  archivo, cuántas normas y días con datos) y las cifras de la legislatura.
  No crece con el detalle de cada semana: así la portada carga poco aunque
  haya años de ediciones.
- web/datos/semanas/<semana>.json: lo de una edición: su resumen, «La semana en
  datos», votaciones y seguimiento («edicion»), sus recuentos por día («dias») y
  sus normas, sin el antes y el después y solo con el primer párrafo del preámbulo.
- web/datos/normas/<id>.json: lo que se lee al abrir la ficha (preámbulo
  completo, «cambios» y «cambios_recibidos»; «capa1», la lectura por capas con citas literales, solo en las normas que la tienen). Las leyes con encargos aceptados (boe.encargos) llevan además
  «encargos», «desarrollos» (normas posteriores cuyo título dice desarrollarlas), «citas_preambulo» y
  «encargos_corte» (fecha de la norma más reciente de los datos). indice.json lleva en «encargos» su recuento.
- web/datos/buscar.json: una línea por norma (id, fecha, titular, tema, impacto)
  para el buscador; la web lo descarga solo cuando alguien busca.
- web/datos/etiquetas.json: leyenda código → texto de «De un vistazo» (las etiquetas de cada norma van en su semana, con códigos)
- web/datos/informe.json: las cifras del informe de la legislatura (boe.informe), que
  solo carga «La legislatura».
- web/datos/presupuestos.json: los Presupuestos Generales del Estado (boe.hacienda) para el
  Sankey de «El dinero público».
- web/datos/autonomicas.json: presupuestos y gasto de las comunidades autónomas (boe.autonomicas)
  para «El dinero público».
- web/datos/umbrales.json: los indicadores con umbral fijo (alerta/, libro de códigos), para umbrales.html:
  solo «por encima / por debajo del umbral», sin «alerta» ni estado general (decisión del 05/12/2026).
- web/datos/tc_renovaciones.json: el histórico agregado de renovaciones del Tribunal Constitucional desde 2010
  (boe.tc_renovaciones) para tribunales.html: solo fecha, tipo, quién propone y cuántos entran y salen; sin fichas ni nombres.
- web/datos/feed.xml: canal RSS con las últimas normas, para seguir la web sin entrar.
La carpeta web/datos/ es generada: no se versiona (está en .gitignore).
"""

import json
import re
import shutil
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

from boe import citadas, informe, relaciones
from boe import etiquetas as etiquetas_boe
from boe.clasificar import IMPACTOS, TEMAS
from boe.resumir import titular_corto, titulo_simplificado

CARPETA_DATOS = Path("datos")
CARPETA_WEB = Path("web/datos")
URL_WEB = "https://hadadepie.github.io/boe-en-llano/"  # la misma que en las etiquetas para compartir de web/*.html
MAX_RSS = 50

# Sección de la API -> sección que se muestra en la web.
SECCIONES_WEB = [
    ("I", "I. Disposiciones generales", ["1"]),
    ("II.A", "II.A Nombramientos y situaciones", ["2A"]),
    ("II.B", "II.B Oposiciones y concursos", ["2B"]),
    ("III", "III. Otras disposiciones", ["3"]),
    ("IV", "IV. Administración de Justicia", ["4"]),
    ("V", "V. Anuncios", ["5A", "5B", "5C"]),
    # Al final, para que las demás secciones conserven su color en la web (--s1…--s6).
    ("TC", "TC. Sentencias del Tribunal Constitucional", ["T"]),
]
_SECCION_DE_CODIGO = {c: web for web, _, codigos in SECCIONES_WEB for c in codigos}

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def miles(n):
    """1516 -> '1.516' (separador de miles español)."""
    return f"{n:,}".replace(",", ".")


def porcentaje(parte, total):
    """52, 1516 -> '3,4 %'."""
    if not total:
        return "0 %"
    return f"{100 * parte / total:.1f}".replace(".", ",") + " %"


def fecha_larga(iso, con_año=True):
    d = date.fromisoformat(iso)
    texto = f"{d.day} de {MESES[d.month - 1]}"
    return f"{texto} de {d.year}" if con_año else texto


def agrupar_recuento(recuento_api):
    """{'1': 27, '5A': 73, '5B': 62} -> {'I': 27, ..., 'V': 135} (con ceros)."""
    agrupado = {web: 0 for web, _, _ in SECCIONES_WEB}
    for codigo, cantidad in recuento_api.items():
        web = _SECCION_DE_CODIGO.get(codigo)
        if web is None:
            print(f"AVISO: sección desconocida {codigo!r}; no se muestra en el gráfico.")
            continue
        agrupado[web] += cantidad
    return agrupado


def frase_resumen(dias, normas):
    """Frase de cabecera calculada solo a partir de los datos."""
    if not dias:
        return "Todavía no hay días descargados."
    total = sum(sum(d["recuento"].values()) for d in dias)
    generales = sum(d["recuento"]["I"] for d in dias)
    directas = sum(1 for n in normas if n.get("impacto") == "Directo")

    primero, ultimo = dias[0]["fecha"], dias[-1]["fecha"]
    if primero == ultimo:
        cuando = f"El {fecha_larga(primero)}"
    elif primero[:7] == ultimo[:7]:
        cuando = f"Entre el {date.fromisoformat(primero).day} y el {fecha_larga(ultimo)}"
    else:
        cuando = f"Entre el {fecha_larga(primero, con_año=primero[:4] != ultimo[:4])} y el {fecha_larga(ultimo)}"

    frase = f"{cuando}, el BOE publicó {miles(total)} textos. Solo {miles(generales)} ({porcentaje(generales, total)}) "
    if generales == 1:  # semanas de agosto o sueltas
        frase += "es una norma general"
        return frase + (" y cambia algo para mucha gente." if directas else
                        " y no cambia algo para mucha gente de forma directa.")
    frase += "son normas generales"
    if directas == 0:
        return frase + " y ninguna cambia algo para mucha gente de forma directa."
    if directas == 1:
        return frase + " y 1 cambia algo para mucha gente."
    return frase + f" y {miles(directas)} cambian algo para mucha gente."


# ---------- Relevancia (para elegir titulares) ----------
# Reglas sencillas y explicables. Pesa sobre todo a quién afecta; después, que
# sea estatal (llega a más gente que una autonómica), el rango de la norma y que
# el titular se entienda (corto y sin referencias tipo "Ley 1/2005").
PESO_IMPACTO = {"Directo": 100, "Colectivos": 50, "Técnico": 0, "Subvención": 0}
PESO_RANGO = {"Ley Orgánica": 12, "Ley": 10, "Real Decreto-ley": 9, "Decreto-ley": 8,
              "Real Decreto Legislativo": 7, "Real Decreto": 6, "Orden": 4, "Resolución": 2}
PESO_ESTATAL = 10
PESO_TITULAR_CLARO = 6
MAX_TITULAR_CLARO = 90


def titular_claro(titular):
    """Corto, sin referencias a otras normas ("1/2005") y sin empezar por "Se modifica"."""
    t = (titular or "").strip()
    return (len(t) <= MAX_TITULAR_CLARO
            and not re.search(r"\d+/\d{4}", t)
            and not re.match(r"(se modifica|modificación|corrección)", t, re.IGNORECASE))


def relevancia(n):
    puntos = PESO_IMPACTO.get(n.get("impacto"), 0) + PESO_RANGO.get(n.get("rango"), 0)
    if n.get("ambito") == "Estatal":
        puntos += PESO_ESTATAL
    if titular_claro((n.get("ficha") or {}).get("titulo_llano")):
        puntos += PESO_TITULAR_CLARO
    if (n.get("ficha") or {}).get("estado") == "ok":
        puntos += 1
    return puntos


# ---------- Semanas (ediciones) ----------

def semana_de(iso):
    """'2026-11-20' -> '2026-S47' (semana ISO: de lunes a domingo)."""
    año, semana, _ = date.fromisoformat(iso).isocalendar()
    return f"{año}-S{semana:02d}"


def etiqueta_semana(fechas):
    """Rango de días con BOE de la semana: 'Semana del 16 al 21 de noviembre de 2026'."""
    primero, ultimo = min(fechas), max(fechas)
    if primero == ultimo:
        return f"Edición del {fecha_larga(primero)}"
    if primero[:7] == ultimo[:7]:
        return f"Semana del {date.fromisoformat(primero).day} al {fecha_larga(ultimo)}"
    return f"Semana del {fecha_larga(primero, con_año=primero[:4] != ultimo[:4])} al {fecha_larga(ultimo)}"


def resumen(dias, normas):
    total = sum(sum(d["recuento"].values()) for d in dias)
    generales = sum(d["recuento"]["I"] for d in dias)
    return {
        "frase": frase_resumen(dias, normas),
        "total_publicaciones": total,
        "normas_generales": generales,
        "porcentaje_normas": porcentaje(generales, total),
        "impacto_directo": sum(1 for n in normas if n["impacto"] == "Directo"),
        "fichas_verificadas": sum(1 for n in normas if (n["ficha"] or {}).get("estado") == "ok"),
    }


# ---------- Piezas automáticas ("La semana en datos") ----------
# Datos que se sacan del tipo de norma, del ámbito y del título oficial: no
# hay interpretación ni IA. Cada pieza guarda los identificadores de sus normas
# para poder verlas en la lista.

def _plural(n, singular, plural):
    return singular if n == 1 else plural


def piezas_semana(normas):
    piezas = []

    def anadir(seleccion, texto):
        if seleccion:
            piezas.append({"cifra": len(seleccion), "texto": texto, "ids": [n["id"] for n in seleccion]})

    rdl = [n for n in normas if n.get("rango") == "Real Decreto-ley"]
    anadir(rdl, _plural(len(rdl), "real decreto-ley aprobado por el Gobierno",
                        "reales decretos-ley aprobados por el Gobierno"))

    leyes_estado = [n for n in normas if n.get("rango") in ("Ley", "Ley Orgánica") and n.get("ambito") == "Estatal"]
    anadir(leyes_estado, _plural(len(leyes_estado), "ley aprobada por las Cortes", "leyes aprobadas por las Cortes"))

    leyes_ccaa = [n for n in normas if n.get("rango") in ("Ley", "Ley Orgánica") and n.get("ambito") != "Estatal"]
    if leyes_ccaa:
        por_ccaa = {}
        for n in leyes_ccaa:
            por_ccaa[n["ambito"]] = por_ccaa.get(n["ambito"], 0) + 1
        detalle = ", ".join(f"{c} ({k})" for c, k in sorted(por_ccaa.items(), key=lambda x: (-x[1], x[0])))
        anadir(leyes_ccaa, f"{_plural(len(leyes_ccaa), 'ley autonómica', 'leyes autonómicas')}: {detalle}")

    titulo = lambda n: (n.get("titulo") or "").lower()
    convalidados = [n for n in normas if "acuerdo de convalidación" in titulo(n)]
    anadir(convalidados, _plural(len(convalidados), "real decreto-ley convalidado por el Congreso",
                                 "reales decretos-ley convalidados por el Congreso"))

    derogados = [n for n in normas if "acuerdo de derogación" in titulo(n)]
    anadir(derogados, _plural(len(derogados), "real decreto-ley rechazado (derogado) por el Congreso",
                              "reales decretos-ley rechazados (derogados) por el Congreso"))

    subvenciones = [n for n in normas if "concesión directa" in titulo(n)]
    anadir(subvenciones, _plural(len(subvenciones), "subvención o préstamo directo a entidades concretas",
                                 "subvenciones o préstamos directos a entidades concretas"))

    correcciones = [n for n in normas if n.get("rango") == "Corrección (errores o erratas)"]
    anadir(correcciones, _plural(len(correcciones), "corrección de errores", "correcciones de errores"))
    return piezas


def pieza_votaciones(votaciones, normas_semana):
    if not votaciones:
        return None
    resultados = [v["convalidacion"]["resultado"] for v in votaciones]
    partes = []
    if resultados.count("convalidado"):
        partes.append(f"{resultados.count('convalidado')} {_plural(resultados.count('convalidado'), 'convalidado', 'convalidados')}")
    if resultados.count("derogado"):
        partes.append(f"{resultados.count('derogado')} {_plural(resultados.count('derogado'), 'derogado', 'derogados')}")
    ids_semana = {n["id"] for n in normas_semana}
    return {"cifra": len(votaciones),
            "texto": f"{_plural(len(votaciones), 'real decreto-ley votado', 'reales decretos-ley votados')} "
                     f"en el Pleno del Congreso ({' y '.join(partes)})",
            "ids": sorted({i for v in votaciones for i in v["ids"] if i in ids_semana}),
            # Los votados de otras semanas: la portada enlaza a su ficha (la semana se deduce del id).
            "otras": [{"id": v["ids"][0], "rdl": v["rdl"], "titulo": v["titulo"], "resultado": v["convalidacion"]["resultado"]}
                      for v in votaciones if v["ids"] and v["ids"][0] not in ids_semana],
            "votaciones": True}


def ediciones(dias, normas, hoy=None, convalidaciones=None):
    """Una edición por semana, de la más reciente a la más antigua."""
    hoy = hoy or date.today()
    # El domingo no hay BOE: ese día la semana ya está completa.
    semana_actual = None if hoy.isoweekday() == 7 else semana_de(hoy.isoformat())
    resultado = []
    for clave in sorted({semana_de(d["fecha"]) for d in dias}, reverse=True):
        dias_semana = [d for d in dias if semana_de(d["fecha"]) == clave]
        normas_semana = [n for n in normas if n["semana"] == clave]
        resultado.append({
            "id": clave,
            "etiqueta": etiqueta_semana([d["fecha"] for d in dias_semana]),
            "desde": dias_semana[0]["fecha"],
            "hasta": dias_semana[-1]["fecha"],
            "en_curso": clave == semana_actual,
            "resumen": resumen(dias_semana, normas_semana),
            "piezas": piezas_semana(normas_semana),
            "votaciones": votaciones_semana(convalidaciones or {}, normas, dias_semana[0]["fecha"], dias_semana[-1]["fecha"]),
        })
        pieza = pieza_votaciones(resultado[-1]["votaciones"], normas_semana)
        if pieza:
            resultado[-1]["piezas"].insert(0, pieza)
    return resultado


# ---------- Seguimiento: qué pasa esta semana con normas de semanas anteriores ----------
# Quien lee cada semana ve las normas cuando se publican, no lo que les pasa después.
# Cada edición recoge los hechos con fecha en esa semana sobre normas publicadas antes
# (en semanas anteriores o días antes en la misma semana):
# votaciones del Pleno y acuerdos de la Diputación Permanente sobre reales decretos-ley
# (boe.legislatura) y cambios que registra la legislación consolidada (vida de la norma).

# Relaciones de «vida de la norma» que cuentan como novedad (no las correcciones de erratas), por su código
# del catálogo del BOE (boe.relaciones).
# Las variantes de la derogación (211-217), la anulación y la suspensión pueden ser solo de una parte.
ETIQUETAS_SEGUIMIENTO = {**{c: "Derogación (total o parcial)" for c in relaciones.DEROGACIONES}, "210": "Derogada",
                         relaciones.SE_ANULA: "Anulación (total o parcial)", relaciones.SE_DEJA_SIN_EFECTO: "Sin efecto",
                         relaciones.SE_SUSPENDE: "Suspensión (total o parcial)", "270": "Modificada"}
# De los «Se declara», solo la nulidad y la inconstitucionalidad.
ETIQUETAS_DECLARA = {"nulidad": "Nulidad (total o parcial)", "inconstitucionalidad": "Inconstitucionalidad"}
# Lo que ya cuentan las votaciones de los decretos-ley (se omite para no repetirlo).
def _es_acuerdo_del_congreso(h):
    """«Se publica acuerdo de convalidación…» o «Se deroga por Resolución…» (del Congreso)."""
    return ("acuerdo de convalidaci" in (h.get("relacion") or "").lower()
            or (h.get("texto") or "").lower().startswith("por resolución"))


def seguimiento_semanas(normas, legislatura):
    """{semana: [hecho, …]} con lo ocurrido en cada semana a normas publicadas antes (aunque sea esa misma semana)."""
    propias = {n["id"]: n for n in normas}
    rdl_con_votacion = {}  # número -> resultado
    por_semana = {}

    def anadir(fecha, publicada, hecho):
        if fecha and publicada and fecha > publicada:
            por_semana.setdefault(semana_de(fecha), []).append({"fecha": fecha, "publicada": publicada, **hecho})

    for x in (legislatura or {}).get("decretos_ley") or []:
        if x.get("resultado") not in ("convalidado", "derogado") or not x.get("fecha_publicacion"):
            continue
        rdl_con_votacion[x["rdl"]] = x["resultado"]
        verbo = "convalidó" if x["resultado"] == "convalidado" else "derogó"
        if x.get("organo") == "Pleno":
            fecha = x.get("fecha")
            texto = (f"El Congreso {verbo} el Real Decreto-ley {x['rdl']}, según el acuerdo publicado en el BOE "
                     f"(los datos abiertos del Congreso registran {x['afavor']} sí y {x['enContra']} no)." if x.get("discrepancia")
                     else f"El Congreso {verbo} el Real Decreto-ley {x['rdl']}: {x['afavor']} sí, {x['enContra']} no"
                     + (" (empate)." if x.get("empate") else "."))
        else:
            fecha = x.get("publicado_boe")
            texto = f"La Diputación Permanente del Congreso {verbo} el Real Decreto-ley {x['rdl']} (acuerdo publicado en el BOE)."
        anadir(fecha, x["fecha_publicacion"], {
            "tipo": x["resultado"], "etiqueta": "Convalidado" if x["resultado"] == "convalidado" else "Derogado",
            "texto": texto, "id": x.get("id_boe"), "titular": x.get("titular") or f"Real Decreto-ley {x['rdl']}",
            "en_web": x.get("id_boe") in propias})

    for n in normas:
        votacion = rdl_con_votacion.get(n.get("numero_oficial")) if n.get("rango") == "Real Decreto-ley" else None
        declaradas = set()  # (sentencia, etiqueta): una sentencia con dos entradas cuenta una vez
        for h in (n.get("vida") or {}).get("despues") or []:
            codigo = relaciones.codigo_de(h)
            etiqueta = ETIQUETAS_SEGUIMIENTO.get(codigo)
            if codigo == relaciones.SE_DECLARA:
                etiqueta = ETIQUETAS_DECLARA.get(relaciones.declaracion(h.get("texto")))
                if etiqueta and h.get("id"):
                    if (h["id"], etiqueta) in declaradas:
                        continue
                    declaradas.add((h["id"], etiqueta))
            if not etiqueta or (votacion and _es_acuerdo_del_congreso(h)):
                continue
            # Lo que el BOE deja «sin efecto» al derogarse un decreto-ley ya lo cuenta la derogación.
            if votacion == "derogado" and codigo == relaciones.SE_DEJA_SIN_EFECTO:
                continue
            anadir(h.get("fecha"), n["fecha"], {
                "tipo": "cambio", "etiqueta": etiqueta, "texto": f"{h['relacion']} {h.get('texto') or ''}".strip() + ".",
                "id": n["id"], "titular": n.get("titular") or n["titulo"], "en_web": True, "por": h.get("id")})

    for hechos in por_semana.values():
        hechos.sort(key=lambda h: (h["fecha"], h["titular"]), reverse=True)
    return por_semana


# ---------- Votaciones del Congreso (convalidación de reales decretos-ley) ----------

NOMBRE_CORTO_GRUPO = {
    "GP": "PP", "GS": "PSOE", "GVOX": "Vox", "GSUMAR": "Sumar", "GMx": "Mixto",
    "GJxCAT": "Junts", "GR": "ERC", "GEH Bildu": "EH Bildu", "GV (EAJ-PNV)": "PNV",
}
_RE_RDL_TITULO = re.compile(r"Real Decreto-ley (\d+/\d{4})")


# De cada real decreto-ley de la legislatura, lo que necesita la web (boe.decretos_ley).
CAMPOS_DECRETO = ("id_boe", "tema", "normas_modificadas", "fecha_publicacion")


def leer_legislatura(carpeta_datos):
    """Cifras de convalidación de la legislatura (boe.legislatura) con el tema y el tamaño
    de cada decreto-ley (boe.decretos_ley), si existen."""
    archivo = Path(carpeta_datos) / "congreso" / "legislatura_xv.json"
    if not archivo.exists():
        return None
    legislatura = json.loads(archivo.read_text(encoding="utf-8"))
    extra = Path(carpeta_datos) / "congreso" / "decretos_ley_xv.json"
    if extra.exists():
        decretos = json.loads(extra.read_text(encoding="utf-8")).get("decretos") or {}
        for x in legislatura["decretos_ley"]:
            d = decretos.get(x["rdl"]) or {}
            if d.get("encontrado"):
                x.update({k: d.get(k) for k in CAMPOS_DECRETO})
                x["titular"] = titular_corto(titulo_simplificado(d["titulo"]))
    return legislatura


def leer_convalidaciones(carpeta_datos):
    archivo = Path(carpeta_datos) / "congreso" / "convalidaciones.json"
    return json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else {}


def leer_senado(carpeta_datos):
    """Iniciativas que el Senado recibió del Congreso (boe.senado), o [] si no se han descargado."""
    archivo = Path(carpeta_datos) / "senado.json"
    return json.loads(archivo.read_text(encoding="utf-8"))["iniciativas"] if archivo.exists() else []


def enlazar_senado(normas, iniciativas):
    """Pone en cada ley lo que hizo con ella el Senado (por su id del BOE)."""
    por_id = {n["id"]: n for n in normas}
    for i in iniciativas:
        for id_boe in i.get("boe") or []:
            if id_boe in por_id:
                p = i.get("presentadas") or {}
                por_id[id_boe]["senado"] = {
                    "expediente": i["expediente"], "resultado": i["resultado"], "congreso": i.get("congreso"),
                    "enmiendas_presentadas": p.get("enmiendas"), "vetos_presentados": p.get("vetos"), "url": i.get("url")}


def leer_votaciones_leyes(carpeta_datos):
    """Votación final de cada ley en el Congreso (boe.votaciones_leyes), o []."""
    archivo = Path(carpeta_datos) / "congreso" / "votaciones_leyes.json"
    return json.loads(archivo.read_text(encoding="utf-8"))["leyes"] if archivo.exists() else []


def _votacion_ley_web(v):
    if not v:
        return None
    web = {"fecha": v["fecha"], "etapa": v["etapa"], "totales": v["totales"], "fuente": v.get("fuente"),
           "telematicos": v.get("telematicos"), "solo_totales": v.get("solo_totales", False)}
    if v.get("por_grupo"):
        web["grupos"] = grupos_para_web(v)
    return web


def enlazar_votaciones_leyes(normas, leyes):
    """Pone en cada ley su votación final en el Congreso y la del paso por el Senado (por su id del BOE)."""
    por_id = {n["id"]: n for n in normas}
    for x in leyes:
        for id_boe in x.get("boe") or []:
            if id_boe in por_id:
                por_id[id_boe]["votacion_ley"] = {"congreso": x["congreso"], "tramitacion": x.get("tramitacion"),
                                                  "reforma_constitucional": x.get("reforma_constitucional", False),
                                                  "final": _votacion_ley_web(x.get("final")),
                                                  "tras_senado": _votacion_ley_web(x.get("tras_senado")),
                                                  "votaciones_enmiendas_senado": x.get("votaciones_enmiendas_senado", 0)}


def leer_sentencias_tc(carpeta_datos):
    """Sentencias y autos del Tribunal Constitucional sobre normas (boe.sentencias_tc), o []."""
    archivo = Path(carpeta_datos) / "sentencias_tc.json"
    return json.loads(archivo.read_text(encoding="utf-8"))["sentencias"] if archivo.exists() else []


def leer_importes_creditos(carpeta_datos):
    """{(id, párrafo): {importe, destinos, como}} de los créditos con cifra segura (boe.importes_creditos), o {}."""
    archivo = Path(carpeta_datos) / "presupuestos" / "creditos.json"
    if not archivo.exists():
        return {}
    return {(c["id"], c["parrafo"]): {"importe": c["importe"], "destinos": c.get("destinos") or [], "como": c.get("como")}
            for c in json.loads(archivo.read_text(encoding="utf-8"))["creditos"] if c.get("cifra_segura")}


def enlazar_importes_creditos(normas, importes):
    """Añade a cada párrafo de `creditos` su importe y a dónde va, solo si la cifra es segura: sin sumar nada."""
    for n in normas:
        for c in n.get("creditos") or []:
            dato = importes.get((n["id"], c.get("parrafo")))
            if dato:
                c.update(dato)


def leer_autonomicas(carpeta_datos):
    """Presupuestos y gasto de las comunidades autónomas (boe.autonomicas), o None."""
    archivo = Path(carpeta_datos) / "hacienda" / "autonomicas.json"
    if not archivo.exists():
        return None
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    # Como en presupuestos.json: sin las URL de los portales (la página enlaza a ellos desde su HTML).
    fuente = datos.get("fuente") or {}
    datos["fuente"] = {k: fuente[k] for k in ("organismo", "publicacion") if k in fuente}
    return datos


def leer_umbrales(carpeta_datos):
    """Lo que necesita umbrales.html de datos/alerta/alerta.json (python -m alerta.indicadores), o None.

    Cada indicador lleva `encima` (true si su estado es «rojo»): la web no usa «rojo», «alerta» ni «vigilancia».
    """
    archivo = Path(carpeta_datos) / "alerta" / "alerta.json"
    if not archivo.exists():
        return None
    a = json.loads(archivo.read_text(encoding="utf-8"))
    por = {i["id"]: i for i in a["indicadores"]}
    d, o, r = por["decretos"], por["organos"], por["reglas"]
    def votacion(v):
        return {k: v[k] for k in ("a_favor", "en_contra", "abstenciones", "fuente")} if v else None
    return {
        "version": a["version"], "calculado": a["calculado"],
        "decretos": {"encima": d["estado"] == "rojo", "umbral": d["umbral_valor"],
                     "serie": [{k: f[k] for k in ("anio", "n", "faltan")} for f in d["serie"]]},
        "organos": {"encima": o["estado"] == "rojo",
                    "filas": [{k: f.get(k) for k in ("organo", "serie", "fin_mandato", "renovado", "dias_retraso",
                                                     "pendiente", "ids")} for f in o["filas"]]},
        "reglas": {"encima": r["estado"] == "rojo",
                   "filas": [{**{k: f.get(k) for k in ("norma", "id", "vigor", "elecciones", "dias_antes", "cerca")},
                              "votacion": votacion(f.get("votacion"))} for f in r["filas"]]},
    }


def leer_tc_renovaciones(carpeta_datos):
    """Histórico de renovaciones del Tribunal Constitucional para tribunales.html (datos/tc_renovaciones.json), o None.

    Solo lo que pinta la web: fecha del Real Decreto, tipo, cuántos entran (y por qué órgano) y cuántos salen.
    Sin fichas, enlaces ni nombres.
    """
    archivo = Path(carpeta_datos) / "tc_renovaciones.json"
    if not archivo.exists():
        return None
    a = json.loads(archivo.read_text(encoding="utf-8"))
    return {"renovaciones": [
        {"fecha": r["fecha"], "tipo": r["tipo"],
         "entran": {"n": r["entran"]["n"], "por_organo": r["entran"]["por_organo"]}, "salen": {"n": r["salen"]["n"]}}
        for r in a["renovaciones"]]}


def leer_renovaciones_instituciones(carpeta_datos):
    """Renovaciones de CGPJ, Fiscal General, Tribunal de Cuentas y Defensor del Pueblo (datos/renovaciones_instituciones.json), o None."""
    archivo = Path(carpeta_datos) / "renovaciones_instituciones.json"
    if not archivo.exists():
        return None
    return json.loads(archivo.read_text(encoding="utf-8"))


def leer_presupuestos(carpeta_datos):
    """Presupuestos Generales del Estado para el Sankey (boe.hacienda), o None."""
    archivo = Path(carpeta_datos) / "hacienda" / "presupuestos.json"
    if not archivo.exists():
        return None
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    # Sin las URL de los Excel (la web no las usa y sus datos solo enlazan a fuentes del BOE y las Cortes).
    fuente = datos.get("fuente") or {}
    datos["fuente"] = {k: fuente[k] for k in ("organismo", "publicacion", "licencia") if k in fuente}
    return datos


def enlazar_sentencias_tc(normas, sentencias):
    """En cada norma juzgada, lo que decidió el Constitucional; en cada admisión a trámite, qué la resolvió."""
    por_id = {n["id"]: n for n in normas}
    for s in sentencias:
        base = {"id": s["id"], "rango": s["rango"], "numero": s["numero"], "fecha": s["fecha"], "tipo": s["tipo"], "asunto": s["asunto"]}
        for j in s["normas"]:
            if j["id"] in por_id:
                por_id[j["id"]].setdefault("sentencias_tc", []).append({**base, "resultado": j["resultado"], "texto": j["texto"]})
        for a in s["admisiones"]:
            if a in por_id and s["rango"] == "Sentencia":
                por_id[a]["resuelto_por"] = {**base, "resultados": sorted({j["resultado"] for j in s["normas"]})}
    # En «qué ha pasado después» (legislación consolidada) las sentencias salen sin fecha: se la ponemos.
    fecha_de = {s["id"]: s["fecha"] for s in sentencias}
    for n in normas:
        despues = (n.get("vida") or {}).get("despues") or []
        if any(h.get("id") in fecha_de and not h.get("fecha") for h in despues):
            for h in despues:
                if h.get("id") in fecha_de and not h.get("fecha"):
                    h["fecha"] = fecha_de[h["id"]]
            despues.sort(key=lambda h: (h.get("fecha") or "9999", h["relacion"]))


def corregir_con_legislatura(convalidaciones, legislatura):
    """Si boe.legislatura detectó que el BOE publicó otro resultado (discrepancia), la votación
    con detalle por grupos toma ese resultado y lleva la explicación."""
    discrepancias = {x["rdl"]: x for x in (legislatura or {}).get("decretos_ley") or [] if x.get("discrepancia")}
    for r in convalidaciones.values():
        x = discrepancias.get(r.get("rdl"))
        if x and r.get("convalidacion"):
            r["estado"] = r["convalidacion"]["resultado"] = x["resultado"]
            r["discrepancia"] = x["discrepancia"]
    return convalidaciones


def listas_divididas(por_lista):
    """¿Las listas electorales de un grupo votaron mayoritariamente distinto?

    Así el desglose aparece en grupos como el Mixto (BNG sí, UPN no) y no en
    grupos cuyas listas son marcas territoriales que votan igual (PSC y PSOE).
    """
    if not por_lista or len(por_lista) < 2:
        return False
    mayoritario = {lista: max(votos, key=votos.get) for lista, votos in por_lista.items() if votos}
    return len(set(mayoritario.values())) > 1


def grupos_para_web(v):
    """Voto por grupo de una votación (boe.congreso.resumir_votacion), con el desglose por lista
    solo cuando las listas de un grupo votaron distinto. Siempre agregado, sin nombres."""
    return [{"codigo": g, "nombre": NOMBRE_CORTO_GRUPO.get(g, v["nombres_grupo"].get(g, g)),
             "nombre_completo": v["nombres_grupo"].get(g, g), "votos": votos,
             "por_lista": v["por_lista"].get(g) if listas_divididas(v["por_lista"].get(g)) else None}
            for g, votos in v["por_grupo"].items()]


def votacion_para_web(registro):
    """Lo que la web necesita de una convalidación (siempre agregado, sin nombres)."""
    web = {"rdl": registro.get("rdl"), "estado": registro.get("estado"), "nota": registro.get("nota")}
    if registro.get("discrepancia"):
        web["discrepancia"] = registro["discrepancia"]
    v = registro.get("convalidacion")
    if v:
        web["convalidacion"] = {
            "fecha": v["fecha"], "resultado": v["resultado"], "totales": v["totales"],
            "telematicos": v["telematicos"], "fuente_pdf": v.get("fuente_pdf"), "fuente": v.get("fuente"),
            "solo_totales": v.get("solo_totales", False), "nota": v.get("nota"),
            "grupos": grupos_para_web(v),
        }
    t = registro.get("tramitacion")
    if t:
        web["tramitacion"] = {"resultado": t["resultado"], "totales": t["totales"], "fecha": t["fecha"]}
    return web


def acuerdo_diputacion_permanente(x):
    """Lo que se sabe de un decreto-ley convalidado o derogado por la Diputación Permanente
    (boe.legislatura, por la resolución publicada en el BOE): resultado, sin cifras."""
    verbo = "convalidó" if x["resultado"] == "convalidado" else "derogó"
    publicado = f", publicado en el BOE el {fecha_larga(x['publicado_boe'])}" if x.get("publicado_boe") else ""
    return {"rdl": x["rdl"], "estado": x["resultado"], "organo": "Diputación Permanente",
            "nota": f"Lo {verbo} la Diputación Permanente del Congreso, con las Cortes disueltas (acuerdo{publicado}). "
                    "Sus votaciones no están en los datos abiertos: no hay cifras ni voto por grupos."}


def enlazar_votaciones(normas, convalidaciones, legislatura=None):
    """Añade 'congreso' a cada real decreto-ley y a las resoluciones que publican su convalidación.

    Las votaciones del Pleno salen de boe.congreso; lo que acordó la Diputación Permanente,
    que no está en los datos abiertos de votaciones, de boe.legislatura."""
    por_rdl = {r["rdl"]: votacion_para_web(r) for r in convalidaciones.values() if r.get("rdl")}
    for x in (legislatura or {}).get("decretos_ley") or []:
        resuelto = (por_rdl.get(x["rdl"]) or {}).get("estado") in ("convalidado", "derogado")
        if not resuelto and x.get("organo") == "Diputación Permanente" and x.get("resultado") in ("convalidado", "derogado"):
            por_rdl[x["rdl"]] = acuerdo_diputacion_permanente(x)
    for n in normas:
        if n.get("rango") == "Real Decreto-ley":
            rdl = n.get("numero_oficial") or (_RE_RDL_TITULO.search(n["titulo"]) or [None, None])[1]
        elif re.search(r"acuerdo de (convalidación|derogación)", n["titulo"], re.IGNORECASE):
            m = _RE_RDL_TITULO.search(n["titulo"])
            rdl = m.group(1) if m else None
        else:
            continue
        if rdl in por_rdl:
            n["congreso"] = por_rdl[rdl]


# ---------- ¿Quién decidió? ¿Se votó? ----------
# Separa lo que se vota en un parlamento de lo que decide el Gobierno, un tribunal o otra
# administración. Solo se afirma lo que se sabe por el tipo de norma y los datos del Congreso.
DECISIONES = ["votada", "pendiente", "gobierno", "autonomica", "tribunal", "otra"]
_RANGOS_GOBIERNO = {"Real Decreto", "Decreto", "Orden", "Resolución", "Circular", "Instrucción"}


def decision_de(n):
    """Clave de DECISIONES de una norma ya enlazada con las votaciones del Congreso.

    votada: ley estatal (Cortes) o real decreto-ley con votación de convalidación registrada
            (también las resoluciones que publican esa votación).
    pendiente: real decreto-ley sin votación conocida (aún en plazo, o votado en la Diputación
            Permanente, cuyas votaciones no están en los datos abiertos).
    gobierno: norma estatal del Gobierno o la Administración, sin votación parlamentaria.
    autonomica: cualquier norma de una comunidad autónoma (no recogemos sus votaciones).
    tribunal: sentencias y providencias.
    otra: acuerdos internacionales, correcciones de errores y el resto."""
    rango = n.get("rango")
    if rango in ("Sentencia", "Providencia"):
        return "tribunal"
    if n.get("ambito") not in (None, "Estatal"):
        return "autonomica"
    congreso = n.get("congreso") or {}
    if rango == "Real Decreto-ley":
        return "votada" if congreso.get("estado") in ("convalidado", "derogado") else "pendiente"
    if congreso.get("convalidacion"):
        return "votada"
    if rango in ("Ley", "Ley Orgánica"):
        return "votada"
    if rango in _RANGOS_GOBIERNO:
        return "gobierno"
    return "otra"


def asignar_decision(normas):
    for n in normas:
        n["decision"] = decision_de(n)


def votaciones_semana(convalidaciones, normas, desde, hasta):
    """Votaciones de convalidación celebradas entre `desde` y `hasta` (ambos incluidos)."""
    resultado = []
    for r in convalidaciones.values():
        v = r.get("convalidacion")
        if not v or not (desde <= v["fecha"] <= hasta):
            continue
        ids = [n["id"] for n in normas if (n.get("congreso") or {}).get("rdl") == r["rdl"]]
        resultado.append({**votacion_para_web(r), "titulo": r["titulo"], "id_norma": r["id"], "ids": ids})
    return sorted(resultado, key=lambda x: (x["convalidacion"]["fecha"], x["rdl"]))


def fechar_vida(normas):
    """Pone fecha a los hechos posteriores cuya norma tenemos guardada.

    El BOE describe los hechos posteriores con texto ("por Real Decreto-ley
    38/2026, de 17 de noviembre"), a veces sin año: si la norma que los causa
    está en nuestros datos, se usa su fecha de publicación.
    """
    fecha_de = {n["id"]: n["fecha"] for n in normas}
    for n in normas:
        for hecho in (n.get("vida") or {}).get("despues", []):
            if hecho.get("id") in fecha_de:
                hecho["fecha"] = fecha_de[hecho["id"]]
        if n.get("vida") and n["vida"].get("despues"):
            n["vida"]["despues"].sort(key=lambda h: (h.get("fecha") or "9999", h["relacion"]))


def enlazar_cambios_recibidos(normas, guardados):
    """Une el antes y el después calculado desde los dos lados.

    - Desde la modificadora ("cambios"): se añade a la modificada como recibido.
    - Desde la modificada ("cambios_recibidos" guardados): se añade a la
      modificadora como cambio, con la referencia del análisis.
    """
    por_id = {n["id"]: n for n in normas}
    for n in normas:
        n["cambios_recibidos"] = []
    for n in normas:
        for c in n.get("cambios") or []:
            destino = por_id.get(c["norma"])
            if destino is not None and c.get("bloques"):
                destino["cambios_recibidos"].append({"por": n["id"], "bloques": c["bloques"]})
    for id_destino, recibidos in guardados.items():
        destino = por_id.get(id_destino)
        for r in recibidos:
            if not r.get("bloques") or destino is None:
                continue
            if not any(x["por"] == r["por"] for x in destino["cambios_recibidos"]):
                destino["cambios_recibidos"].append({"por": r["por"], "bloques": r["bloques"]})
            origen = por_id.get(r["por"])
            if origen is not None and not any(c["norma"] == id_destino for c in origen.get("cambios") or []):
                origen["cambios"] = (origen.get("cambios") or []) + [{
                    "norma": id_destino, "relacion": "Modifica", "consolidada": True, "bloques": r["bloques"],
                    "referencia": f"{destino['titulo'][:160]}"}]


# Entrada en vigor calculada desde la frase copiada de la norma (textos_oficiales.entrada_en_vigor), solo cuando el
# BOE no da la fecha y solo en los casos sin interpretación: «el mismo día de su publicación», «el día siguiente al de
# su publicación» o «el día primero (primer día) del mes siguiente al de su publicación» en el BOE (no en un diario
# autonómico), o una fecha escrita tras «entrará en vigor el». Fuera: plazos
# («a los veinte días», «días hábiles»), «surtirá efectos» (no es lo mismo) y cualquier otra redacción.
_EN_BOE = r"de su publicaci[óo]n en el «Bolet[íi]n Oficial del Estado»"
_VIGOR = r"entra(?:r[áa])? en vigor"
_VIGOR_MISMO_DIA = re.compile(rf"{_VIGOR} (?:el mismo d[íi]a|el d[íi]a) {_EN_BOE}", re.I)
_VIGOR_DIA_SIGUIENTE = re.compile(rf"{_VIGOR} el d[íi]a siguiente al {_EN_BOE}", re.I)
_VIGOR_FECHA = re.compile(rf"{_VIGOR} el (?:d[íi]a )?(\d{{1,2}}) de ({'|'.join(MESES)}) de (\d{{4}})", re.I)
# La del mes siguiente, solo si la frase es esa sola oración: cualquier añadido puede dar otra fecha a una parte.
_VIGOR_MES_SIGUIENTE = re.compile(
    rf"[^.;,:\d]*{_VIGOR} el (?:d[íi]a primero|primer d[íi]a) del mes siguiente al {_EN_BOE}\.?", re.I)


_VIGOR_CON_SALVEDADES = re.compile(r"salvo|excep|si bien|no obstante|sin perjuicio|a excepción|con la salvedad|surtir|efectos", re.I)


def vigencia_desde_frase(frase, fecha_publicacion):
    """{"fecha", "regla", "frase"} o None. «regla»: mismo_dia, dia_siguiente, mes_siguiente o fecha_escrita."""
    if not frase or not fecha_publicacion:
        return None
    publicada = date.fromisoformat(fecha_publicacion)
    frase = re.sub(r"\s+", " ", frase).strip()  # el BOE usa espacios de no separación («el 1 de enero»)
    # Con excepciones, apartados («1. …») o más de una entrada en vigor, la fecha depende de qué parte: no se calcula.
    if _VIGOR_CON_SALVEDADES.search(frase) or re.match(r"\d+\.", frase) or len(re.findall(_VIGOR, frase, re.I)) > 1:
        return None
    if _VIGOR_MISMO_DIA.search(frase):
        return {"fecha": publicada.isoformat(), "regla": "mismo_dia", "frase": frase}
    if _VIGOR_DIA_SIGUIENTE.search(frase):
        return {"fecha": date.fromordinal(publicada.toordinal() + 1).isoformat(), "regla": "dia_siguiente", "frase": frase}
    if _VIGOR_MES_SIGUIENTE.fullmatch(frase):
        primero = date(publicada.year + publicada.month // 12, publicada.month % 12 + 1, 1)
        return {"fecha": primero.isoformat(), "regla": "mes_siguiente", "frase": frase}
    fechas = _VIGOR_FECHA.findall(frase)
    if len(fechas) == 1:
        d, m, a = fechas[0]
        try:
            return {"fecha": date(int(a), MESES.index(m.lower()) + 1, int(d)).isoformat(), "regla": "fecha_escrita", "frase": frase}
        except ValueError:
            return None
    return None


def norma_para_web(n):
    return {
        "id": n["id"],
        "fecha": n["fecha_publicacion"],
        "rango": n.get("rango"),
        "organo": n.get("departamento") or n.get("departamento_sumario"),
        "titulo": n["titulo"],
        # Titular recortado para portada y listas; la ficha usa ficha.titulo_llano completo.
        "titular": titular_corto((n.get("ficha") or {}).get("titulo_llano") or n["titulo"]),
        "url_html": n.get("url_html"),
        "url_pdf": n.get("url_pdf"),
        "fecha_vigencia": n.get("fecha_vigencia"),
        "vigencia_calculada": None if n.get("fecha_vigencia") else vigencia_desde_frase(
            ((n.get("textos_oficiales") or {}).get("entrada_en_vigor") or {}).get("texto"), n.get("fecha_publicacion")),
        "tema": n.get("tema"),
        "impacto": n.get("impacto"),
        "ambito": n.get("ambito"),
        "clasificacion": n.get("clasificacion"),
        "ficha": n.get("ficha"),
        "semana": semana_de(n["fecha_publicacion"]),
        "relevancia": relevancia(n),
        "numero_oficial": n.get("numero_oficial"),
        "preambulo": n.get("preambulo"),
        "textos_oficiales": n.get("textos_oficiales") or {},
        # ¿A quién obliga? y ¿Quién la aplica? (boe.competencias, calculado en boe.guardar).
        "competencias": n.get("competencias") or None,
        "creditos": n.get("creditos") or [],
        # Lectura por capas, «Lo esencial» (boe.capa1): solo en el detalle, y solo si la norma cumple las reglas.
        "capa1": n.get("capa1") or None,
        "vida": n.get("vida"),
        "corrige": n.get("corrige") or None,
        # Acuerdos internacionales: lo que dice su texto sobre las Cortes y el instrumento (guardar.acuerdo_de_texto).
        "acuerdo": n.get("acuerdo") or None,
        "cambios": n.get("cambios"),
        "tramitacion": n.get("tramitacion"),
        # «De un vistazo» (boe.etiquetas): en la semana, solo códigos; los motivos, en el detalle.
        "etiquetas": etiquetas_boe.compactas(n.get("etiquetas")),
        "etiquetas_motivos": (n.get("etiquetas") or {}).get("motivos"),
    }


def enlazar_correcciones(normas):
    """Une cada corrección de errores o erratas con la norma que corrige (campo «corrige», del XML del BOE):
    a la corrección le añade fecha y titular de la corregida si está en nuestros datos (sección I de la
    legislatura) y a la corregida, «corregida_por» con cada corrección. Las corregidas de fuera solo llevan
    el identificador y el texto del BOE («del Real Decreto 676/2023, de 18 de julio»)."""
    por_id = {n["id"]: n for n in normas}
    for n in normas:
        for c in n.get("corrige") or []:
            original = por_id.get(c["id"])
            if original:
                c["fecha"] = original["fecha"]
                c["titular"] = original["titular"]
                original.setdefault("corregida_por", []).append({"id": n["id"], "fecha": n["fecha"], "relacion": c["relacion"]})
    for n in normas:
        if n.get("corregida_por"):
            n["corregida_por"].sort(key=lambda c: (c["fecha"], c["id"]))


# ---------- Lo que la norma encarga ----------
CAMPOS_ENCARGO = ("tipo", "alcance", "sentido", "lugar", "frase", "plazo_texto", "desde_texto", "vence",
                  "vence_aprox", "desde_fecha", "en_texto_modificado", "norma_modificada", "apartados")
# Arranque del título de una ley o decreto-ley: rango, número, día, mes y descripción.
_TITULO_LEY = re.compile(r"(Real Decreto-ley|Ley Orgánica|Ley) (\d+/\d{4}), de (\d{1,2}) de ([a-z]+)(?: de \d{4})?,? *(.*)",
                         re.IGNORECASE)
# El verbo tiene que regir la cita: «se desarrolla la Ley…», «desarrollo parcial del artículo 5 de la Ley…».
# Entre medias solo cabe una parte de esa misma norma, sin nombrar otra.
_DICE_DESARROLLAR = (
    r"(?:\bse desarrollan?(?: parcialmente)?|\bdesarrollo(?: parcial)? de(?:l\b)?)"
    r"(?: (?:(?:la|el|los|las) )?(?:disposici(?:ón|ones)|artículos?|capítulos?|títulos?)\b"
    r"(?:(?!\b(?:ley|decreto|orden|reglamento|texto)\b)[^;/]){0,100}? del?\b)?"
    r"(?: (?:la|el))? ")
# Cómo empiezan las descripciones de muchas leyes: esto solo no distingue una de otra.
_ARRANQUE_COMUN = re.compile(r"(?:(?:por (?:la|el) que(?: se)?|reguladora de|de|del|para|sobre) )?", re.IGNORECASE)


def leer_encargos(carpeta_datos):
    """{id de la ley: encargos aceptados} uniendo por «clave» las candidatas de boe.encargos con las
    decisiones «si» de la revisión, o {} si falta alguno de los dos archivos."""
    carpeta = Path(carpeta_datos)
    archivos = [carpeta / "encargos_candidatos.json", carpeta / "encargos_revisados.json"]
    if not all(a.exists() for a in archivos):
        return {}
    candidatas, revision = (json.loads(a.read_text(encoding="utf-8")) for a in archivos)
    aceptadas = {r["clave"]: r for r in revision["revision"] if r.get("decision") == "si"}
    for clave in sorted(set(aceptadas) - {c["clave"] for c in candidatas}):
        print(f"Aviso: encargo aceptado que no está entre las candidatas (clave {clave}): no se exporta.")
    encargos = {}
    for c in candidatas:
        if c["clave"] in aceptadas:
            encargos.setdefault(c["id_norma"], []).append(
                {**{k: c.get(k) for k in CAMPOS_ENCARGO if k != "apartados" or k in c},  # solo las frases con lista
                 "revisada": bool(aceptadas[c["clave"]].get("revisada"))})
    return encargos


def _en_una_linea(texto):
    return " ".join((texto or "").split())  # también quita los espacios duros


def _clave_de_titulo(titulo):
    """(rango, número, día, mes) y descripción, si el título empieza como el de una ley o decreto-ley."""
    m = _TITULO_LEY.match(_en_una_linea(titulo))
    return ((m[1].lower(), m[2], int(m[3]), m[4].lower()), m[5]) if m else (None, None)


def patron_cita(titulo, otros_titulos=()):
    """Expresión que reconoce la cita exacta (rango, número y «de D de mes») de la ley con este título, o None.

    Número y fecha no bastan: hay leyes autonómicas con los mismos que una estatal. Si alguno de
    `otros_titulos` es de una «Ley» así, se exige además que tras la fecha siga el principio de la descripción."""
    clave, descripcion = _clave_de_titulo(titulo)
    if not clave:
        return None
    rango, numero, dia, mes = clave
    nombre = {"real decreto-ley": "real decreto[- ]ley", "ley orgánica": "ley orgánica",
              "ley": "(?<!decreto )ley"}[rango]  # «Decreto ley 6/2023» es otra cosa
    cita = rf"(?<![\w-]){nombre} {numero},? de {dia} de {mes}(?![a-z])(?: de \d{{4}})?"
    homonima = rango == "ley" and any(c == clave and d != descripcion for c, d in map(_clave_de_titulo, otros_titulos))
    if homonima:
        comun = _ARRANQUE_COMUN.match(descripcion).end()
        propias = descripcion[comun:].split()[:3]
        inicio = re.escape(descripcion[:comun] + " ".join(propias).rstrip(".,;:"))
        if "que" in descripcion[:comun]:  # se cita como «se establece» o «se establecen»
            verbo = re.escape(propias[0])
            inicio = inicio.replace(verbo, re.escape(propias[0].removesuffix("n")) + "n?", 1)
        cita += ",? " + inicio
    return cita


def enlazar_encargos(normas, encargos):
    """A cada ley con encargos le añade su lista y las normas publicadas después que citan la ley: las que en el
    título dicen desarrollarla y, aparte, las que solo la citan en el extracto del preámbulo. Ninguna se asocia
    a un encargo concreto."""
    if not encargos:
        return
    por_id = {n["id"]: n for n in normas}
    corte = max(n["fecha"] for n in normas) if normas else None
    textos = [(n, _en_una_linea(n["titulo"]), _en_una_linea(" ".join((n.get("preambulo") or {}).get("parrafos") or [])))
              for n in sorted(normas, key=lambda n: (n["fecha"], n["id"]))]
    for id_ley, lista in encargos.items():
        ley = por_id.get(id_ley)
        if not ley:
            continue
        ley["encargos"], ley["encargos_corte"] = lista, corte
        cita = patron_cita(ley["titulo"], [t for n, t, _ in textos if n is not ley])
        if not cita:
            continue  # sin «desarrollos», la web no dice que no haya ninguno
        numero = _clave_de_titulo(ley["titulo"])[0][1]
        busca_cita = re.compile(cita, re.IGNORECASE)
        busca_desarrollo = re.compile(_DICE_DESARROLLAR + cita, re.IGNORECASE)
        su_correccion = re.compile(r"corrección de (?:errores|erratas) (?:de la|del) " + cita, re.IGNORECASE)
        ley["desarrollos"], ley["citas_preambulo"] = [], []
        for n, titulo, preambulo in textos:
            if n["fecha"] <= ley["fecha"] or (numero not in titulo and numero not in preambulo):
                continue
            if any(c.get("id") == id_ley for c in n.get("corrige") or []) or su_correccion.match(titulo):
                continue
            if busca_desarrollo.search(titulo):
                ley["desarrollos"].append({"id": n["id"], "fecha": n["fecha"], "titulo": n["titulo"]})
            elif busca_cita.search(preambulo):
                ley["citas_preambulo"].append({"id": n["id"], "fecha": n["fecha"], "titular": n.get("titular") or n["titulo"]})


def resumen_encargos(normas, carpeta_datos):
    """Recuento de los encargos de las fichas para «La legislatura», con sus mismas reglas (sin los decretos-ley
    derogados ni las frases del texto de otras normas). None si no hay encargos con plazo o falta «analizadas»."""
    archivo = Path(carpeta_datos) / "encargos_revisados.json"
    analizadas = json.loads(archivo.read_text(encoding="utf-8")).get("analizadas") if archivo.exists() else None
    con_lista = [n for n in normas if n.get("encargos") and n["fecha"] < informe.FIN_XV.isoformat()]
    if not analizadas or not con_lista:
        return None
    if any(n["fecha"] > analizadas["hasta"] for n in con_lista):
        print(f"Aviso: hay normas con encargos posteriores al {analizadas['hasta']}: "
              "actualiza «analizadas» en datos/encargos_revisados.json.")
    corte = con_lista[0]["encargos_corte"]
    filas, con_encargos, con_desarrollos, maximos, habilitaciones, sin_revisar = [], 0, 0, 0, 0, 0
    for n in sorted(con_lista, key=lambda n: (n["fecha"], n["id"])):
        if n.get("rango") == "Real Decreto-ley" and (n.get("congreso") or {}).get("estado") == "derogado":
            continue
        propios = [e for e in n["encargos"] if not e.get("en_texto_modificado")]
        plazos = [e for e in propios if e["tipo"] == "plazo"]
        sin_plazo = sum(e["tipo"] == "habilitacion" for e in propios)
        if not plazos and not sin_plazo:
            continue
        con_encargos += 1
        con_desarrollos += any(d.get("fecha", "") < informe.FIN_XV.isoformat() for d in n.get("desarrollos") or [])
        habilitaciones += sin_plazo
        sin_revisar += sum(e["tipo"] == "habilitacion" and not e.get("revisada") for e in propios)
        if not plazos:
            continue
        maximo = [e for e in plazos if e.get("sentido") == "maximo"]
        fechas = [e["vence"] for e in maximo if e.get("vence")]
        maximos += len(maximo)
        filas.append({"id": n["id"], "nombre": informe._nombre(n), "fecha": n["fecha"], "plazos": len(plazos),
                      "con_fecha": len(fechas), "pasadas": sum(f < corte for f in fechas)})
    if not filas:
        return None
    suma = lambda campo: sum(f[campo] for f in filas)
    return {"analizadas": analizadas["normas"], "hasta": analizadas["hasta"], "corte": corte,
            "normas_con_plazo": len(filas), "plazos": suma("plazos"), "maximos": maximos,
            "con_fecha": suma("con_fecha"), "pasadas": suma("pasadas"),
            "normas_pasadas": sum(f["pasadas"] > 0 for f in filas), "habilitaciones": habilitaciones,
            "habilitaciones_sin_revisar": sin_revisar,
            "normas_con_encargos": con_encargos, "normas_con_desarrollos": con_desarrollos, "filas": filas}


def construir(carpeta_datos=CARPETA_DATOS):
    carpeta_datos = Path(carpeta_datos)
    archivo_recuentos = carpeta_datos / "recuentos.json"
    recuentos = json.loads(archivo_recuentos.read_text(encoding="utf-8")) if archivo_recuentos.exists() else {}
    dias = [{"fecha": f, "recuento": agrupar_recuento(r)} for f, r in sorted(recuentos.items())]

    normas = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((carpeta_datos / "normas").glob("*.json"))]
    guardados = {n["id"]: n.get("cambios_recibidos") or [] for n in normas}
    crudas = normas
    normas = [norma_para_web(n) for n in normas]
    normas.sort(key=lambda n: (n["fecha"], n["id"]), reverse=True)
    legislatura = leer_legislatura(carpeta_datos)
    convalidaciones = corregir_con_legislatura(leer_convalidaciones(carpeta_datos), legislatura)
    enlazar_votaciones(normas, convalidaciones, legislatura)
    asignar_decision(normas)
    fechar_vida(normas)
    enlazar_cambios_recibidos(normas, guardados)
    senado = leer_senado(carpeta_datos)
    enlazar_senado(normas, senado)
    sentencias = leer_sentencias_tc(carpeta_datos)
    enlazar_sentencias_tc(normas, sentencias)
    votaciones_leyes = leer_votaciones_leyes(carpeta_datos)
    enlazar_votaciones_leyes(normas, votaciones_leyes)
    enlazar_importes_creditos(normas, leer_importes_creditos(carpeta_datos))
    enlazar_correcciones(normas)
    enlazar_encargos(normas, leer_encargos(carpeta_datos))

    lista_ediciones = ediciones(dias, normas, convalidaciones=convalidaciones)
    seguimiento = seguimiento_semanas(normas, legislatura)
    for e in lista_ediciones:
        e["seguimiento"] = seguimiento.get(e["id"], [])
    encargos = resumen_encargos(normas, carpeta_datos)

    return {
        "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "secciones": [{"codigo": c, "nombre": nombre} for c, nombre, _ in SECCIONES_WEB],
        "temas": TEMAS,
        "impactos": IMPACTOS,
        "decisiones": DECISIONES,
        "resumen": resumen(dias, normas),
        "ediciones": lista_ediciones,
        "legislatura": legislatura,
        "informe": informe.construir(crudas, legislatura, convalidaciones, senado, sentencias, votaciones_leyes,
                                     citadas.leer(carpeta_datos)),
        "presupuestos": leer_presupuestos(carpeta_datos),
        "autonomicas": leer_autonomicas(carpeta_datos),
        "umbrales": leer_umbrales(carpeta_datos),
        "tc_renovaciones": leer_tc_renovaciones(carpeta_datos),
        "renovaciones_instituciones": leer_renovaciones_instituciones(carpeta_datos),
        **({"encargos": encargos} if encargos else {}),
        "dias": dias,
        "normas": normas,
    }


# ---------- Partir en archivos pequeños ----------
# Lo que solo hace falta al abrir la ficha: se quita del archivo de la semana.
CAMPOS_ENCARGOS = ("encargos", "encargos_corte", "desarrollos", "citas_preambulo")  # solo en las leyes con encargos
CAMPOS_DETALLE = ("cambios", "cambios_recibidos", "textos_oficiales", "creditos", "competencias", "etiquetas_motivos", "capa1", *CAMPOS_ENCARGOS)


def resumen_cambios(n):
    """Cuántas normas y artículos cambia (y cuántos cambios recibe), para la ficha sin cargar el detalle."""
    con_bloques = [c for c in n.get("cambios") or [] if c.get("bloques")]
    return {"normas": len(con_bloques), "articulos": sum(len(c["bloques"]) for c in con_bloques),
            "recibidos": len([c for c in n.get("cambios_recibidos") or [] if c.get("bloques")])}


def cifras_portada(inf):
    """Las pocas cifras de la legislatura que enseña la portada, sacadas de informe.json
    para no cargarlo entero (unos 100 KB) en la primera página."""
    cat = {c["clave"]: c["n"] for c in inf.get("categorias") or []}
    sp = inf.get("sin_presupuestos") or {}
    tram = inf.get("tramitados_como_ley") or {}
    tc = inf.get("sentencias_tc") or {}
    return {
        "desde": inf.get("desde"), "hasta": inf.get("hasta"),
        "leyes": cat.get("cortes", 0), "rdl": cat.get("rdl", 0), "rd": cat.get("rd", 0),
        "leyes_presupuestos": len(sp.get("leyes") or []) if sp else None,
        "tramitados": {"n": tram.get("n", 0), "caducados": (tram.get("resultados") or {}).get("Caducado", 0)},
        "sentencias_tc": {"sentencias": tc.get("sentencias", 0), "nulidad": (tc.get("resultados") or {}).get("nulidad", 0)},
    }


def norma_ligera(n):
    """La norma tal como va en el archivo de su semana."""
    ligera = {k: v for k, v in n.items() if k not in CAMPOS_DETALLE}
    p = n.get("preambulo")
    if p and p.get("parrafos"):
        ligera["preambulo"] = {**p, "parrafos": p["parrafos"][:1], "total_parrafos": len(p["parrafos"])}
    ligera["resumen_cambios"] = resumen_cambios(n)
    return ligera


def norma_detalle(n):
    listas = {k: n.get(k) or [] for k in CAMPOS_DETALLE
              if k not in ("textos_oficiales", "competencias", "etiquetas_motivos", "capa1", *CAMPOS_ENCARGOS)}
    return {"id": n["id"], "preambulo": n.get("preambulo"), **listas, "textos_oficiales": n.get("textos_oficiales") or {},
            "competencias": n.get("competencias"), **{k: n[k] for k in CAMPOS_ENCARGOS if k in n},
            **({"etiquetas_motivos": n["etiquetas_motivos"]} if n.get("etiquetas_motivos") else {}),
            **({"capa1": n["capa1"]} if n.get("capa1") else {})}


def indice_busqueda(datos):
    """Lo mínimo para buscar por palabras del titular en todas las semanas.

    Cada norma es [id, fecha, titular, posición del tema en `temas` (-1 si no tiene), impacto, número oficial
    (p. ej. «33/2020»; None si no tiene)], de la más reciente a la más antigua. Se busca también por id y número. Crece unos 16 KB por cada 100 normas (unos 4 KB al servirse comprimido)."""
    temas = datos.get("temas") or []
    filas = [[n["id"], n.get("fecha"), n.get("titular") or n.get("titulo") or "",
              temas.index(n["tema"]) if n.get("tema") in temas else -1, n.get("impacto"),
              n.get("numero_oficial")]
             for n in datos["normas"]]
    filas.sort(key=lambda f: (f[1] or "", f[0]), reverse=True)
    return {"generado": datos.get("generado"), "normas": filas}


# Lo que se queda de cada edición en indice.json; el resto viaja en su archivo de semana.
CAMPOS_EDICION_INDICE = ("id", "etiqueta", "desde", "hasta", "en_curso")


def dinero_por_tema(datos):
    """Cuántas normas de cada tema mueven dinero (etiqueta de dinero distinta de «nada»), de todas las guardadas.
    Parte de las normas ya construidas, con las etiquetas compactas (clave «d»)."""
    columnas = [c for c in etiquetas_boe.DINERO if c != "nada"]
    cuentas = {t: dict.fromkeys(columnas, 0) for t in datos.get("temas") or []}
    totales = dict.fromkeys(cuentas, 0)
    for n in datos["normas"]:
        t = n.get("tema")
        if t not in cuentas:
            continue
        totales[t] += 1
        d = (n.get("etiquetas") or {}).get("d")
        if d in cuentas[t]:
            cuentas[t][d] += 1
    filas = [{"tema": t, "total": totales[t], "celdas": cuentas[t]} for t in cuentas]
    return {"columnas": columnas, "filas": filas, "normas": sum(totales.values())}


def partir(datos):
    """{ruta dentro de web/datos/: contenido} a partir de lo que devuelve construir()."""
    archivos = {}
    ediciones = []
    for e in datos["ediciones"]:
        normas = [n for n in datos["normas"] if n["semana"] == e["id"]]
        dias = [d for d in datos["dias"] if e["desde"] <= d["fecha"] <= e["hasta"]]
        ruta = f"semanas/{e['id']}.json"
        archivos[ruta] = {"id": e["id"], "edicion": {k: v for k, v in e.items() if k not in CAMPOS_EDICION_INDICE},
                          "dias": dias, "normas": [norma_ligera(n) for n in normas]}
        ediciones.append({**{k: e[k] for k in CAMPOS_EDICION_INDICE if k in e},
                          "archivo": ruta, "num_normas": len(normas), "dias_con_datos": len(dias)})
    for n in datos["normas"]:
        archivos[f"normas/{n['id']}.json"] = norma_detalle(n)
    # Sin «dias» ni el mapa norma → semana: la web deduce la semana de una norma por
    # su fecha (en buscar.json) y las fechas de cada edición.
    indice = {k: v for k, v in datos.items() if k not in ("normas", "ediciones", "dias", "informe", "presupuestos", "autonomicas", "umbrales", "tc_renovaciones", "renovaciones_instituciones")}
    indice["ediciones"] = ediciones
    indice["num_normas"] = len(datos["normas"])
    if datos.get("informe"):
        indice["cifras_legislatura"] = cifras_portada(datos["informe"])
    indice["dinero_por_tema"] = dinero_por_tema(datos)
    archivos["indice.json"] = indice
    archivos["buscar.json"] = indice_busqueda(datos)
    archivos["etiquetas.json"] = etiquetas_boe.leyenda()  # código → texto de «De un vistazo»
    if datos.get("informe"):
        archivos["informe.json"] = datos["informe"]
    if datos.get("presupuestos"):
        archivos["presupuestos.json"] = datos["presupuestos"]
    if datos.get("autonomicas"):
        archivos["autonomicas.json"] = datos["autonomicas"]
    if datos.get("umbrales"):
        archivos["umbrales.json"] = datos["umbrales"]
    if datos.get("tc_renovaciones"):
        archivos["tc_renovaciones.json"] = datos["tc_renovaciones"]
    if datos.get("renovaciones_instituciones"):
        archivos["renovaciones_instituciones.json"] = datos["renovaciones_instituciones"]
    archivos["feed.xml"] = canal_rss(datos)
    return archivos


def canal_rss(datos, maximo=MAX_RSS):
    """RSS 2.0 con las últimas normas: titular, enlace a su ficha y, si la norma
    dice su objeto, esa frase copiada del texto oficial (si no, el título oficial)."""
    elementos = []
    for n in datos["normas"][:maximo]:  # construir() las deja de la más reciente a la más antigua
        objeto = (n.get("textos_oficiales") or {}).get("objeto")
        texto = f"Según la propia norma: «{objeto['texto']}»" if objeto else f"Título oficial: {n['titulo']}"
        a, m, d = map(int, n["fecha"].split("-"))
        elementos.append("\n".join([
            "    <item>",
            f"      <title>{escape(n['titular'])}</title>",
            f"      <link>{URL_WEB}#{n['id']}</link>",
            f'      <guid isPermaLink="false">{n["id"]}</guid>',
            f"      <pubDate>{format_datetime(datetime(a, m, d, tzinfo=timezone.utc))}</pubDate>",
            f"      <category>{escape(n.get('tema') or '')}</category>",
            f"      <description>{escape(texto + ' Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial.')}</description>",
            "    </item>",
        ]))
    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0">',
        "  <channel>",
        "    <title>El BOE en llano</title>",
        f"    <link>{URL_WEB}</link>",
        "    <description>Las normas generales que publica el Boletín Oficial del Estado, clasificadas y explicadas. Proyecto no oficial.</description>",
        "    <language>es-es</language>",
        *elementos,
        "  </channel>",
        "</rss>",
        "",
    ])


def escribir(archivos, carpeta=CARPETA_WEB):
    """Escribe los archivos desde cero (así no quedan semanas o normas que ya no existen)."""
    carpeta = Path(carpeta)
    if carpeta.exists():
        shutil.rmtree(carpeta)
    for ruta, contenido in archivos.items():
        destino = carpeta / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        texto = contenido if isinstance(contenido, str) else json.dumps(contenido, ensure_ascii=False, separators=(",", ":"))
        destino.write_text(texto, encoding="utf-8")


def main():
    datos = construir()
    archivos = partir(datos)
    escribir(archivos)
    kb = lambda r: round((CARPETA_WEB / r).stat().st_size / 1024)
    semanas = [kb(r) for r in archivos if r.startswith("semanas/")]
    fichas = [kb(r) for r in archivos if r.startswith("normas/")]
    print(f"{CARPETA_WEB}: {len(datos['dias'])} días, {len(datos['normas'])} normas, "
          f"{len(datos['ediciones'])} ediciones semanales.")
    print(f"  indice.json {kb('indice.json')} KB · semanas {min(semanas, default=0)}-{max(semanas, default=0)} KB"
          f" · fichas {min(fichas, default=0)}-{max(fichas, default=0)} KB")
    for e in datos["ediciones"]:
        print(f"  {e['id']}: {e['etiqueta']}. {e['resumen']['frase']}")


if __name__ == "__main__":
    main()
