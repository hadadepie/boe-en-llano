"""Lectura por capas, capa 1 («Lo esencial»): qué, a quién, cuándo, cuánto y plazo de una norma, por reglas (sin IA).

Cada fila es una CITA LITERAL del texto oficial (un trozo de un párrafo, nunca reescrito) con el número de
párrafo (1-based, el de `boe.resumir.parrafos`). Si no hay evidencia, la fila queda vacía (None). Nada se inventa.

`extraer(norma, texto)` da las cinco filas; `capa1(norma, texto)` es lo que se guarda en datos/normas/<id>.json
(campo «capa1») y publica la ficha: solo las filas con cita, y solo si hay al menos MIN_FILAS. No descarga
nada ni ejecuta ningún modelo. El prototipo de cobertura está en herramientas/prototipo_capa1.py.
"""

import re
import unicodedata

from boe import resumir

MIN_TEXTO = 1500        # por debajo, «sin texto suficiente»: no se intenta
MIN_CITA = 15           # una «cita» más corta (la celda «80 %» de una tabla) no dice nada
MIN_FILAS = 3           # filas con cita literal para publicar el bloque
CAP_CITA = 320          # una cita más larga se recorta (siempre un trozo literal del párrafo)
FILAS = ["que", "a_quien", "cuando", "cuanto", "plazo"]
ETIQUETAS = {"que": "Qué", "a_quien": "A quién", "cuando": "Cuándo", "cuanto": "Cuánto", "plazo": "Plazo"}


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
_ENUMERADOR = re.compile(r"^(?:\d+(?:\.\d+)*\.?|[a-z]\))\s+(?![%€])")  # «80 %» no es una enumeración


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
# El sujeto de la frase tiene que ser la propia norma, y nada más: «esta/este/el presente/la presente + tipo de
# norma» (con sus adjetivos: «ley foral», «real decreto-ley»), o «la ley / el real decreto / la orden…» sin
# complemento (solo con «entrará en vigor»: «la resolución surtirá efectos desde…» suele ser la de un caso concreto).
# La «reforma/modificación» solo es propia si lo es de un reglamento o unos estatutos (no «de la ley X», que es efecto parcial).
# Admite número tras el tipo («Real Decreto 123/2024»), «así como el anexo», «y cualquiera de sus modificaciones» y los
# incisos de tratados «se celebra por una duración…» / «se aplicará de forma provisional…». Se descartan los efectos parciales («lo dispuesto en el artículo 5», «el encuadramiento previsto en esta disposición
# transitoria», «los efectos de la resolución…»).
_TIPO = (r"(?:ley|orden|resoluci[oó]n|circular|instrucci[oó]n|disposici[oó]n|real decreto(?:[- ]ley| legislativo)?|"
         r"decreto(?:[- ]ley| legislativo| foral legislativo)?|reglamento|acuerdo|convenio|tratado|protocolo|norma|adenda|"
         r"acta|convocatoria|estatuto|texto refundido|decisi[oó]n|declaraci[oó]n|convenci[oó]n|reforma|modificaci[oó]n|"
         r"enmienda|pr[oó]rroga|carta|compromiso|decreto-ley|anexo)")
_ADJ = r"(?:\s+(?:foral|legislativo|org[aá]nica|ministerial|internacional|administrativo|marco|complementario|de armonizaci[oó]n tributaria))*"
_CONECTOR = r"(?:(?:no obstante|asimismo|igualmente|por lo dem[aá]s|en todo caso|adem[aá]s|por tanto|as[ií] mismo),?\s+)?"
_PROPIA = re.compile(
    rf"^\W*{_CONECTOR}(?:(?:lo\s+(?:dispuesto|establecido|previsto)\s+en\s+)?(?:esta|este|(?:el|la)\s+presente)\s+(?:(?:(?:reforma|modificaci[oó]n)\s+del?\s+(?:reglamento|estatutos?)\b(?!\s+de\s+autonom)|estatuto\s+del\s+personal)[\wáéíóúñ ]{{0,60}}|{_TIPO}{_ADJ}(?:\s+\d+/\d{{4}})?)"
    rf"(?:\s*,?\s+as[ií]\s+como\s+(?:el|la|los|las)\s+(?:(?!(?:de|del|en|con|que)\b)[\wáéíóúñ]+\s*){{1,3}})?"
    rf"(?:\s+y\s+cualquiera\s+de\s+sus\s+modificaciones)?"
    rf"(?:\s+se\s+(?:celebra\s+por\s+una\s+duraci[oó]n\s+[\wáéíóúñ ]{{1,40}}?|aplicar[aá]\s+de\s+forma\s+provisional\s+[^.;]{{1,100}}?)\s*,?\s+y)?"
    rf"(?:\s+se\s+publicar[aá]\s+en\s+el\s+[«\"“]?bolet[ií]n oficial del estado[»\"”]?\s+y)?"
    rf"(?:\s*,?\s+y\s+(?:el|la|los|las)\s+[\wáéíóúñ ]{{1,60}}?(?:que\s+(?:por\s+(?:él|ella)\s+)?(?:se\s+)?aprueba(?:n)?)?)?"
    rf"|(?:el|la)\s+presente|este\s+texto\s+refundido)[\s,;]*(?:que\s*)?$", re.I)
_PROPIA_DESNUDA = re.compile(
    rf"^\W*{_CONECTOR}(?:el|la)\s+(?:ley|orden|resoluci[oó]n|circular|instrucci[oó]n|real decreto|decreto|reglamento|acuerdo|"
    rf"convenio|tratado|protocolo){_ADJ}\s*$", re.I)
_SOLO_VIGOR = re.compile(r"^entr", re.I)


def sujeto_propio(prefijo, verbo):
    """¿El sujeto de «entra en vigor / surte efectos» es la propia norma?"""
    prefijo = _ENUMERADOR.sub("", normalizar_espacios(prefijo).lstrip())
    prefijo = re.sub(r"^\(?(?:\d+|[a-z])\)\s*", "", prefijo)
    if _PROPIA.search(prefijo):
        return True
    return bool(_SOLO_VIGOR.match(verbo) and _PROPIA_DESNUDA.search(prefijo))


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
            if m and sujeto_propio(p[a:m.start()], m.group(0)):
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


# Valor facial («monedas de 2 euros», «billetes de 50 euros»): denominación de una pieza, no importe en juego.
_VALOR_FACIAL = re.compile(r"\b(?:monedas?|billetes?|piezas?|valor\s+facial)\b[^.;:]{0,60}$", re.I)
_FACIAL_DESPUES = re.compile(r"\s*(?:de\s+|con\s+)?valor\s+facial", re.I)
_ALEACION = re.compile(r"\W*aleaci[oó]n\b", re.I)
# Tolerancia de cotización de los metales («fluctuaciones superiores al cuatro por ciento de la media…»): cláusula estándar de las órdenes de monedas.
_COTIZACION = re.compile(r"\b(?:cotizaciones\s+oficiales|metales\s+preciosos)\b[^.;:]{0,200}$", re.I)
_UNIDAD_PORCENTAJE = re.compile(r"%$|por\s+ciento$", re.I)


def importes(p):
    """Posiciones (ini, fin) de los importes del párrafo: cifra + unidad, o cifras en letra + euros.

    Se descartan los de valor facial (tras «moneda(s)», «billete(s)», «pieza(s)» o «valor facial», o seguidos de «valor facial»)
    los porcentajes de aleación de una moneda y los de tolerancia de cotización de los metales."""
    res = [(m.start(), m.end()) for m in _IMPORTE_CIFRAS.finditer(p)]
    ini = _importe_en_letra(p)
    if ini is not None:
        fin = _EUROS.search(p, ini).end()
        res.append((ini, fin))
    return sorted(r for r in res if not (_VALOR_FACIAL.search(p[:r[0]]) or _FACIAL_DESPUES.match(p, r[1])
                                         or (p[r[1] - 1] == "%" and _ALEACION.match(p))
                                         or (_UNIDAD_PORCENTAJE.search(p[r[0]:r[1]]) and _COTIZACION.search(p[:r[0]]))))


_FIN_FRASE = re.compile(r"\.\s")
# La expresión tiene que ir pegada al importe: «[importe] máximo|total [de|es de|será de|asciende a|:]» justo antes, o
# «importe máximo|total» seguido de hasta 4 palabras (sin cifras) y «de|es de|será de|asciende a». «\b» deja fuera «subtotal».
_TIPO_PEGADO = re.compile(r"\b(maximo|total)\b(?:\s+(?:de|es de|sera de|asciende a))?\s*:?\s*$")
_TIPO_CERCA = re.compile(r"\bimporte\s+(maximo|total)\b(?:\s+[a-z]+){0,4}?\s+(?:de|es de|sera de|asciende a)\s*$")


def tipo_importe(p, ini):
    """«maximo» o «total» si, en la frase del importe (desde el punto anterior hasta su inicio), «máximo»/«total» va
    pegado a él (ver `_TIPO_PEGADO`/`_TIPO_CERCA`); None si no (mejor sin etiqueta que mal etiquetada).
    Si aparecen las dos, la más cercana al importe. Sin tildes ni mayúsculas."""
    previos = list(_FIN_FRASE.finditer(p, 0, ini))
    previo = p[previos[-1].end() if previos else 0:ini]
    previo = "".join(c for c in unicodedata.normalize("NFD", previo.lower()) if not unicodedata.combining(c))
    cand = [(m.start(1), m.group(1)) for rx in (_TIPO_PEGADO, _TIPO_CERCA) if (m := rx.search(previo))]
    return max(cand)[1] if cand else None


def fila_cuanto(lista, inicio, excluir=()):
    """Primer importe literal de la parte que manda (el preámbulo cuenta cifras de contexto, no de la norma).

    `excluir`: índices (0-based) de párrafos que no cuentan (convenios modelo)."""
    for i in range(inicio, len(lista)):
        imp = importes(lista[i]) if i not in excluir else None
        if imp:
            ini, fin = imp[0]
            r = fila(lista, i, ini, importe=lista[i][ini:fin])
            if r:
                if t := tipo_importe(lista[i], ini):
                    r["tipo_importe"] = t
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
    que = fila_que(lista, inicio, formula, excluir)
    if a_quien and que and a_quien.get("parrafo") and a_quien["parrafo"] == que.get("parrafo"):
        # «A quién» repetía el párrafo de «Qué»: no dice nada nuevo (queda, si acaso, la clasificación ya hecha)
        a_quien = {"clasificado": a_quien["clasificado"]} if a_quien.get("clasificado") else None
    return {
        "que": que,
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


# ---------- Lo que se guarda y se publica ----------

def capa1(norma, texto):
    """Campo «capa1» de una norma: {fila: {"cita", "parrafo", "truncada"}} (Cuánto, además, el "importe" literal que
    muestra la ficha) solo con las filas que tienen cita,
    o None si no se publica: texto corto, sentencia o decisión de un tribunal, corrección de errores,
    o menos de MIN_FILAS filas con cita literal. `A quién` cuenta solo si viene de un encabezado de ámbito."""
    norma = norma or {}
    if len(texto or "") < MIN_TEXTO or norma.get("tribunal") or (norma.get("rango") or "").startswith("Corrección"):
        return None
    filas = extraer(None, texto)  # sin norma: nada de «clasificado» (no es cita)
    res = {k: {"cita": f["cita"], "parrafo": f["parrafo"], "truncada": f["truncada"],
               **({"importe": f["importe"], **({"tipo_importe": f["tipo_importe"]} if f.get("tipo_importe") else {})}
                  if k == "cuanto" and f.get("importe") and f["importe"] in f["cita"] else {})}  # trozo literal de la cita (si la cita recortada lo deja fuera, no se guarda)
           for k in FILAS if (f := filas.get(k)) and len(f.get("cita") or "") >= MIN_CITA}
    return res if len(res) >= MIN_FILAS else None
