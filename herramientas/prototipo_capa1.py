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

from boe import resumir  # noqa: E402  (solo importa boe.clasificar: no necesita red)

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_NORMAS = RAIZ / "datos" / "normas"
CARPETA_XML = RAIZ / "datos" / "crudo" / "normas"
CARPETA_SALIDA = RAIZ / "exploracion_resumen"
MAQUETA = RAIZ / "Maqueta lectura por capas.html"

MIN_TEXTO = 1500        # igual que experimento_resumen: por debajo, «sin texto suficiente»
SEMILLA = 20261215      # igual que experimento_resumen
N_EJEMPLOS = 25
CAP_CITA = 320          # una cita más larga se recorta (siempre un trozo literal del párrafo)
FILAS = ["que", "a_quien", "cuando", "cuanto", "plazo"]
ETIQUETAS = {"que": "Qué", "a_quien": "A quién", "cuando": "Cuándo", "cuanto": "Cuánto", "plazo": "Plazo"}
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


def normalizar_espacios(s):
    """Espacios (también \\u2003, \\xa0...) colapsados a uno: así se compara una cita con su párrafo."""
    return " ".join((s or "").split())


# ---------- Partes del texto ----------

# Copia de boe.guardar._FIN_PREAMBULO (guardar no se puede importar sin requests): dónde acaba el
# preámbulo y empieza la parte que manda.
_FIN_PREAMBULO = re.compile(
    r"^(En su virtud|DISPONGO|Artículo (único|primero|1)\b|T[IÍ]TULO\s|CAP[IÍ]TULO\s)|"
    r"(ha resuelto|resuelvo|dispongo|acuerdo|ha acordado)( lo siguiente)?:\s*$", re.IGNORECASE)
_ESTRUCTURA = re.compile(r"^(Art[ií]culo|T[IÍ]TULO|CAP[IÍ]TULO)\b", re.I)
_ENCABEZADO = re.compile(
    r"^(Art[ií]culo|Disposici[oó]n|T[IÍ]TULO|CAP[IÍ]TULO|SECCI[OÓ]N|ANEXO|Primero|Segundo|Tercero|Cuarto|"
    r"Quinto|Sexto|S[eé]ptimo|Octavo|Noveno|D[eé]cimo|[UÚ]nico)\b", re.I)
_VERBO = re.compile(r"\b(se|ser[aá]n?|podr[aá]n?|deber[aá]n?|queda|quedan|es|son)\b", re.I)
_FIRMA = re.compile(r"^(En )?[A-ZÁÉÍÓÚÑ][\wáéíóúñ ]+, (a )?\d{1,2} de [a-záéíóú]+ de \d{4}")


def es_encabezado(p):
    """Título corto de un artículo/disposición/apartado («Artículo 1. Objeto.»); no lleva contenido."""
    return len(p) <= 100 and bool(_ENCABEZADO.match(p)) and not _VERBO.search(p)


def es_sustancial(p):
    return len(p) >= 60 and not es_encabezado(p) and not _FIRMA.match(p)


def inicio_dispositivo(lista):
    """(índice del primer párrafo de la parte que manda, ¿lo marca una fórmula tipo «resuelve:»/«dispongo»?).

    Sin marca, (0, False): se busca en todo el texto."""
    for i, p in enumerate(lista):
        if _FIN_PREAMBULO.search(p):
            return i, not _ESTRUCTURA.match(p)
    return 0, False


# ---------- Citas: siempre un trozo literal de un párrafo ----------

_ABREV = {"art", "arts", "núm", "núms", "apdo", "apdos", "ap", "sr", "sra", "srs", "excmo", "excma",
          "ilmo", "ilma", "dña", "cts", "aprox", "pág", "págs", "ej", "etc", "vid", "cfr", "dª",
          "sa", "sl", "slu", "sau", "sme", "sres", "excmos", "avda", "pza", "admón", "cía", "tel", "dr", "dra"}
_SIGLAS = re.compile(r"(?:[a-zñ]\.)+[a-zñ]?")  # «s.a», «s.m.e», «u.t.e»: siglas con puntos
_CORTE_FRASE = re.compile(r"\.\s+(?=[A-ZÁÉÍÓÚÑ«\"(¿])")
_ENUMERADOR = re.compile(r"^(?:\d+(?:\.\d+)*\.?|[a-z]\))\s+")


def frases(p):
    """Tramos (ini, fin) de las frases del párrafo. No corta tras «1.», «art.», «núm.»..."""
    cortes = [0]
    for m in _CORTE_FRASE.finditer(p):
        previo = re.search(r"[\wáéíóúñº.ª]+$", p[:m.start()])
        tok = previo.group(0).lower() if previo else ""
        if re.fullmatch(r"[\d.]+|[a-z]", tok) or tok in _ABREV or _SIGLAS.fullmatch(tok):
            continue
        cortes.append(m.end())
    cortes.append(len(p) + 1)
    return [(cortes[i], min(cortes[i + 1], len(p))) for i in range(len(cortes) - 1)]


def cita_en(p, pos, cap=CAP_CITA):
    """(cita, truncada): la frase de `p` que contiene la posición `pos`, quitando el «1.»/«a)» inicial.

    Si pasa de `cap` caracteres se toma un tramo, cortado en espacios, que contiene `pos`."""
    tramos = frases(p)
    k = next((k for k, (a, b) in enumerate(tramos) if a <= pos < b or pos == b), 0)
    while k + 1 < len(tramos) and (es_encabezado(p[tramos[k][0]:tramos[k][1]].strip())
                                   or len(p[tramos[k][0]:tramos[k][1]].strip()) < 15):
        k += 1  # «Artículo único.», «Uno.» no dicen nada: la frase siguiente del mismo párrafo
    ini, fin = tramos[k] if tramos else (0, len(p))
    m = _ENUMERADOR.match(p[ini:fin])
    if m:
        ini += m.end()
    truncada = fin - ini > cap
    if truncada:
        # Si lo buscado cabe en el primer tramo, la cita empieza donde empieza la frase.
        a = ini if pos - ini + 80 <= cap else max(ini, min(pos - cap // 3, fin - cap))
        b = min(fin, a + cap)
        if a > ini and not p[a - 1].isspace():
            sig = p.find(" ", a)
            a = sig + 1 if 0 <= sig < pos else a
        if b < fin and not p[b].isspace():
            ant = p.rfind(" ", a, b)
            b = ant if ant > pos else b
        if a > ini:  # corte a mitad de frase: no empezar por el resto de unas siglas («SA, a través del…»)
            resto = re.match(r"[A-ZÁÉÍÓÚÑ.]{1,6},\s+", p[a:b])
            if resto and a + resto.end() <= pos:
                a += resto.end()
        ini, fin = a, b
    return p[ini:fin].strip(), truncada


def fila(lista, indice, pos, **extra):
    """Fila con cita literal del párrafo `indice` (0-based) en la posición `pos`; parrafo es 1-based."""
    cita, truncada = cita_en(lista[indice], pos)
    if not cita or cita[0].islower():
        return None  # una cita que empieza en minúscula es un trozo de frase: no se enseña
    return {"cita": cita, "parrafo": indice + 1, "truncada": truncada, **extra}


# ---------- Qué ----------

_OBJETO_FUERTE = re.compile(r"\btienen? por (?:objeto|finalidad)\b|\bobjeto de (?:esta|este|la presente|el presente)\b", re.I)
_OBJETO_DEBIL = re.compile(
    r"\b(?:se|por la presente se) (?:aprueban?|establecen?|regulan?|crean?|publican?|convocan?|conceden?|"
    r"declaran?|autorizan?|determinan?|fijan?|dispone)\b|^(?:Aprobar|Establecer|Convocar|Declarar|Conceder)\b", re.I)
_TITULO_OBJETO = re.compile(r"^Art[ií]culo (?:1|[uú]nico|primero)\b.*\b(?:objeto|finalidad)\b", re.I)


def fila_que(lista, inicio, formula, excluir=()):
    # Lo entrecomillado es texto de otra norma; y «entrará/entró en vigor» es la fila Cuándo, no el objeto.
    lista = [("" if p.startswith("«") or _VERBAL_VIGOR.search(p) else p) for p in lista]
    fin = len(lista)
    # 1. Párrafo que sigue a «Artículo 1. Objeto.» / «Artículo único. Objeto.»
    for i in range(inicio, fin - 1):
        if _TITULO_OBJETO.match(lista[i]) and len(lista[i]) <= 120:
            for j in range(i + 1, min(i + 3, fin)):
                if len(lista[j]) >= 30 and not es_encabezado(lista[j]):
                    r = fila(lista, j, 0)
                    if r:
                        return r
    # 2. «tiene por objeto…», «objeto de esta ley»
    for i in range(inicio, fin):
        m = _OBJETO_FUERTE.search(lista[i])
        if m:
            r = fila(lista, i, m.start())
            if r:
                return r
    # 3. Resoluciones y órdenes: primer párrafo con contenido tras «resuelve:» / «dispongo:»
    if formula:
        en_ambito = False
        for i in range(inicio + 1, fin):
            if es_encabezado(lista[i]):
                en_ambito = bool(_TITULO_AMBITO.search(lista[i]))
            # Se salta lo que ya es «A quién» (ámbito de aplicación): no repetir la misma idea en dos filas.
            elif (not en_ambito and i + 1 not in excluir and es_sustancial(lista[i])
                  and not _AMBITO.search(lista[i]) and not _VERBAL_VIGOR.search(lista[i])):
                r = fila(lista, i, 0)
                if r:
                    return r
        return None
    # 4. Verbo dispositivo en la parte que manda
    for i in range(inicio, fin):
        m = _OBJETO_DEBIL.search(lista[i])
        if m and len(lista[i]) >= 40:
            r = fila(lista, i, m.start())
            if r:
                return r
    return None


# ---------- A quién ----------

_DE_APLICACION = (r"\b(?:ser[aá]n?|resultar[aá]n?|es|son) de aplicaci[oó]n"
                  r"(?!\s+(?:supletori|con car[aá]cter supletorio)"
                  r"|\s+(?:tambi[eé]n\s+)?(?:la|el|lo|los|las)\s+(?:ley|real|orden|reglamento|normativa|legislaci|texto|dispuesto|previsto))")
_AMBITO = re.compile(
    _DE_APLICACION + r"|\bse aplicar[aá]n? a\s+(?!lo\b)|\bse aplica a\s+(?!lo\b)|"
    r"\bbeneficiari[oa]s?\s+(?:de|ser[aá]n?)\b|\bser[aá]n?\s+(?:personas\s+|entidades\s+)?beneficiari[oa]s?\b|"
    r"\bpodr[aá]n\s+(?:solicitar|ser beneficiari)|\bdestinatari[oa]s?\b", re.I)
_TITULO_AMBITO = re.compile(r"\b(?:[aá]mbito (?:de aplicaci[oó]n|subjetivo|personal)|destinatari|beneficiari)", re.I)


# (Una disposición que modifica otra norma no se filtra aparte: sin encabezado de ámbito, fila_a_quien no la mira.)


def fila_a_quien(lista, inicio, norma=None):
    """Solo con encabezado de ámbito/beneficiarios («Ámbito de aplicación», «Entidad beneficiaria»): el párrafo
    que sigue, si es una frase completa. Las frases sueltas tipo «será de aplicación» sacaban exclusiones y
    otras materias, y los títulos o citas que acaban en «:» no dicen a quién."""
    fin = len(lista)
    res = None
    for i in range(inicio, fin - 1):
        if es_encabezado(lista[i]) and _TITULO_AMBITO.search(lista[i]):
            for j in range(i + 1, min(i + 3, fin)):
                p = lista[j]
                if len(p) < 30 or es_encabezado(p):
                    continue  # otro encabezado, no el contenido
                r = fila(lista, j, 0)
                if r and not r["cita"].rstrip().endswith(":"):
                    res = r
                    break
            if res:
                break
    comp = ((norma or {}).get("competencias") or {}).get("a_quien")
    if comp and comp.get("texto"):
        # No es cita literal: es la clasificación ya hecha (se guarda aparte y no entra en la comprobación)
        res = res or {}
        res["clasificado"] = {"valor": comp.get("valor"), "texto": comp.get("texto")}
    return res or None


# ---------- Cuándo ----------

_VERBAL_VIGOR = re.compile(r"\b(?:entra(?:r[aá])?n?\s+en\s+vigor|entr[oó]\s+en\s+vigor|surtir[aá]n?\s+efectos|producir[aá]n?\s+efectos)\b", re.I)
# El sujeto es la propia norma: «esta/este/presente …» a menos de 60 caracteres del verbo, o «la ley / el real
# decreto…» justo antes del verbo (así «La Orden IET/389/2015 … producirá efectos» no cuenta).
_SE_REFIERE_A_SI = re.compile(
    r"(?:\b(?:esta|este|presente)\b.{0,60}|"
    r"\b(?:la (?:ley|orden|resoluci[oó]n|circular|instrucci[oó]n|disposici[oó]n)|"
    r"el (?:real decreto(?:-ley)?|decreto(?:-ley)?|reglamento|acuerdo|convenio|tratado|protocolo))"
    r"(?: foral| legislativo| org[aá]nica)*\s*)$", re.I)


def fila_cuando(lista, inicio):
    """Primer párrafo de la parte que manda donde la propia norma dice cuándo entra en vigor / surte efectos."""
    for i in range(inicio, len(lista)):
        p = lista[i]
        if len(p) < resumir.MIN_PARRAFO_VIGENCIA or p.startswith("«"):
            continue
        if not (resumir._VIGOR.search(p) or _VERBAL_VIGOR.search(p)):
            continue
        for a, b in frases(p):
            m = _VERBAL_VIGOR.search(p, a, b)
            if m and _SE_REFIERE_A_SI.search(p[a:m.start()]):
                r = fila(lista, i, m.start())
                if r:
                    return r
    return None


# ---------- Cuánto ----------

_NUM = r"(?<![\w/.,])\d{1,3}(?:[.   ]\d{3})+(?:,\d+)?|(?<![\w/.,])\d+(?:[.,]\d+)?"
_UNIDAD = (r"(?:(?:cts?\.?|c[eé]ntimos?)\s*(?:de\s+)?(?:€|euros?)(?:\s*/\s*[A-Za-z]+)?"
           r"|(?:(?:mil(?:lones)?|millón|miles)\s+(?:de\s+)?)?(?:€|euros?\b)(?:\s*/\s*[A-Za-z]+)?"
           r"|%|por\s+ciento)")
_IMPORTE_CIFRAS = re.compile(rf"(?:{_NUM})\s*{_UNIDAD}", re.I)
_PALABRAS_NUM = {w for w in resumir._VALOR_PALABRA} | {"mil", "millon", "millones", "y"}
_EUROS = re.compile(r"\beuros\b|\bpor ciento\b", re.I)


def _importe_en_letra(p):
    """Posición donde empieza «cincuenta y nueve mil trescientos diez euros» (o «veinte por ciento»), o None."""
    for m in _EUROS.finditer(p):
        palabras = [(w.group(0), w.start()) for w in re.finditer(r"[A-Za-zÁÉÍÓÚáéíóúñÑ]+", p[:m.start()])]
        grupo = []  # de la más cercana a la unidad hacia atrás
        for w, pos in reversed(palabras):
            n = resumir.normalizar(w)
            if n in _PALABRAS_NUM or (grupo and n == "de" and resumir.normalizar(grupo[-1][0]) in {"millones", "millon"}):
                grupo.append((w, pos))
            else:
                break
        while grupo and resumir.normalizar(grupo[-1][0]) in {"y", "de"}:
            grupo.pop()  # no empezar por «y» ni «de»
        while grupo and resumir.normalizar(grupo[0][0]) in {"y", "de"}:
            grupo.pop(0)
        if grupo and resumir.numeros_con_letra(" ".join(w for w, _ in reversed(grupo))):
            return grupo[-1][1]
    return None


def importes(p):
    """Posiciones (ini, fin) de los importes del párrafo: cifra + unidad, o cifras en letra + euros."""
    res = [(m.start(), m.end()) for m in _IMPORTE_CIFRAS.finditer(p)]
    ini = _importe_en_letra(p)
    if ini is not None:
        fin = _EUROS.search(p, ini).end()
        res.append((ini, fin))
    return sorted(res)


def fila_cuanto(lista, inicio, excluir=()):
    """Primer importe literal de la parte que manda (el preámbulo cuenta cifras de contexto, no de la norma).

    `excluir`: índices (0-based) de párrafos que no cuentan (convenios modelo)."""
    for i in range(inicio, len(lista)):
        imp = importes(lista[i]) if i not in excluir else None
        if imp:
            ini, fin = imp[0]
            r = fila(lista, i, ini, importe=lista[i][ini:fin])
            if r:
                return r
    return None


# ---------- Plazo ----------

_NUMERO_LETRA = r"(?:un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|quince|veinte|treinta|cuarenta|sesenta|noventa|cien|ciento|\d)"
_PLAZO_FUERTE = re.compile(
    r"\bplazo\s+(?:m[aá]ximo|improrrogable)\s+de\b|\ben el plazo de\b|\bdentro del plazo\b|"
    rf"\bplazo de\s+{_NUMERO_LETRA}\b", re.I)
_PLAZO_DEBIL = re.compile(
    r"\ba partir (?:del? (?:d[ií]a|mes|a[nñ]o|\d|siguiente|primer|ejercicio)|de la (?:publicaci|entrada en vigor|fecha|"
    r"notificaci|firma|aprobaci)|de su (?:publicaci|entrada|aprobaci|notificaci)|de que\b)", re.I)
# Plazos de recurso: texto estándar de casi toda resolución; no son «lo esencial» de la norma.
_RECURSO = re.compile(r"\brecurso\s+(?:de alzada|contencioso|potestativo|de reposici|de revisi)|\binterponer", re.I)


def fila_plazo(lista, inicio, cuando=None, excluir=()):
    for regex, tipo in ((_PLAZO_FUERTE, "plazo"), (_PLAZO_DEBIL, "a_partir_de")):
        for i in range(inicio, len(lista)):  # solo la parte que manda
            if tipo == "a_partir_de" and cuando and cuando["parrafo"] == i + 1:
                continue  # ya es la fila Cuándo
            m = None if i in excluir or _RECURSO.search(lista[i]) else regex.search(lista[i])
            if m:
                r = fila(lista, i, m.start(), tipo=tipo)
                if r:
                    return r
    return None


# ---------- Preámbulo y convenios modelo (no cuentan en Cuánto y Plazo) ----------

_ARRANQUE_ARTICULADO = re.compile(r"^(Art[ií]culo|Disposici[oó]n|T[IÍ]TULO|CAP[IÍ]TULO|Primero)\b|^Art\.(?=\s)", re.I)
_ANEXO = re.compile(r"^ANEXO\b", re.I)
# Solo si el título del anexo (su línea o la siguiente) empieza por «modelo de…» o «convenio tipo»; «convenio marco» o «modelo» suelto no excluyen.
_MODELO = re.compile(r"^(?:ANEXO\b[^.:]{0,30}[.:\-–]?\s*)?(?:modelo de|convenio tipo)\b", re.I)


def inicio_cuanto_plazo(lista, inicio):
    """Dónde empieza lo que cuenta para Cuánto y Plazo: sin fórmula «resuelve:»/«dispongo» que marque el fin
    del preámbulo (inicio 0), se empieza en el primer artículo/disposición/título, no en la exposición de motivos.
    Si con inicio 0 no hay ninguno, se devuelve 0 (se analiza todo el texto)."""
    if inicio == 0:
        for i, p in enumerate(lista):
            if len(p) <= 140 and _ARRANQUE_ARTICULADO.match(p):
                return i
    return inicio


def parrafos_modelo(lista):
    """Índices (0-based) de los párrafos de un anexo que es un modelo (de convenio, solicitud...): texto tipo, no la norma."""
    excl, dentro = set(), False
    for i, p in enumerate(lista):
        if _ANEXO.match(p) and len(p) <= 160:
            dentro = any(_MODELO.search(q) and len(q) <= 200 for q in lista[i:i + 2])
        if dentro:
            excl.add(i)
    return excl


# ---------- Norma entera ----------

def extraer(norma, texto):
    """Las cinco filas de una norma (None si no hay evidencia) a partir de su texto oficial."""
    lista = resumir.parrafos(texto)
    inicio, formula = inicio_dispositivo(lista)
    a_quien = fila_a_quien(lista, inicio, norma)
    excluir = {a_quien["parrafo"]} if a_quien and "parrafo" in a_quien else set()
    cuando = fila_cuando(lista, inicio)
    ini_cp, modelo = inicio_cuanto_plazo(lista, inicio), parrafos_modelo(lista)
    return {
        "que": fila_que(lista, inicio, formula, excluir),
        "a_quien": a_quien,
        "cuando": cuando,
        "cuanto": fila_cuanto(lista, ini_cp, modelo),
        "plazo": fila_plazo(lista, ini_cp, cuando, modelo),
    }


def cita_literal(texto, f):
    """¿La cita es subcadena del párrafo que dice (y, por tanto, del texto), normalizando espacios?"""
    lista = resumir.parrafos(texto)
    n = f.get("parrafo") or 0
    if not (1 <= n <= len(lista)):
        return False
    return normalizar_espacios(f["cita"]) in normalizar_espacios(lista[n - 1])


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
