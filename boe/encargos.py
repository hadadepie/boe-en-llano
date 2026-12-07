"""Lo que la norma encarga: frases CANDIDATAS a encargo con plazo (paso 1, sin IA).

Recorre las leyes estatales (Ley, Ley Orgánica, Real Decreto-ley) con el texto ya guardado en
datos/crudo/normas/ y saca, por reglas, las frases que:
  - "plazo": tienen un plazo («en el plazo de seis meses»), un responsable (Gobierno, Ministerio…)
    y un verbo de encargo en futuro («aprobará», «remitirá»…).
  - "habilitacion": «Se habilita/autoriza al Gobierno… para dictar…» sin plazo.
Son candidatas, no hechos: hay que revisarlas antes de publicarlas.

Uso: python -m boe.encargos   (escribe datos/encargos_candidatos.json)
"""

import json
import re
from collections import Counter
from pathlib import Path

from boe import guardar

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_NORMAS = RAIZ / "datos" / "normas"
CARPETA_XML = RAIZ / "datos" / "crudo" / "normas"
SALIDA = RAIZ / "datos" / "encargos_candidatos.json"
RANGOS = {"Ley", "Ley Orgánica", "Real Decreto-ley"}

_NUM = (r"(?:\d+(?:\s*\([^)]{1,25}\))?|(?:un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|quince|"
        r"veinte|veinticuatro|treinta|cuarenta|cuarenta\s+y\s+cinco|cincuenta|sesenta|noventa|ciento\s+veinte|"
        r"ciento\s+ochenta|dieciocho|veintiuno|veintiuna)(?:\s+y\s+(?:un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve))?)")
_PLAZO = re.compile(
    rf"(?:en|dentro\s+d(?:el|e))\s+(?:el|un)\s+(?:plazo|t[ée]rmino)\s+(?:m[áa]ximo\s+)?de\s+({_NUM}\s+"
    r"(?:d[íi]as?|semanas?|mes(?:es)?|a[ñn]os?)(?:\s+(?:naturales|h[áa]biles))?)", re.IGNORECASE)
_DESDE = re.compile(r"\b(?:a\s+partir\s+d(?:e|el)|desde|contados?\s+(?:a\s+partir\s+de|desde))\s+(.+)", re.IGNORECASE)
_RESPONSABLE = re.compile(
    r"\bGobierno\b|Consejo\s+de\s+Ministros|\bMinisterio\b|\bMinistr[oa]s?\b|persona\s+titular\s+d(?:el|e\s+los)\s+"
    r"(?:Ministerio|Departamento)|Administraci[óo]n\s+General\s+del\s+Estado", re.IGNORECASE)
_VERBOS = (r"aprobar|present|remitir|regular|desarroll|elabor|dictar|crear|modificar|establecer|constituir|"
           r"publicar|adaptar|adoptar|impulsar|proponer|promover|revisar|actualizar|determinar|convocar|"
           r"informar|evaluar|licitar|ejecutar|reglamentar|someter|enviar|incorporar")
_ENCARGO = re.compile(
    r"\b(?:aprobar|presentar|remitir|regular|desarrollar|elaborar|dictar|crear|modificar|establecer|constituir|"
    r"publicar|adaptar|adoptar|impulsar|proponer|promover|revisar|actualizar|determinar|convocar|informar|"
    r"evaluar|licitar|ejecutar|reglamentar|someter|enviar|incorporar)[áa]n?\b|"
    r"\bproceder[áa]n?\s+a\b|"
    rf"\bdeber[áa]n?\s+(?:{_VERBOS})\w*|"
    r"\bse\s+(?:habilita|autoriza|faculta)n?\b[^.]*\bpara\b", re.IGNORECASE)
_HABILITACION = re.compile(
    r"\bse\s+(?:habilita|autoriza|faculta)\s+(?:expresamente\s+)?(?:al\s+Gobierno|al\s+Consejo\s+de\s+Ministros|"
    r"a\s+la\s+persona\s+titular|al\s+Ministro|a\s+la\s+Ministra|a\s+los?\s+Ministros?)[^.]*?\bpara\s+"
    r"(?:dictar|desarrollar|aprobar|regular|modificar|establecer|adaptar|actualizar)", re.IGNORECASE)
_ENCABEZADO = re.compile(
    r"^(Art[íi]culo\s+[^\s.]+(?:\s+(?:bis|ter|quater))?|Disposici[óo]n\s+(?:adicional|transitoria|final|derogatoria)\s+"
    r"[^\s.]+(?:\s+(?:bis|ter))?)\s*\.", re.IGNORECASE)
_CORTE = re.compile(r"(?<=[.;])\s+(?=[A-ZÁÉÍÓÚÑ«(])")
_NO_CORTE = re.compile(r"(?:\bart|\bapdo|\bn[úu]m|\bn|\bpág|\bdisp|\bEx[cm]|\bSr|\bSra|\bm[áa]x|\bmín)\.$", re.IGNORECASE)


def _frases(parrafo):
    """Parte un párrafo en frases (sin cortar tras abreviaturas como «art.» o «n.º»)."""
    partes, actual = [], ""
    for trozo in _CORTE.split(parrafo):
        actual = f"{actual} {trozo}".strip() if actual else trozo
        if not _NO_CORTE.search(actual):
            partes.append(actual)
            actual = ""
    if actual:
        partes.append(actual)
    return partes


def _desde(frase, fin_plazo):
    """Texto tras «a partir de / desde / contados desde», si sigue al plazo."""
    m = _DESDE.search(frase, fin_plazo)
    if not m:
        return None
    texto = re.split(r"[,;.]", m.group(1))[0].strip()
    return texto[:150] or None


def _candidata(frase):
    """('plazo'|'habilitacion', plazo_texto, desde_texto) o None."""
    plazo = _PLAZO.search(frase)
    if plazo:
        if _RESPONSABLE.search(frase) and _ENCARGO.search(frase):
            return "plazo", plazo.group(1), _desde(frase, plazo.end())
        return None
    if _HABILITACION.search(frase):
        return "habilitacion", None, None
    return None


def candidatas_de_texto(texto):
    """Candidatas de un texto (un párrafo por línea): [{lugar, frase, tipo, plazo_texto, desde_texto}]."""
    lugar, resultado = None, []
    for parrafo in texto.split("\n"):
        parrafo = re.sub(r"\s+", " ", parrafo).strip()
        encabezado = _ENCABEZADO.match(parrafo) if len(parrafo) <= 200 else None
        if encabezado:
            lugar = encabezado.group(1)
        for frase in _frases(parrafo):
            hallada = _candidata(frase)
            if hallada:
                tipo, plazo, desde = hallada
                resultado.append({"lugar": lugar, "frase": frase, "tipo": tipo,
                                  "plazo_texto": plazo, "desde_texto": desde})
    return resultado


def _titulo_corto(titulo):
    return re.split(r",?\s+(?:por\s+(?:el|la)\s+que|sobre|de\s+(?:medidas|reforma))\b", titulo)[0][:120]


def normas_madre():
    """Leyes estatales guardadas en datos/normas/, ordenadas por id."""
    normas = []
    for archivo in CARPETA_NORMAS.glob("*.json"):
        d = json.loads(archivo.read_text(encoding="utf-8"))
        if d.get("rango") in RANGOS and d.get("origen_legislativo") == "Estatal":
            normas.append(d)
    return sorted(normas, key=lambda d: d["id"])


def generar():
    """(candidatas, normas_con_texto, ids_sin_xml)."""
    candidatas, con_texto, sin_xml = [], 0, []
    for d in normas_madre():
        xml = CARPETA_XML / f"{d['id']}.xml"
        if not xml.exists():
            sin_xml.append(d["id"])
            continue
        con_texto += 1
        texto = guardar.texto_de_xml(xml.read_text(encoding="utf-8"))
        for c in candidatas_de_texto(texto):
            candidatas.append({"id_norma": d["id"], "rango": d["rango"], "numero": d.get("numero_oficial"),
                               "titulo_corto": _titulo_corto(d["titulo"]), **c})
    return candidatas, con_texto, sin_xml


def _clase_desde(texto):
    if not texto:
        return "ninguno"
    t = texto.lower()
    if "entrada en vigor" in t:
        return "entrada en vigor"
    if "publicaci" in t:
        return "publicación"
    return "otro"


def main():
    candidatas, con_texto, sin_xml = generar()
    SALIDA.write_text(json.dumps(candidatas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tipos = Counter(c["tipo"] for c in candidatas)
    con_plazo = {c["id_norma"] for c in candidatas if c["tipo"] == "plazo"}
    desde = Counter(_clase_desde(c["desde_texto"]) for c in candidatas if c["tipo"] == "plazo")
    print(f"Normas madre con texto: {con_texto} (sin XML: {len(sin_xml)} {sin_xml})")
    print(f"Candidatas: plazo={tipos['plazo']}, habilitacion={tipos['habilitacion']}")
    print(f"Normas con al menos una candidata de plazo: {len(con_plazo)}")
    print("desde_texto (plazo): " + ", ".join(f"{k}={v}" for k, v in desde.most_common()))
    print(f"Escrito: {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
