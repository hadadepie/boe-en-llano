"""Lectura por capas, capa 1 («Lo esencial»): qué, a quién, cuándo, cuánto y plazo de una norma, por reglas (sin IA).

Cada fila es una CITA LITERAL del texto oficial (un trozo de un párrafo, nunca reescrito) con el número de
párrafo (1-based, el de `boe.resumir.parrafos`). Si no hay evidencia, la fila queda vacía (None). Nada se inventa.

`extraer(norma, texto)` da las cinco filas; `capa1(norma, texto)` es lo que se guarda en datos/normas/<id>.json
(campo «capa1») y publica la ficha: solo las filas con cita, y solo si se cumple `se_publica`. No descarga
nada ni ejecuta ningún modelo. El prototipo de cobertura está en herramientas/prototipo_capa1.py.
"""

import re
import unicodedata

from boe import resumir

MIN_TEXTO = 1500        # por debajo, «sin texto suficiente»: no se intenta
MIN_CITA = 15           # una «cita» más corta (la celda «80 %» de una tabla) no dice nada
MIN_FILAS = 3           # filas con cita literal para publicar el bloque…
MIN_FILAS_CON_QUE = 2   # …o estas, si una es «Qué» (misma regla en web/app.js)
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
_FIRMA = re.compile(r"^(En\s)?[A-ZÁÉÍÓÚÑ][\wáéíóúñ\s]+,\s(a\s)?\d{1,2}\sde\s[a-záéíóú]+\sde\s\d{4}")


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
    comillas = not p.startswith("«") and p.count("«") == p.count("»")
    for m in _CORTE_FRASE.finditer(p):
        if comillas and p.count("«", 0, m.start()) > p.count("»", 0, m.start() + 1):
            continue  # el punto está dentro de un nombre entre comillas («Impuesto sobre las Primas. Autoliquidación»)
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


def fila(lista, indice, pos, cap=CAP_CITA, **extra):
    """Fila con cita literal del párrafo `indice` (0-based) en la posición `pos`; parrafo es 1-based."""
    cita, truncada = cita_en(lista[indice], pos, cap)
    if not cita or cita[0].islower():
        return None  # una cita que empieza en minúscula es un trozo de frase: no se enseña
    return {"cita": cita, "parrafo": indice + 1, "truncada": truncada, **extra}


# ---------- Estructura: artículos propios, texto citado de otras normas y materia del título ----------

_ORDINAL = (r"(?:\d+|[uú]nic[oa]|primer[oa]?|segund[oa]|tercer[oa]?|cuart[oa]|quint[oa]|sext[oa]|s[eé]ptim[oa]|octav[oa]|"
            r"noven[oa]|d[eé]cim[oa]|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)")
# «Artículo 3.», «Disposición adicional primera.», «Tercero.»: la etiqueta de una unidad del articulado.
_ETIQUETA = re.compile(
    rf"^(?:(?:Art[ií]culo|Art\.|Cl[aá]usula)\s+{_ORDINAL}(?:\s*(?:bis|ter|qu[aá]ter))?\b[.\-–ºª:]*|"
    rf"Disposici[oó]n\s+(?:adicional|transitoria|derogatoria|final)(?:\s+[\wáéíóú]+){{0,2}}\s*\.|"
    rf"(?:Primer[oa]|Segund[oa]|Tercer[oa]|Cuart[oa]|Quint[oa]|Sext[oa]|S[eé]ptim[oa]|Octav[oa]|Noven[oa]|D[eé]cim[oa]|[UÚ]nic[oa])\s*[.\-–]+)\s*", re.I)
_PRIMERO = re.compile(r"^(?:Art[ií]culo|Art\.)\s+(?:1\b(?!\d)|[uú]nico|primero|uno)\b", re.I)
_DIVISION = re.compile(r"^(?:T[IÍ]TULO|CAP[IÍ]TULO|SECCI[OÓ]N|Subsecci[oó]n|ANEXO|LIBRO|[ÍI]NDICE)\b", re.I)
_DISPOSICION = re.compile(r"^Disposici[oó]n\s+(?:adicional|transitoria|derogatoria|final)", re.I)
# Verbo principal: «se aprueba», «queda fijado»…, no el de un título («por la que se aprueba», «aprobado por»).
_VERBO_PRINCIPAL = re.compile(
    r"(?<!que )(?<!cual )(?<!cuales )\b(?:se\s+[a-záéíóúñ]+|ser[aá]n?|es|son|tienen?|tendr[aá]n?|podr[aá]n?|deber[aá]n?|"
    r"quedan?|quedar[aá]n?|corresponden?|(?:modific|aprob|autoriz|conced|declar|public|convoc|orden|dispon)(?:ar|er))\b", re.I)
MAX_CITADO = 400  # unas comillas sin cerrar en tantos párrafos son una errata: no se marca el resto como citado


def titulo_de_unidad(p):
    """Título de un artículo o disposición sin su etiqueta («Objeto.»), "" si solo lleva la etiqueta, o None si el
    párrafo no es un encabezado (o si la etiqueta va seguida ya del contenido: «Primero. Se aprueba…»)."""
    m = _ETIQUETA.match(p)
    if not m or len(p) > 900:
        return None
    resto = p[m.end():].strip()
    if _VERBO_PRINCIPAL.search(resto) or resto.endswith((":", ";")):
        return None
    return resto


def parrafos_citados(lista):
    """Índices (0-based) de los párrafos entrecomillados: el texto que una norma da a otra. Empiezan por «, y siguen
    hasta que se cierran las comillas (puede ser muchos párrafos después)."""
    citados, i = set(), 0
    while i < len(lista):
        if not lista[i].startswith("«"):
            i += 1
            continue
        abiertas, j = 0, i
        while j < min(len(lista), i + MAX_CITADO):
            abiertas += lista[j].count("«") - lista[j].count("»")
            if abiertas <= 0:
                break
            j += 1
        else:
            j = i  # no se cierran: solo este párrafo
        citados.update(range(i, j + 1))
        i = j + 1
    return citados


_FORMULA_SOLA = re.compile(r"^(?:DISPONGO|DISPONE|RESUELVO|RESUELVE|ACUERDO|ACUERDA)\s*:?$")
_PREAMBULO = re.compile(r"^(?:PRE[AÁ]MBULO|EXPOSICI[OÓ]N DE MOTIVOS)\b.{0,20}$", re.I)


def inicio_articulado(lista, inicio, formula):
    """Dónde empieza el contenido para Qué y Cuánto. Con fórmula («dispongo:»), tras ella. Sin fórmula, en el
    primer artículo seguido de contenido: ni el índice (títulos seguidos de títulos) ni el preámbulo."""
    if formula:
        return min(inicio + 1, len(lista) - 1)
    for i in range(inicio, len(lista) - 1):
        if _FORMULA_SOLA.match(lista[i]):
            return i + 1  # había un índice antes: «dispongo:» viene después
    # Si tras el índice viene el «Preámbulo», el articulado empieza después
    base = max([inicio] + [i for i, p in enumerate(lista[:600]) if _PREAMBULO.match(p) and not (
        i + 1 < len(lista) and (_DIVISION.match(lista[i + 1]) or _ETIQUETA.match(lista[i + 1])))])
    for prueba in (_PRIMERO, _ARRANQUE_ARTICULADO):
        for i in range(base, len(lista) - 1):
            p, sig = lista[i], lista[i + 1]
            if not prueba.match(p) or _DIVISION.match(p):
                continue
            if titulo_de_unidad(p) is None and _ETIQUETA.match(p) and len(p) > 140:
                return i  # etiqueta y contenido en el mismo párrafo
            if not (_DIVISION.match(sig) or _DISPOSICION.match(sig) or re.match(r"Art(?:[ií]culo|\.)\s+\d", sig)):
                return i
    return base


def _subtitulo(lista, i):
    """¿Es el nombre de un título o capítulo («CAPÍTULO I» / «Disposiciones generales»)? Va tras él y sin punto final."""
    return i > 0 and bool(_DIVISION.match(lista[i - 1])) and len(lista[i - 1]) <= 60 and not lista[i].endswith((".", ":", ";"))


def unidades(lista, inicio, citados=()):
    """Artículos y disposiciones propios desde `inicio`: [(índice del encabezado, título, [índices del contenido])].
    El contenido que va en el mismo párrafo que la etiqueta («Primero. Se aprueba…») cuenta como contenido."""
    res = []
    for i in range(inicio, len(lista)):
        p = lista[i]
        if i in citados:
            if res:
                res[-1][2].append(i)
            continue
        if _FIRMA.match(p) or re.match(r"(?:ANEXO|Anexo)\b", p) and len(p) <= 200:
            break
        if _DIVISION.match(p) or _subtitulo(lista, i):
            continue
        if _ETIQUETA.match(p):
            t = titulo_de_unidad(p)
            res.append((i, t or "", [i] if t is None else []))
        elif res:
            res[-1][2].append(i)
        else:
            res.append((i, "", [i]))
    return res


_VACIAS = set("""para por con sin sobre entre desde hasta ante bajo segun como que cual cuales cuyo cuya donde cuando este
esta estos estas dicho dicha otro otra otros otras mismo misma todo toda todos todas sus las los del una unas unos
real decreto ley leyes orden resolucion acuerdo circular reglamento legislativo foral organica ministerio direccion general secretaria
estado presidencia consejo gobierno comunidad autonoma autonomica generalitat junta espana espanol espanola nacional
medida medidas urgente urgentes materia materias ambito determinado determinada determinados determinadas diverso diversos diversas
aprueba aprueban establece establecen regula regulan modifica modifican modificacion adoptan adopta dispone publica publican
dicta dictan crea crean desarrolla desarrollan fija fijan determina determinan declara declaran aplicacion relativo relativa
relativos relativas norma normas normativa regulacion regimen articulo articulos titulo disposicion texto refundido
enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre ano anos ejercicio parte partir
aprobado aprobada caracter instrumento ratificacion adhesion aceptacion convenio internacional administrativo reino hecho hecha
andalucia aragon asturias principado balears baleares illes islas canarias cantabria castilla leon mancha cataluna catalunya
extremadura galicia madrid murcia region navarra rioja comunitat valenciana valencia pais vasco euskadi""".split())
_CABEZA_TITULO = re.compile(r"^.{0,120}?\bde \d{1,2} de [a-z]+(?: de \d{4})?,\s*")
_COLA_TITULO = re.compile(r"\by (?:de )?(?:se (?:adoptan|establecen|dictan) )?otr[oa]s\b")


def _raices(texto):
    """Raíces (primeras 6 letras, sin tildes) de las palabras con contenido, en orden y sin repetir."""
    return list(dict.fromkeys(w[:6] for w in re.findall(r"[a-z]{4,}", resumir.normalizar(texto)) if w not in _VACIAS))


def materia_del_titulo(titulo):
    """{raíz: peso} de lo que el título oficial dice que trata la norma. Pesa más lo que se nombra antes, y no cuentan
    el rango, la fecha, el órgano ni lo que va tras «y otras medidas…»."""
    t = _CABEZA_TITULO.sub("", resumir.normalizar(titulo or ""), count=1)
    m = re.match(r"(?:de la|del|de) [^,]{3,160},\s*(?=por |sobre |para |de )", t)  # «de la Dirección General…, por la que…»
    if m:
        t = t[m.end():]
    m = _COLA_TITULO.search(t)
    if m and m.start() > 20:
        t = t[:m.start()]
    return {r: 1 / (1 + 0.25 * k) for k, r in enumerate(_raices(t)[:12])}


def afinidad(materia, texto):
    """Qué parte (0-1) de la materia del título aparece en `texto`."""
    total = sum(materia.values())
    if not total:
        return 0.0
    presentes = set(_raices(texto))
    return sum(p for r, p in materia.items() if r in presentes) / total


# ---------- Qué ----------

_SUJETO_NORMA = (r"(?:(?:esta|este|la\s+presente|el\s+presente)\s+(?:real\s+|proposici[oó]n\s+de\s+)?"
                 r"(?:ley|orden|resoluci[oó]n|circular|instrucci[oó]n|decreto|norma|acuerdo|convenio|tratado|protocolo|compromiso|adenda|memorando|canje|acta|programa))")
# El objeto de la propia norma. «Estas ayudas tienen por objeto…» o «El título III tiene por objeto…» es el de otra cosa.
_OBJETO_FUERTE = re.compile(
    rf"\b{_SUJETO_NORMA}\b[^.;:]{{0,60}}?\btienen?\s+(?:como|por)\s+(?:objeto|objetivo|finalidad)\b|"
    rf"(?:^|[.\s])(?:El|Es|Constituye(?:\s+el)?)\s+(?:objeto|finalidad|objetivo)\s+de\s+{_SUJETO_NORMA}\b|"
    rf"^(?:\d+\.\s+)?(?:La\s+ley|El\s+(?:real\s+)?decreto(?:-ley)?)\s+tiene\s+por\s+(?:objeto|finalidad)\b", re.I)
# «Mediante esta orden se aprueba…», «Este real decreto regula…»: vale si habla de lo que anuncia el título.
_OBJETO_VERBO = re.compile(
    rf"\b(?:Mediante|Por|En)\s+{_SUJETO_NORMA}(?:[- ]ley)?\s+se\s+(?:aprueban?|establecen?|regulan?|crean?|convocan?|conceden?|modifican?|fijan?|determinan?|adoptan?)\b|"
    rf"^(?:\d+\.\s+)?{_SUJETO_NORMA}(?:[- ]ley)?\s+(?:regula|establece|aprueba|fija|determina|desarrolla)\b", re.I)
_OBJETO_DEBIL = re.compile(
    r"(?<!que )(?<!cual )(?<!cuales )\b(?:se|por la presente se) (?:aprueban?|establecen?|regulan?|crean?|publican?|convocan?|conceden?|"
    r"declaran?|autorizan?|determinan?|fijan?|dispone|modifican?|prorrogan?)\b|^(?:Aprobar|Establecer|Convocar|Declarar|Conceder)\b|"
    r"\bquedan?\s+(?:modificad|redactad|fijad|aprobad)", re.I)
_TITULO_OBJETO = re.compile(r"^(?:Art[ií]culo|Art\.)\s+(?:1|[uú]nico|primero)\b.*\b(?:objeto|finalidad)\b", re.I)
# «Uno. El apartado 2 del artículo 5 queda redactado…»: el detalle de un cambio, no lo que hace la norma.
_RETOQUE = re.compile(
    r"^(?:(?:[^\W\d]{2,14}|\d+|[a-z])[.)]\s*)*(?:Se\s+(?:modifican?|a[nñ]aden?|introducen?|suprimen?|crean?|incorporan?|da|sustituyen?|derogan?|renumeran?)\s+)?"
    r"(?:nueva\s+redacci[oó]n\s+(?:al?|a\s+la)\s+)?(?:(?:el|la|los|las|un|una|al)\s+)?(?:(?:nuev[oa]s?|dos|tres|cuatro|cinco)\s+)*(?:p[aá]rrafos?|apartados?|art[ií]culos?|letras?|"
    r"disposici(?:[oó]n|ones)|n[uú]meros?|puntos?|subapartados?|anexos?|t[ií]tulos?|r[uú]bricas?|cap[ií]tulos?|ep[ií]grafes?|(?:primer|segundo|tercer|[uú]ltimo)\s+p[aá]rrafo)\b", re.I)
_DEFINICION = re.compile(r"^\W*(?:\w\)\s*)?(?:A\s+(?:los\s+)?efectos\s+de\b.{0,120}?\bse\s+(?:entiende|entender[aá])n?|Se\s+(?:entiende|entender[aá])n?)\b|»\s*(?:significa|:)", re.I)
# Coletilla que solo anuncia la lista o el texto que sigue: se corta (la cita sigue siendo literal y lleva «[…]»).
_COLETILLA = re.compile(
    r",?\s+(?:(?:que\s+est[aá]n?\s+|(?<!est[aá]n )(?<!est[aá] ))(?:integrad|compuest|formad)[oa]s?\s+por|que\s+(?:est[aá]n?|quedan?|se)\s+(?:integrad|compuest|formad|estructura|compone|recoge|incluye|indica|detalla|relaciona|transcribe|inserta|concreta|expres)[^,.;:]{0,60}|"
    r"(?:que|en\s+(?:los\s+que|los\s+cuales))\s+se\s+(?:integran|distribuir[aá]n?(?:\s+en\s+la\s+siguiente\s+forma)?)|"
    r"consistentes\s+en|distribuidas\s+de\s+la\s+siguiente\s+forma|(?<=,\s)que\s+ser[aá]n?\s+(?:el|los)\s+siguientes?|"
    r"(?:(?:y|que)\s+(?:queda(?:n|ndo)?\s+)?(?:redactad[oa]s?\s+)?|quedando\s+(?:redactad[oa]s?\s+)?)?(?:en\s+los\s+(?:siguientes\s+t[eé]rminos|t[eé]rminos\s+(?:siguientes|que\s+[^,.;:]{3,50}))|"
    r"(?:de|en)\s+la\s+(?:siguiente\s+(?:forma|manera)|(?:forma|manera)\s+siguiente)|como\s+sigue|del\s+siguiente\s+modo|"
    r"con\s+(?:el\s+siguiente\s+(?:contenido|texto|tenor(?:\s+literal)?)|la\s+siguiente\s+redacci[oó]n|arreglo\s+a\s+[^,.;:]{3,60}siguientes[^,.;:]{0,30}|las\s+siguientes\s+[^,.;:]{3,40})))\s*:$", re.I)
_OTRA_NORMA = re.compile(r"\bdel?\s+(?:la\s+|el\s+)?(?:Ley|Real\s+Decreto|Decreto|Orden|Reglamento|C[oó]digo|Estatuto|texto\s+refundido)\b")
# «Este Programa» es la propia norma solo si su título habla de un programa; si no, es algo que la norma contiene.
_UN_PROGRAMA = re.compile(r"\b(?:este|presente)\s+programa\b", re.I)
MIN_AFINIDAD = 0.35   # parte del título que tiene que nombrar un artículo para tomarlo como lo principal
# «Aprobación del modelo 430.», «Concesión de un crédito…»: un artículo titulado así que va de lo del título es el principal.
_TITULO_ACTO = re.compile(r"^(?:Aprobaci[oó]n|Creaci[oó]n|Concesi[oó]n|Establecimiento|Fijaci[oó]n|Convocatoria|Autorizaci[oó]n|Reconocimiento)\b", re.I)
MAX_ARTICULOS_POCOS = 3  # con tan pocos artículos, el primero ya dice buena parte de lo que hace la norma
MAX_PRINCIPAL = 8     # artículos entre los que se busca
_TITULO_TRATADO = re.compile(r"^(?:Acuerdo|Convenio|Tratado|Protocolo|Instrumento|Enmiendas?|Canje|Memorando|Estatutos)\b", re.I)
MIN_VENTAJA = 0.25    # y cuánto más que el primero, que es el que manda si no hay uno claramente mejor


# Al quitar los dos puntos, la frase no dice nada: «…esta resolución tiene por objeto», «…queda modificado del modo
# siguiente», o se queda a medias antes de la medida: «los precios … serán», «…están integrados», «…consistentes».
_COLGADA = re.compile(r"\b(?:por\s+objeto|(?:del?|la)\s+(?:modo|forma)\s+siguiente|ser[aá]n?|son|es|"
                      r"integrad[oa]s(?:\s+por)?|integran(?:\s+por)?|consistentes|ser[aá]n?\s+l[oa]s\s+indicad[oa]s\s+a\s+continuaci[oó]n|distribuidas|distribuir[aá]n?)$", re.I)


# «…están integrados por:», «…se integran:»: solo enumera las partes; lo que sigue es el detalle de una, no la medida.
_SOLO_PARTES = re.compile(r"\b(?:integrad[oa]s\s+por|se\s+integran(?:\s+por)?)\s*:$", re.I)


def _fila_sin_dos_puntos(lista, i, pos=0, cortar=False):
    """`fila()`, pero una cita que acaba en «:» anuncia lo que sigue y no lo dice: se le quita la coletilla («… en los
    siguientes términos:») o, si no la hay, no vale. Con `cortar`, basta con quitarle los dos puntos (lleva «[…]»)."""
    r = fila(lista, i, pos)
    if not r or not r["cita"].endswith(":"):
        return r
    corta = _COLETILLA.sub("", r["cita"])
    if corta == r["cita"]:
        if not cortar:
            return None
        corta = re.sub(r"(?:,?\s+y)?,?\s+(?:en\s+(?:particular|concreto)|a|de|para|con|en|los\s+siguientes|las\s+siguientes)$", "",
                       corta[:-1].rstrip()).rstrip(" ,;")
    return {**r, "cita": corta, "truncada": True} if len(corta) >= 40 and not _COLGADA.search(corta) else None


def _contenido(lista, i, citados, excluir=()):
    p = lista[i]
    return (i not in citados and i + 1 not in excluir and es_sustancial(p) and not _FIRMA.match(p) and not _subtitulo(lista, i) and titulo_de_unidad(p) is None
            and not _DEFINICION.search(p) and not _AMBITO.search(p) and not _VERBAL_VIGOR.search(p) and not _RETOQUE.match(_ETIQUETA.sub("", p)))


def articulo_principal(lista, inicio, titulo, citados=()):
    """La unidad (artículo) que trata de lo que anuncia el título oficial, o None si ninguna destaca. En igualdad, la
    primera. Se miran su título y, con menos peso, su primer párrafo. Solo entre los primeros: en una ley larga, un
    artículo tardío que repite palabras del título trata de un detalle."""
    if _TITULO_TRATADO.match(titulo or ""):
        return None  # el título de un tratado nombra a las partes, no la materia
    materia = materia_del_titulo(titulo)
    mejor, nota_mejor, primera, primer_articulo = None, 0.0, None, None
    for u in unidades(lista, inicio, citados)[:MAX_PRINCIPAL]:
        i, nombre, dentro = u
        if _DISPOSICION.match(lista[i]) or not dentro:
            continue
        primero = next((lista[j][:CAP_CITA] for j in dentro if len(lista[j]) >= 60 and j not in citados), "")
        nota = max(afinidad(materia, nombre), (0.7 if nombre else 1) * afinidad(materia, primero))
        if nota >= MIN_AFINIDAD and _TITULO_ACTO.match(nombre):
            nota += MIN_VENTAJA  # «Aprobación del Reglamento», «Concesión de la ayuda»: el acto que da sentido a la norma
        if primera is None:
            primera, primer_articulo = nota, u
        if nota > nota_mejor + 1e-9:
            mejor, nota_mejor = u, nota
    if mejor is None or nota_mejor < MIN_AFINIDAD:
        return None
    if mejor[1].startswith("Modificaci") and primer_articulo[1].startswith("Modificaci"):
        return primer_articulo  # si cambia varias normas, la primera: ninguna es «la» principal
    return mejor if nota_mejor == primera or nota_mejor >= primera + MIN_VENTAJA else None


def fila_que(lista, inicio, formula, excluir=(), titulo=None, citados=None, principal=None):
    """Lo que hace la norma, por orden: su artículo «Objeto»; la frase en que dice cuál es su objeto; el artículo que
    trata de lo que anuncia el título; el primer párrafo tras «resuelve:»; una frase que apruebe, regule… lo que
    anuncia el título; el objeto dicho en el preámbulo; el título del primer artículo; el retoque de una norma de un solo
    artículo; el título del artículo principal, o del primero si hay muy pocos. Si nada encaja, None."""
    citados = parrafos_citados(lista) if citados is None else citados
    materia = materia_del_titulo(titulo)
    ini = inicio_articulado(lista, inicio, formula)
    fin = next((i for i in range(ini + 1, len(lista)) if _ANEXO.match(lista[i]) and len(lista[i]) <= 200 and i not in citados), len(lista))

    def encaja(r, minimo=MIN_AFINIDAD):
        return r and (not materia or afinidad(materia, r["cita"]) >= minimo)

    # 1. Párrafo que sigue a «Artículo 1. Objeto.» / «Artículo único. Objeto.»
    for i in range(ini, fin - 1):
        if i not in citados and _TITULO_OBJETO.match(lista[i]) and len(lista[i]) <= 160:
            for j in range(i + 1, min(i + 3, fin)):
                if len(lista[j]) >= 30 and not es_encabezado(lista[j]) and not _VERBAL_VIGOR.search(lista[j]):
                    r = _objeto(lista, j, 0, materia)
                    if r:
                        return r
                    break
            break
    # 2. La norma dice cuál es su objeto: «Este real decreto tiene por objeto…»
    r = _objeto_propio(lista, range(ini, fin), citados, materia)
    if r:
        return r
    # 3. El artículo que trata de lo que anuncia el título
    if principal:
        anuncio, reserva = False, None
        for j in principal[2]:
            if not _contenido(lista, j, citados, excluir):
                anuncio = anuncio or (j not in citados and lista[j].endswith(":"))
                continue
            r = _fila_sin_dos_puntos(lista, j)
            if r and re.search(r"\bmodific", r["cita"]) and principal[1].startswith("Modificaci") and (t := _fila_titulo(lista, principal)):
                return t  # «Modificación del Reglamento X» dice lo mismo que «El Reglamento X queda modificado como sigue:», entero
            if r and (not anuncio or (encaja(r) and _VERBO_PRINCIPAL.search(r["cita"]))):
                return r  # el primer párrafo, o el punto de la lista que habla de lo que anuncia el título
            if not r and _SOLO_PARTES.search(lista[j]):
                return None
            if not r:
                anuncio, reserva = True, reserva or _fila_sin_dos_puntos(lista, j, cortar=True)
                if encaja(reserva) and _OBJETO_DEBIL.search(reserva["cita"]):
                    return reserva  # «se aprueban los siguientes modelos:» ya dice lo que hace la norma
        if encaja(reserva):
            return reserva
    # 4. Resoluciones y órdenes: primer párrafo con contenido tras «resuelve:» / «dispongo:»
    if formula:
        en_ambito = False
        for i in range(ini, fin):
            if _DISPOSICION.match(lista[i]) or _FIRMA.match(lista[i]):
                break
            if es_encabezado(lista[i]) or titulo_de_unidad(lista[i]) is not None:
                en_ambito = bool(_TITULO_AMBITO.search(lista[i]))
            # Se salta lo que ya es «A quién» (ámbito de aplicación): no repetir la misma idea en dos filas.
            elif not en_ambito and _contenido(lista, i, citados, excluir):
                r = _fila_sin_dos_puntos(lista, i) or _fila_sin_dos_puntos(lista, i, cortar=True)
                if encaja(r, 0.01):
                    return r
                break  # el primero no vale: los siguientes son detalle
    # 5. Verbo dispositivo en la parte que manda, si habla de lo que anuncia el título
    for i in [j for u in unidades(lista, ini, citados) if not _DISPOSICION.match(lista[u[0]]) for j in u[2]]:
        m = _OBJETO_VERBO.search(lista[i]) or _OBJETO_DEBIL.search(lista[i])
        if m and len(lista[i]) >= 40 and _contenido(lista, i, citados, excluir):
            r = _fila_sin_dos_puntos(lista, i, m.start())
            if encaja(r):
                return r
    # 6. El objeto que la norma declara en su preámbulo
    r = _objeto_propio(lista, range(0, ini), citados, materia)
    if r:
        return r
    # 7. El título del primer artículo, si dice qué norma cambia o aprueba («Modificación del Reglamento…»)
    for u in unidades(lista, ini, citados)[:1]:
        if (r := _fila_titulo(lista, u)) and encaja(r):
            return r
    # 8. Una norma de un solo artículo que retoca otra: el retoque es lo que hace, si dice en qué norma
    articulos = [u for u in unidades(lista, ini, citados) if not _DISPOSICION.match(lista[u[0]])]
    if len([u for u in articulos if re.match(r"Art", lista[u[0]])]) == 1:
        for j in articulos[-1][2][:2]:
            if j not in citados and es_sustancial(lista[j]) and _RETOQUE.match(lista[j]) and _OTRA_NORMA.search(lista[j]):
                return _fila_sin_dos_puntos(lista, j)
    # 9. El título del artículo principal, o el del primero si la norma tiene muy pocos y son, por tanto, lo que hace
    numerados = [u for u in articulos if u[1] and re.match(r"Art", lista[u[0]])]
    if principal or 1 <= len(numerados) <= MAX_ARTICULOS_POCOS:
        return _fila_titulo(lista, principal or numerados[0])
    return None


def _fila_titulo(lista, unidad):
    """El título de un artículo como cita, sin la etiqueta «Artículo 1.», o None si es demasiado corto para decir algo."""
    i, nombre, _ = unidad
    if len(nombre) < 40 or not nombre[0].isupper():
        return None
    corta = nombre if len(nombre) <= CAP_CITA else nombre[:nombre.rfind(" ", 0, CAP_CITA)]
    return {"cita": corta, "parrafo": i + 1, "truncada": corta != nombre}


def _objeto(lista, i, pos, materia):
    """La frase del objeto. Si solo anuncia una lista («tiene por objeto:»), se corta en los dos puntos cuando ya dice de
    qué trata la norma; si no, vale el primer punto de la lista que lo diga."""
    r = _fila_sin_dos_puntos(lista, i, pos)
    if r:
        return r
    r = _fila_sin_dos_puntos(lista, i, pos, cortar=True)
    if r and len([x for x in _raices(_OBJETO_FUERTE.sub("", r["cita"])) if x not in ("objeto", "finali", "tiene", "siguie")]) >= 3:
        return r
    if i + 1 < len(lista) and materia:
        punto = _fila_sin_dos_puntos(lista, i + 1)
        if punto and len(punto["cita"]) >= 40 and afinidad(materia, punto["cita"]) >= MIN_AFINIDAD:
            return punto
    return None


def _objeto_propio(lista, indices, citados, materia):
    for i in indices:
        if i in citados or _VERBAL_VIGOR.search(lista[i]):
            continue
        m = _OBJETO_FUERTE.search(lista[i])
        if m:
            r = _objeto(lista, i, m.start(), materia)
            if r:
                return r
    return None


# Las resoluciones de precios del tabaco solo dicen qué hacen en la frase del preámbulo que las introduce: «… se publican
# los precios de venta al público … de determinadas labores de tabaco …». La cita empieza ahí, a mitad de frase (la
# única que puede empezar en minúscula: `fila()` las descarta).
_PRECIOS_TABACO = re.compile(r"\bse\s+publican\s+los\s+precios\s+de\s+venta\s+al\s+p[uú]blico\b[^.;:]{0,30}"
                             r"(?:\([A-Z]+\)\s+)?de\s+determinadas\s+labores\s+de\s+tabaco\b", re.I)


def fila_precios_tabaco(lista):
    """El «Qué» de una resolución de precios del tabaco, o None si el texto no lo dice así."""
    for i, p in enumerate(lista[:5]):
        m = _PRECIOS_TABACO.search(p)
        if m:
            fin = next(b for a, b in frases(p) if a <= m.start() < b)
            cita = p[m.start():fin].strip()
            return {"cita": cita, "parrafo": i + 1, "truncada": False} if len(cita) <= CAP_CITA else None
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


# «…entrará en vigor el 1 de julio, excepto:»: la fecha está antes del anuncio de excepciones o de a qué se aplica. El
# anuncio se conserva («…, excepto […]», para que se vea que las hay) y se quita solo lo que sigue.
_COLA_CUANDO = re.compile(r"(,\s*(?:excepto|salvo|sin\s+perjuicio(?:\s+de)?|con\s+las\s+siguientes\s+excepciones)\b(?=[^,.:]*:$)|"
                          r"\s+y\s+se\s+aplicar[aá]\s+por\s+primera\s+vez\b(?=[^:]*:$)).*$", re.I)


def fila_cuando(lista, inicio, citados=()):
    """Primer párrafo de la parte que manda donde la propia norma dice cuándo entra en vigor / surte efectos
    (no el texto citado de la norma que modifica: `citados`). Una frase que acaba en «:» se corta tras el anuncio de excepciones
    o de aplicación; si no lo tiene, no dice cuándo y se sigue buscando."""
    for i in range(inicio, len(lista)):
        p = lista[i]
        if len(p) < resumir.MIN_PARRAFO_VIGENCIA or p.startswith("«") or i in citados:
            continue
        if not (resumir._VIGOR.search(p) or _VERBAL_VIGOR.search(p)):
            continue
        for a, b in frases(p):
            m = _VERBAL_VIGOR.search(p, a, b)
            if m and sujeto_propio(p[a:m.start()], m.group(0)):
                r = fila(lista, i, m.start())
                if r and r["cita"].endswith(":"):
                    corta = _COLA_CUANDO.sub(r"\1", r["cita"])
                    r = {**r, "cita": corta, "truncada": True} if corta != r["cita"] else None
                if r:
                    return r
    return None


# ---------- Cuánto ----------

_NUM = r"(?<![\w/.,])\d{1,3}(?:[.   ]\d{3})+(?:,\d+)?|(?<![\w/.,])\d+(?:[.,]\d+)?"
_UNIDAD = (r"(?:(?:cts?\.?|c[eé]ntimos?)\s*(?:de\s+)?(?:€|euros?)(?:\s*/\s*[A-Za-zñáéíóú]+)?"
           r"|(?:(?:mil(?:lones)?|millón|miles)\s+(?:de\s+)?)?(?:€|euros?\b)(?:\s*/\s*[A-Za-zñáéíóú]+)?"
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


# El importe es lo que está en juego si la frase o el título del artículo lo dicen; una cifra suelta (el 25 % del capital
# que define quién controla una empresa, el 60 % de los votos, una multa) no lo es.
_TITULO_DINERO = re.compile(
    r"\b(?:cuant[ií]as?|importes?|financiaci[oó]n|dotaci[oó]n|cr[eé]ditos?|presupuest\w*|precios?|tarifas?|c[aá]nones|canon|"
    r"retribuci\w+|remuneraci\w+|indemnizaci\w+|cuotas?|tipos?\s+(?:de\s+gravamen|impositivos?)|l[ií]mite\w*\s+de\s+gasto)\b", re.I)
_DINERO_PEGADO = re.compile(
    r"\b(?:importe|cuant[ií]a|dotaci[oó]n|cr[eé]dito|suplemento|presupuesto|coste|gasto|subvenci[oó]n|subvenciones|ayudas?|pr[eé]stamo|remuneraci[oó]n|retribuci[oó]n|indemnizaci[oó]n|contribuci[oó]n|"
    r"aportaci[oó]n|aportar[aá]n?|precio|financiaci[oó]n|valor\s+estimado|cantidad)\b[^.;:]{0,140}$", re.I)
_NO_EN_JUEGO = re.compile(r"\b(?:multas?|sanci(?:[oó]n|ones)|sancionar\w*|infracci(?:[oó]n|ones)|fianzas?|garant[ií]as?\s+(?:provisional|definitiva)|anticip\w+|sobre\s+(?:el|un)\s+importe|"
                          r"subcontrat\w+|contrat(?:os?\s+menor|aci[oó]n)|superior(?:es)?\s+al?|super(?:ar|e)\w*|exced\w+|inferior(?:es)?\s+al?|capital\s+social|al\s+menos|como\s+m[ií]nimo|en\s+ning[uú]n\s+caso|auditor\w*|cuenta\s+justificativa)\b", re.I)


# Un porcentaje solo dice «cuánto» si algo sube, baja, se descuenta o se grava en esa medida.
_CAMBIO = re.compile(r"\b(?:revaloriz\w+|increment\w+|aument\w+|reduc\w+|rebaj\w+|descuento\w*|bonific\w+|deduc\w+|tipo\s+(?:de\s+(?:gravamen|inter[eé]s|cotizaci[oó]n)|impositivo|reducido|general)|"
                     r"gravamen|inter[eé]s|subir[aá]n?|actualiz\w+)\b", re.I)
# Un porcentaje de la Agenda 2030 o de los Objetivos de Desarrollo Sostenible es una meta a alcanzar, no una medida.
# («Agenda 2030» dentro del nombre de un ministerio, «Consumo y Agenda 2030», no convierte la cifra en una meta)
_META = re.compile(r"\b(?:(?<!Consumo y )(?<!Sociales y )Agenda\s+2030|Objetivos\s+de\s+Desarrollo\s+Sostenible|(?-i:ODS))\b", re.I)
_TITULO_CUANTIA = re.compile(r"\b(?:cuant[ií]as?|importes?|tipos?\s+(?:de\s+gravamen|impositivos?))\b", re.I)
# La norma entera va de dinero, según su título; en las demás, un importe suelto es un detalle.
_NORMA_DE_DINERO = re.compile(
    r"\b(?:subvenci\w+|ayudas?|becas?|cr[eé]ditos?\s+extraordinari\w+|suplementos?\s+de\s+cr[eé]dito|operaciones\s+de\s+cr[eé]dito|presupuest\w+|precios?|tarifas?|retribu\w+|remunera\w+|pr[eé]stamos?|avales|aportaci\w+|"
    r"dotaci\w+|importes?|cuant[ií]as?|tasas?|c[aá]non|canon|peajes?|arancel|indemnizaci\w+|endeudamiento|premios?)\b", re.I)
MAX_UNIDADES_BREVE = 12  # una norma con pocos artículos: el importe que menciona es el suyo


_PALABRA_IMPORTE = r"(?:importe|precio|cuant[ií]a|dotaci[oó]n|cantidad|presupuesto|cr[eé]ditos?|financiaci[oó]n|coste)"
_DICE_TOTAL = re.compile(rf"\b{_PALABRA_IMPORTE}\s+(?:\w+\s+)?(?:total|global|m[aá]xim[oa])\b[^.;:]{{0,140}}$|\btotal\s+(?:de|asciende\s+a)?\s*$", re.I)
_VERBO_IMPORTE = re.compile(r"\b(?:asciend\w+|ascender\w*|aportar[aá]n?|percibir[aá]n?|abonar[aá]n?|destinar[aá]n?|compromete\w*)\b", re.I)
_ESTADO_DE_GASTOS = re.compile(r"\bestados? de gastos\b|\bse aprueban cr[eé]ditos\b", re.I)
_TITULO_PRESUPUESTOS = re.compile(r"^(?!.*\b(?:cr[eé]dito|modific)).*\bpresupuestos? (?:general\w*|de la comunidad)", re.I)


def _valor(p, par):
    """Euros de un importe en cifras («2,1 millones de euros») o en letra seguido de las cifras («diez mil euros
    (10.000 €)»); None si no se puede saber."""
    m = re.match(_NUM, p[par[0]:par[1]]) or re.match(rf"\s*\(\s*({_NUM})", p[par[1]:])
    if not m:
        letra = [n for n in resumir.numeros_con_letra(p[par[0]:par[1]]) if re.fullmatch(r"\d+", str(n))]
        return float(letra[0]) if len(letra) == 1 else None
    cifras = re.sub(r"\.(?=\d{1,2}$)", ",", m.group(m.lastindex or 0))  # «1.5 millones»: punto decimal, no de miles
    v = float(re.sub(r"[^\d,]", "", cifras).replace(",", "."))
    resto = p[par[0] + m.end():par[1]].lower() if not m.lastindex else ""
    return v * (1e6 if re.match(r"\s*mill", resto) else 1e3 if re.match(r"\s*mil", resto) else 1)


def fila_cuanto(lista, inicio, excluir=(), que=None, principal=None, titulo=None, citados=()):
    """El importe de lo que decide la norma, solo si hay indicios de que lo es; si no, None. Por orden:

    0. en una ley de presupuestos, el mayor estado de gastos;
    1. el que está en la propia cita de «Qué»;
    2. el del artículo que trata de lo que anuncia el título (`principal`), en una frase que también hable de ello (si es
       un porcentaje, que diga que algo sube, baja, se descuenta o se grava; si hay varios importes, el que los resume);
    3. si la norma va de dinero según su título, o es breve: el importe de la frase o del artículo que dice que lo es
       (cuantía, crédito, precio…), siempre que sea el total y no uno de varios.

    `excluir`: índices (0-based) de párrafos que no cuentan (convenios modelo)."""
    def hacer(i, par):
        importe = lista[i][par[0]:par[1]]
        r = fila(lista, i, par[0], importe=importe)
        if not r or importe not in r["cita"]:  # frase larga o importe en letra: la cita se alarga para que quepa entero
            r = fila(lista, i, par[0], cap=CAP_CITA * 3 // 2, importe=importe)
        if r and (t := tipo_importe(lista[i], par[0])):
            r["tipo_importe"] = t
        return r if r and r["importe"] in r["cita"] else None

    def es_porcentaje(i, par):
        return bool(_UNIDAD_PORCENTAJE.search(lista[i][par[0]:par[1]]))

    def es_meta(i, par):  # la frase entera: la cita recortada puede dejar fuera dónde lo dice
        return any(a <= par[0] < b and bool(_META.search(lista[i][a:b])) for a, b in frases(lista[i]))

    propias = unidades(lista, inicio, citados)
    if _TITULO_PRESUPUESTOS.search(titulo or ""):
        # Una ley de presupuestos aprueba varios estados de gastos (el del Gobierno, el del Parlamento…): el mayor
        mayores = [(v, -j, par) for _, _, dentro in propias for j in dentro if j not in citados and _ESTADO_DE_GASTOS.search(lista[j])
                   for par in importes(lista[j]) if not es_porcentaje(j, par) and (v := _valor(lista[j], par))]
        if mayores:
            _, j, par = max(mayores)
            return hacer(-j, par)
    if que:
        i = que["parrafo"] - 1
        a = lista[i].find(que["cita"])
        for par in importes(lista[i]) if i not in excluir and a >= 0 else ():
            entero = par[1] <= a + len(que["cita"]) or (que["truncada"] and par[0] < a + len(que["cita"]))
            if (a <= par[0] and entero and not _NO_EN_JUEGO.search(que["cita"])
                    and (not es_porcentaje(i, par) or (not es_meta(i, par) and (_CAMBIO.search(que["cita"]) or _TITULO_CUANTIA.search(que["cita"]))))):
                if r := hacer(i, par):
                    return r
    materia = materia_del_titulo(titulo)
    candidatos, valores = [], []
    for i in principal[2] if principal else ():
        if i in excluir or i in citados or i < inicio:
            continue
        for par in importes(lista[i]):
            frase, _ = cita_en(lista[i], par[0])
            if not es_porcentaje(i, par) and not _NO_EN_JUEGO.search(frase):
                valores.append((_valor(lista[i], par), i))
            if (afinidad(materia, frase) >= MIN_AFINIDAD and not _NO_EN_JUEGO.search(frase)
                    and (not es_porcentaje(i, par) or (_CAMBIO.search(frase) and not es_meta(i, par)))):
                candidatos.append((i, par, _valor(lista[i], par), bool(_DICE_TOTAL.search(lista[i][:par[0]]))))
    if candidatos:
        i, par, *_ = candidatos[0]
        if not es_porcentaje(i, par):
            euros = [c for c in candidatos if not es_porcentaje(c[0], c[1])]
            i, par = _el_que_resume(lista, euros, valores, False) or (None, None)
        if par and (r := hacer(i, par)):
            return r
    breve = len(propias) <= MAX_UNIDADES_BREVE
    if titulo and not breve and not _NORMA_DE_DINERO.search(titulo):
        return None
    dinero_en_titulo = not titulo or bool(_NORMA_DE_DINERO.search(titulo))
    ayuda = bool(re.search(r"subvenci|ayuda|pr[eé]stamo|beca", titulo or "", re.I))
    # En una ayuda, primero el artículo titulado «Cuantía», «Financiación»…: antes de él solo hay topes de gastos
    if ayuda:
        propias = sorted(propias, key=lambda u: not _TITULO_DINERO.search(u[1]))
    for porcentajes in (False, True):
        primero = None
        for k, nombre, dentro in propias:
            if porcentajes and not _TITULO_CUANTIA.search(nombre):
                continue
            # El porcentaje de una disposición es un detalle si la norma, por su título, no va de dinero
            if porcentajes and not dinero_en_titulo and _DISPOSICION.match(lista[k]):
                continue
            candidatos, valores = [], []  # valores: (euros, párrafo) de todos los importes del artículo
            for n, j in enumerate(dentro):
                if j in excluir or (j in citados and not (breve and dinero_en_titulo)):  # al modificar una ayuda, la cifra nueva va entre comillas
                    continue
                for par in importes(lista[j]):
                    frase = cita_en(lista[j], par[0])[0]
                    if es_porcentaje(j, par) != porcentajes or _NO_EN_JUEGO.search(frase) or (porcentajes and (not _CAMBIO.search(frase) or es_meta(j, par))):
                        continue
                    valor = _valor(lista[j], par)
                    valores.append((valor, j))
                    antes = lista[j][:par[0]]
                    if ((_DINERO_PEGADO.search(antes) or (n == 0 and _TITULO_DINERO.search(nombre)))
                            and (porcentajes or _VERBO_PRINCIPAL.search(frase) or _VERBO_IMPORTE.search(frase))):
                        candidatos.append((j, par, valor, bool(_DICE_TOTAL.search(antes))))
            elegido = _el_que_resume(lista, candidatos, valores, porcentajes)
            if elegido and primero and _valor(lista[elegido[0]], elegido[1]) != _valor(lista[primero[0]], primero[1]):
                return None  # dos artículos dan cada uno su importe: ninguno es «el» de la norma
            if elegido and (ayuda or not titulo or _DICE_TOTAL.search(lista[elegido[0]][:elegido[1][0]])) and (r := hacer(*elegido)):
                return r
            if elegido:
                primero = primero or elegido
            elif candidatos:
                return None  # el artículo da varios importes y ninguno resume la norma
        if primero:
            return hacer(*primero)
    return None


_DESGLOSE = re.compile(r"\b(?:de\s+l[oa]s\s+(?:que|cuales)|distribu\w+|desglos\w+|correspond\w+|de\s+ellos|(?:mes|mensual\w*)\b.{0,40}\b(?:año|anual\w*))\b", re.I)


# «El importe máximo de la subvención a la Asociación X será de…»: si hay más importes, es el de una sola entidad
_PARA_UNO = re.compile(r"\b(?i:subvenci[oó]n|ayuda|aportaci[oó]n)\s+(?:a|al|para)\s+(?:la\s+|el\s+)?[A-ZÁÉÍÓÚ][^.;:]*$")


def _el_que_resume(lista, candidatos, valores, porcentajes):
    """De los importes de un artículo, el que dice cuánto en conjunto: el único, el que se llama total o máximo (si solo
    hay uno así y es el mayor) o el primero si los demás son su desglose. None si son varios sueltos (uno por entidad)."""
    if not candidatos:
        return None
    varios = len({v for v, _ in valores}) > 1
    totales = [c for c in candidatos if c[3] and not (varios and _PARA_UNO.search(lista[c[0]][:c[1][0]]))]
    mayor = max((v for v, _ in valores if v), default=0)
    if totales and len({c[2] for c in totales}) == 1 and (totales[0][2] or 0) >= mayor:
        return totales[0][:2]
    j, par, valor, _ = candidatos[0]
    otros = {(v, k) for v, k in valores if v != valor}
    if porcentajes or not otros or (all(k == j for _, k in otros) and _DESGLOSE.search(lista[j][par[0]:])):
        return j, par
    suma = sum(v or 0 for v in {v for v, _ in otros})
    return (j, par) if valor and abs(suma - valor) <= valor * 0.01 else None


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

def extraer(norma, texto, titulo=None):
    """Las cinco filas de una norma (None si no hay evidencia) a partir de su texto oficial.

    `titulo`: el título oficial, para reconocer el artículo que trata de lo que anuncia la norma."""
    lista = resumir.parrafos(texto)
    inicio, formula = inicio_dispositivo(lista)
    a_quien = fila_a_quien(lista, inicio, norma)
    excluir = {a_quien["parrafo"]} if a_quien and "parrafo" in a_quien else set()
    citados = parrafos_citados(lista)
    cuando = fila_cuando(lista, inicio, citados)
    vigor_ajeno = {i for i in citados if _VERBAL_VIGOR.search(lista[i])}  # la entrada en vigor de otra norma tampoco es un plazo
    ini_cp, modelo = inicio_cuanto_plazo(lista, inicio), parrafos_modelo(lista)
    ini_art = inicio_articulado(lista, inicio, formula)
    principal = articulo_principal(lista, ini_art, titulo, citados) if titulo else None
    que = fila_que(lista, inicio, formula, excluir, titulo, citados, principal) or fila_precios_tabaco(lista)
    if que and re.sub("[ºª]", "", que["cita"]).isupper():
        que = None  # el título repetido en mayúsculas al empezar el texto (acuerdos internacionales) no añade nada
    if que and titulo and _UN_PROGRAMA.search(que["cita"]) and not re.search(r"\bprograma", titulo, re.I):
        que = None  # es el objeto de un programa que la norma contiene, no el de la norma: sin fila, no se busca otra (y sin «Qué» puede caer todo el bloque)
    if a_quien and que and a_quien.get("parrafo") and a_quien["parrafo"] == que.get("parrafo"):
        # «A quién» repetía el párrafo de «Qué»: no dice nada nuevo (queda, si acaso, la clasificación ya hecha)
        a_quien = {"clasificado": a_quien["clasificado"]} if a_quien.get("clasificado") else None
    return {
        "que": que,
        "a_quien": a_quien,
        "cuando": cuando,
        "cuanto": fila_cuanto(lista, max(ini_art, ini_cp), modelo, que, principal, titulo, citados),
        "plazo": fila_plazo(lista, ini_cp, cuando, modelo | vigor_ajeno),
    }


def cita_literal(texto, f):
    """¿La cita es subcadena del párrafo que dice (y, por tanto, del texto), normalizando espacios?"""
    lista = resumir.parrafos(texto)
    n = f.get("parrafo") or 0
    if not (1 <= n <= len(lista)):
        return False
    return normalizar_espacios(f["cita"]) in normalizar_espacios(lista[n - 1])


# ---------- Lo que se guarda y se publica ----------

def se_publica(filas):
    """¿Bastan estas filas con cita para el bloque? Dos si una es «Qué» (se sabe qué hace la norma); si no, tres."""
    return len(filas) >= (MIN_FILAS_CON_QUE if "que" in filas else MIN_FILAS)


def capa1(norma, texto):
    """Campo «capa1» de una norma: {fila: {"cita", "parrafo", "truncada"}} (Cuánto, además, el "importe" literal que
    muestra la ficha) solo con las filas que tienen cita,
    o None si no se publica: texto corto, sentencia o decisión de un tribunal, corrección de errores,
    o sin filas suficientes (`se_publica`). `A quién` cuenta solo si viene de un encabezado de ámbito."""
    norma = norma or {}
    if len(texto or "") < MIN_TEXTO or norma.get("tribunal") or (norma.get("rango") or "").startswith("Corrección"):
        return None
    filas = extraer(None, texto, norma.get("titulo"))  # sin norma: nada de «clasificado» (no es cita)
    res = {k: {"cita": f["cita"], "parrafo": f["parrafo"], "truncada": f["truncada"],
               **({"importe": f["importe"], **({"tipo_importe": f["tipo_importe"]} if f.get("tipo_importe") else {})}
                  if k == "cuanto" and f.get("importe") and f["importe"] in f["cita"] else {})}  # trozo literal de la cita (si la cita recortada lo deja fuera, no se guarda)
           for k in FILAS if (f := filas.get(k)) and len(f.get("cita") or "") >= MIN_CITA}
    return res if se_publica(res) else None
