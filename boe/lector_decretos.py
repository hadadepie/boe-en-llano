"""Lector de Reales Decretos del BOE (nombramientos y ceses): fecha, tipo, fórmula y quién propone.

Es independiente del Tribunal Constitucional: sirve para cualquier órgano cuyos cargos se nombren o
cesen por Real Decreto (CGPJ, Tribunal de Cuentas, Consejo de Estado…).

    from boe import lector_decretos
    lector_decretos.leer_decreto_xml(xml)            # sin red: XML del BOE -> dict
    lector_decretos.leer_decreto("BOE-A-2017-2631")  # con caché en disco; pide el XML si no está
    lector_decretos.localizar_decreto("1117/2012", "2012-07-20")  # -> «BOE-A-2012-9784» (por el sumario)

Fuente: el XML oficial `https://www.boe.es/diario_boe/xml.php?id=BOE-A-…` (el mismo que usan los demás
módulos). El enlace «ELI» de los nombramientos da 404 (no los tiene), pero el sumario del BOE sí los trae:
el Real Decreto se publica a los pocos días de su fecha y su título empieza por «Real Decreto N/AAAA,».

Lo que se devuelve NO lleva el nombre de la persona: la fórmula es solo el primer párrafo del texto («De
conformidad con … y a propuesta del Senado,»), que no lo cita.
"""

import json
import re
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

from boe import descargar

CARPETA_DECRETOS = Path("datos/crudo/decretos")
CARPETA_SUMARIOS = Path("datos/crudo/decretos_sumarios")
URL_DOC = "https://www.boe.es/buscar/doc.php?id={id}"
VENTANA_DIAS = 15  # lo habitual es el día siguiente, pero los de 29-12-2010 se publicaron el 10-01-2011

MESES = {m: n for n, m in enumerate(
    ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
     "noviembre", "diciembre"], 1)}
MESES["setiembre"] = 9

# Quién propone: vocabulario cerrado; el texto tiene que EMPEZAR por el nombre del órgano
# («a propuesta del Presidente del Gobierno» no cuenta como el Gobierno: queda sin resolver).
ORGANOS = (
    ("Congreso", re.compile(r"Congreso\b", re.I)),
    ("Senado", re.compile(r"Senado\b", re.I)),
    ("Consejo General del Poder Judicial", re.compile(r"Consejo General del Poder Judicial|CGPJ", re.I)),
    ("Gobierno", re.compile(r"Gobierno\b", re.I)),
)
_PROPUESTA = re.compile(r"propuesta\s+(?:del?|de la|de los)\s+([^,.;]{0,80})", re.I)
_CAUSA = re.compile(r"\by (por [^,.;]+)", re.I)
_CARGO = re.compile(r"(?:nombr[ae]|como)\s+(?:a\s+)?(Magistrad[oa]|Presidente|Presidenta|Vicepresidente|Vicepresidenta|"
                    r"Fiscal Jefe|Fiscal)\b", re.I)


def fecha_de(texto):
    """Primera fecha completa «17 de marzo de 2014» del texto, en ISO, o None (si no hay, no se supone)."""
    m = re.search(r"(\d{1,2})\s+de\s+([a-záéíóú]+)\s+de\s+(\d{4})", texto or "", re.I)
    mes = MESES.get(m.group(2).lower()) if m else None
    if not mes:
        return None
    try:
        return date(int(m.group(3)), mes, int(m.group(1))).isoformat()
    except ValueError:
        return None


def organo_de(texto):
    """(órgano, texto tras «a propuesta de»): órgano del vocabulario cerrado o None; se queda con la primera propuesta."""
    m = _PROPUESTA.search(" ".join((texto or "").split()))
    if not m:
        return None, None
    frase = m.group(1).strip()
    return next((nombre for nombre, r in ORGANOS if r.match(frase)), None), frase


def _tipo(titulo):
    t = (titulo or "").lower()
    if re.search(r"\bces[ae]\b|el cese", t):
        return "cese"
    if re.search(r"nombr[ae]\b", t):
        return "nombramiento"
    return "otro"


def leer_decreto_xml(xml):
    """XML del BOE de un Real Decreto -> {id, fecha, fecha_publicacion, numero, tipo, cargo, formula, causa,
    organo_proponente, propuesta_texto, url}. Sin nombres de personas."""
    e = ET.fromstring(xml if isinstance(xml, bytes) else xml.encode("utf-8"))
    md = e.find("metadatos")
    titulo = " ".join((md.findtext("titulo") or "").split())
    parrafos = [" ".join("".join(p.itertext()).split()) for p in e.find("texto").iter("p")]
    parrafos = [p for p in parrafos if p]
    formula = parrafos[0] if parrafos and re.match(r"De conformidad|Conforme|En uso|De acuerdo", parrafos[0]) else None
    cuerpo = " ".join(parrafos[:2])  # fórmula + «Vengo en…»: ahí aparece «a propuesta del…»
    organo, frase = organo_de(cuerpo)
    tipo = _tipo(titulo)
    causa = _CAUSA.search(formula or "") if tipo == "cese" else None
    cargo = _CARGO.search(re.sub(r"\b(?:don|doña)\b.*?(?=\s+como\b|\.$)", "", titulo)) if titulo else None
    id_ = md.findtext("identificador")

    def iso(valor):
        return f"{valor[:4]}-{valor[4:6]}-{valor[6:8]}" if valor and len(valor) == 8 else None

    return {
        "id": id_,
        "fecha": iso(md.findtext("fecha_disposicion")),
        "fecha_publicacion": iso(md.findtext("fecha_publicacion")),
        "numero": md.findtext("numero_oficial"),
        "rango": md.findtext("rango"),
        "tipo": tipo,
        "cargo": cargo.group(1).lower() if cargo else None,
        "formula": formula,
        "causa": causa.group(1) if causa else None,
        "organo_proponente": organo,
        "propuesta_texto": frase,
        "url": URL_DOC.format(id=id_),
    }


def leer_decreto(id_boe, carpeta=CARPETA_DECRETOS, red=True, pausa=descargar.PAUSA_SEGUNDOS):
    """Como `leer_decreto_xml`, pero por id BOE-A: usa el XML guardado en `carpeta` y solo lo pide si falta
    (con `red=False`, o si el BOE no lo tiene, devuelve None)."""
    archivo = Path(carpeta) / f"{id_boe}.xml"
    if not archivo.exists():
        if not red:
            return None
        r = descargar.pedir(descargar.URL_NORMA_XML.format(identificador=id_boe), {"User-Agent": descargar.CABECERAS["User-Agent"]}, pausa)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(r.content)
    return leer_decreto_xml(archivo.read_bytes())


def _sumario(dia, carpeta, carpetas_lectura, red, pausa):
    archivo = Path(carpeta) / f"{dia:%Y%m%d}.json"
    for c in (Path(carpeta), *map(Path, carpetas_lectura)):  # primero la propia, luego las ya guardadas por otros
        if (c / archivo.name).exists():
            return json.loads((c / archivo.name).read_text(encoding="utf-8"))
    if not red:
        return None
    r = descargar.pedir(descargar.URL_SUMARIO.format(fecha=f"{dia:%Y%m%d}"), descargar.CABECERAS, pausa)
    if r.status_code == 404:  # sin BOE ese día (domingo, festivo): se anota para no volver a pedirlo
        datos = None
    else:
        r.raise_for_status()
        datos = r.json()
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return datos


def localizar_decreto(numero, fecha, carpeta_sumarios=CARPETA_SUMARIOS, carpetas_lectura=(descargar.CARPETA_SUMARIOS,),
                      red=True, ventana=VENTANA_DIAS, pausa=descargar.PAUSA_SEGUNDOS):
    """Id BOE-A de «Real Decreto {numero}» (p. ej. «1117/2012») de la `fecha` ISO dada, o None.

    Mira los sumarios de los `ventana` días siguientes (por orden: el primero que lo trae gana) (y el propio día) hasta ver un título que empiece
    por «Real Decreto N/AAAA, de D de mes». Las correcciones de errores no valen (empiezan de otra forma)."""
    d0 = date.fromisoformat(fecha)
    esperado = re.compile(rf"^Real Decreto {re.escape(numero)},\s+de\s+{d0.day}\s+de\s+{list(MESES)[d0.month - 1]}\b", re.I)
    for dias in [*range(1, ventana + 1), 0]:
        sumario = _sumario(d0 + timedelta(days=dias), carpeta_sumarios, carpetas_lectura, red, pausa)
        if not sumario:
            continue
        for seccion in descargar.secciones(sumario):
            for item in descargar.extraer_items(seccion):
                if esperado.match(" ".join(item["titulo"].split())):
                    return item["identificador"]
    return None
