"""Lo que la norma encarga: frases CANDIDATAS a encargo con plazo (paso 1, sin IA).

Recorre las leyes estatales (Ley, Ley Orgánica, Real Decreto-ley) con el texto ya guardado en
datos/crudo/normas/ y saca, por reglas, las frases que:
  - "plazo": tienen un plazo («en el plazo de seis meses»), un responsable (Gobierno, Ministerio…)
    y un verbo de encargo en futuro («aprobará», «remitirá»…).
  - "habilitacion": «Se habilita/autoriza al Gobierno… para dictar…» sin plazo.
Son candidatas, no hechos: hay que revisarlas antes de publicarlas.

Uso: python -m boe.encargos   (escribe datos/encargos_candidatos.json)
"""

import calendar
import hashlib
import json
import re
from datetime import date, timedelta
from collections import Counter
from pathlib import Path

from boe import guardar

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_NORMAS = RAIZ / "datos" / "normas"
CARPETA_XML = RAIZ / "datos" / "crudo" / "normas"
SALIDA = RAIZ / "datos" / "encargos_candidatos.json"
REVISADOS = RAIZ / "datos" / "encargos_revisados.json"
RANGOS = {"Ley", "Ley Orgánica", "Real Decreto-ley"}

_NUM = (r"(?:\d+(?:\s*\([^)]{1,25}\))?|(?:un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|quince|"
        r"veinte|veinticuatro|treinta|cuarenta|cuarenta\s+y\s+cinco|cincuenta|sesenta|noventa|ciento\s+veinte|"
        r"ciento\s+ochenta|dieciocho|veintiuno|veintiuna)(?:\s+y\s+(?:un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve))?)")
_PLAZO = re.compile(
    rf"(?:en|dentro\s+d(?:el|e))\s+(?:el|un)\s+(?:plazo|t[ée]rmino)\s+(?:m[áa]ximo\s+)?de\s+({_NUM}\s+"
    r"(?:d[íi]as?|semanas?|mes(?:es)?|a[ñn]os?)(?:\s+(?:naturales|h[áa]biles))?)", re.IGNORECASE)
_PLAZO_TRANSCURRIDO = re.compile(
    rf"\btranscurrid[oa]s\s+({_NUM}\s+(?:d[íi]as?|semanas?|mes(?:es)?|a[ñn]os?)(?:\s+(?:naturales|h[áa]biles))?)(?=\s+desde\b)",
    re.IGNORECASE)
_DESDE = re.compile(r"\b(?:a\s+partir\s+d(?:e|el)|desde|contados?\s+(?:a\s+partir\s+de|desde))\s+(.+)", re.IGNORECASE)
_RESPONSABLE = re.compile(
    r"\bGobierno\b|Consejo\s+de\s+Ministros|\bMinisterio\b|\bMinistr[oa]s?\b|persona\s+titular\s+d(?:el|e\s+los)\s+"
    r"(?:Ministerio|Departamento)|Administraci[óo]n\s+General\s+del\s+Estado|Direcci[óo]n\s+General\b|"
    r"Secretar[íi]a\s+(?:de\s+Estado|General)\b|Subsecretar[íi]a\b", re.IGNORECASE)
_INSTRUMENTO_ESTATAL = re.compile(
    r"\bmediante\s+(?:orden\s+ministerial|real\s+decreto|acuerdo\s+del\s+Consejo\s+de\s+Ministros)|"
    r"\bacuerdo\s+(?:del|de)\s+Consejo\s+de\s+Ministros\b[^.]*?\bdeber[áa]n?\s+adoptarse", re.IGNORECASE)
_LISTA_VERBOS = (
    "aprobar", "presentar", "remitir", "regular", "desarrollar", "elaborar", "dictar", "crear", "modificar",
    "establecer", "constituir", "publicar", "adaptar", "adoptar", "impulsar", "proponer", "promover", "revisar",
    "actualizar", "determinar", "convocar", "informar", "evaluar", "licitar", "ejecutar", "reglamentar", "someter",
    "enviar", "incorporar")
_VERBOS = "|".join(_LISTA_VERBOS)  # única lista: _ENCARGO se construye a partir de ella
_ENCARGO = re.compile(
    rf"\b(?:{_VERBOS})[áa]n?\b|"
    r"\bproceder[áa]n?\s+a\b|"
    rf"\bdeber[áa]n?\s+(?:{_VERBOS})\w*|"
    r"\bse\s+(?:habilita|autoriza|faculta)n?\b[^.]*\bpara\b", re.IGNORECASE)
_HABILITACION = re.compile(
    r"\bse\s+(?:habilita|autoriza|faculta)\s+(?:expresamente\s+)?(?:al\s+Gobierno|al\s+Consejo\s+de\s+Ministros|"
    r"a\s+la\s+persona\s+titular|al\s+Ministro|a\s+la\s+Ministra|a\s+los?\s+Ministros?)[^.]*?\bpara\s+"
    r"(?:dictar|desarrollar|aprobar|regular|modificar|establecer|adaptar|actualizar)", re.IGNORECASE)
# Segunda palabra de un ordinal escrito separado («trigésima octava», «décima tercera»).
_UNIDAD_ORDINAL = r"(?:primer|segund|tercer|cuart|quint|sext|s[ée]ptim|octav|noven)[ao]"
# Los títulos pueden pasar de 200 caracteres y haber una sola disposición sin ordinal («Disposición transitoria.»).
_ENCABEZADO = re.compile(
    r"^(Art[íi]culo\s+[^\s.]+(?:\s+(?:bis|ter|quater))?|Disposici[óo]n\s+(?:adicional|transitoria|final|derogatoria)"
    rf"(?:\s+[^\s.]+(?:\s+{_UNIDAD_ORDINAL})?(?:\s+(?:bis|ter))?)?)\s*\.", re.IGNORECASE)
_ENCABEZADO_PARTE = re.compile(r"^(?:T[ÍI]TULO|CAP[ÍI]TULO|LIBRO|SECCI[ÓO]N)\s+\S")
_CORTE = re.compile(r"(?<=[.;])\s+(?=[A-ZÁÉÍÓÚÑ«(])")
_NO_CORTE = re.compile(r"(?:\bart|\bapdo|\bn[úu]m|\bn|\bpág|\bdisp|\bEx[cm]|\bSr|\bSra|\bm[áa]x|\bmín)\.$", re.IGNORECASE)

# Apartados de la lista que sigue a una frase acabada en «:».
_APARTADO = re.compile(r"^(?:(?P<letra>[a-zñ])\)|(?P<num>\d{1,2})(?P<sufijo>\.\s?[ºª]|[.)ºª])|[–—-])\s")
_LETRAS = "abcdefghijklmnñopqrstuvwxyz"
_PRIMERO = {"letra": 0}  # orden del primer apartado (en las numeradas, 1)
# Párrafo sin marca que remata una sublista remitiendo a ella («Estas propuestas incorporarán…»).
_ANAFORA = re.compile(r"^(?:Est[ae]s?|Estos|Dich[oa]s?|Tales)\s+(\w+)")
_TOPE_APARTADOS = 5000  # caracteres
_SIGUE = "(sigue en el texto oficial)"

# Sujetos que NO son el responsable estatal: si ellos son quienes ejecutan el verbo, no es un encargo al Estado.
OTROS_SUJETOS = re.compile(
    r"\b(?:interesad[oa]s?|personas?\s+(?:solicitantes?|beneficiari[oa]s?|interesad[oa]s?|f[íi]sicas?|jur[íi]dicas?)|"
    r"solicitantes?|beneficiari[oa]s?|comunidad(?:es)?\s+aut[óo]nomas?|administraciones?\s+(?:auton[óo]micas?|locales)|"
    r"entidades?\s+(?:locales?|beneficiarias?|solicitantes?|gestoras?)|corporaciones?\s+locales?|ayuntamientos?|"
    r"empresas?|empresari[oa]s?|operadores?|ciudadan[oa]s?|trabajadores|empleadores|contribuyentes|"
    r"sujetos\s+obligados|titulares\s+de)\b", re.IGNORECASE)
_PREPOSICION_FINAL = re.compile(
    r"\b(?:en|de|del|ante|por|a|al|con|para|desde|entre|sobre|seg[úu]n|mediante|tras|hacia|sede|disponible|"
    r"formulario|portal)\s*(?:(?:el|la|los|las)\s+)?$", re.IGNORECASE)
_GOBIERNO_AUTONOMICO = re.compile(
    r"Gobierno\s+(?:de\s+(?:la\s+|las\s+)?(?:Comunidad|Ciudad|Principado|Regi[óo]n|Islas)\b|auton[óo]mico)", re.IGNORECASE)
_CONSEJO_DE_GOBIERNO = re.compile(r"Consejo\s+de\s*$", re.IGNORECASE)
_AGENTE_PASIVA = re.compile(
    r"(?:orden|resoluci[óo]n|acuerdo|instrucci[óo]n|circular|real\s+decreto)\s+(?:ministerial\s+)?d(?:e|el)(?:\s+la)?\s*$",
    re.IGNORECASE)
_CONDICIONAL = re.compile(r"^[“\"«]?\s*(?:Si|En\s+(?:el\s+)?caso\s+de\s+que)\b")
_CITA_ABRE = re.compile(r"^[“\"«]")
_CITA_CIERRA = re.compile(r"[”\"»]\s*[.;,]?\s*$")
_MODIFICA = re.compile(
    r"\bse\s+(?:modifica|modifican|a[ñn]ade|a[ñn]aden|introduce|incorpora|suprime|da\s+nueva)|"
    r"\bqueda(?:n)?\s+redactad|\bpasa(?:n)?\s+a\s+tener|\bsiguiente\s+(?:redacci[óo]n|modo|manera)|\bcomo\s+sigue\b",
    re.IGNORECASE)
_NORMA_CITADA = re.compile(
    r"((?:Ley\s+Org[áa]nica|Ley|Real\s+Decreto-ley|Real\s+Decreto\s+Legislativo|Real\s+Decreto)\s+\d+/\d{4},\s+de\s+"
    r"\d+\s+de\s+\w+(?:,\s+(?:del?|por\s+la\s+que|sobre)\s[^,:;]{1,150}?)?)(?=\s*[,:;(]|\s+que\b|$)")
_CIERRE_DESDE = re.compile(
    r"^(.*?(?:\bde\s+(?:la\s+presente|esta|este|la|el\s+presente)\s+(?:ley\s+org[áa]nica|ley|real\s+decreto-ley|"
    r"real\s+decreto|norma)|\ben\s+el\s+[“\"«]?\s*Bolet[íi]n\s+Oficial\s+del\s+Estado\s*[”\"»]?))", re.IGNORECASE)
# «desde su entrada en vigor el calendario…»: lo que sigue es ya el objeto del encargo (no una fecha, «el 1 de enero»).
_TRAS_VIGOR = re.compile(r"^((?:su|la)\s+entrada\s+en\s+vigor)\s+(?:el|la|los|las|un|una)\s+(?!\d)", re.IGNORECASE)
_GENERICA = re.compile(
    r"cuantas\s+disposiciones\s+[^.]{0,60}?necesarias\s+para\s+(?:el|la)\s+(?:desarrollo|aplicaci[óo]n|ejecuci[óo]n)"
    r"[^.]{0,120}?\b(?:esta|este|presente)\s+(?:ley|real\s+decreto-ley|norma)", re.IGNORECASE)


def _es_complemento(previo):
    """True si lo que precede deja el término como complemento («en la sede del Ministerio»)."""
    return bool(_PREPOSICION_FINAL.search(previo))


def _sujeto_valido(frase):
    """True si un responsable estatal es el sujeto del verbo de encargo (o agente de la pasiva)."""
    for v in _ENCARGO.finditer(frase):
        previo = frase[:v.start()]
        sujetos = [r for r in _RESPONSABLE.finditer(previo)
                   if not _es_complemento(previo[:r.start()]) and not _GOBIERNO_AUTONOMICO.match(previo, r.start())
                   and not _CONSEJO_DE_GOBIERNO.search(previo[:r.start()])]
        if sujetos:
            r = sujetos[-1]
            entre = previo[r.end():]
            if not any(not _es_complemento(previo[:r.end() + o.start()]) for o in OTROS_SUJETOS.finditer(entre)):
                return True
            continue
        if re.match(r"se\s+(?:habilita|autoriza|faculta)", v.group(), re.IGNORECASE):
            if _RESPONSABLE.search(frase, v.start()):
                return True
        if v.group().lower().endswith("rse") or re.search(r"\bse\s+$", previo, re.IGNORECASE):
            for r in _RESPONSABLE.finditer(frase, v.end()):
                if _AGENTE_PASIVA.search(frase[:r.start()]):
                    return True
    # Sin sujeto explícito: vale si el instrumento es estatal y nadie más actúa como sujeto.
    if _INSTRUMENTO_ESTATAL.search(frase):
        v = _ENCARGO.search(frase)
        sin_nombres = re.sub(r"(?:Ministerio|Departamento)\s+de[^.;]*?(?=\s+se\s|\s*$)", lambda m: " " * len(m.group()), frase)
        if v and not any(not _es_complemento(sin_nombres[:o.start()])
                         for o in OTROS_SUJETOS.finditer(sin_nombres[:v.start()])):
            return True
    return False


def clave(id_norma, lugar, frase):
    """Hash corto y estable (id de la norma + lugar + frase normalizada) para enlazar con la revisión."""
    norm = re.sub(r"\s+", " ", frase).strip().lower()
    return hashlib.sha1(f"{id_norma}|{lugar or ''}|{norm}".encode("utf-8")).hexdigest()[:10]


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
    """(texto, tipo) de la referencia temporal tras «a partir de / desde / contados desde», si sigue al plazo.

    El texto se recorta hasta el primer término que la cierra («de la presente ley», «en el BOE») o la primera coma.
    tipo: entrada_en_vigor | publicacion | otro | None.
    """
    m = _DESDE.search(frase, fin_plazo)
    if not m:
        return None, None
    texto = re.split(r"[,;.]", m.group(1))[0].strip()
    cierre = _CIERRE_DESDE.match(m.group(1))
    if cierre and len(cierre.group(1)) < len(texto):
        texto = cierre.group(1).strip()
    objeto = _TRAS_VIGOR.match(texto)
    if objeto:
        texto = objeto.group(1)
    texto = texto[:150]
    if not texto:
        return None, None
    t = texto.lower()
    tipo = "entrada_en_vigor" if "entrada en vigor" in t else "publicacion" if "publicaci" in t else "otro"
    return texto, tipo


def _candidata(frase):
    """('plazo'|'habilitacion', plazo_texto, desde_texto, desde_tipo, alcance) o None."""
    plazo = _PLAZO.search(frase) or _PLAZO_TRANSCURRIDO.search(frase)
    if plazo:
        if _RESPONSABLE.search(frase) and _sujeto_valido(frase):
            desde, tipo = _desde(frase, plazo.end())
            return "plazo", plazo.group(1), desde, tipo, None
        return None
    if _HABILITACION.search(frase):
        return "habilitacion", None, None, None, "generica" if _GENERICA.search(frase) else "concreta"
    return None


def _es_encabezado(parrafo):
    """True si el párrafo abre una parte dispositiva (Artículo, Disposición…, TÍTULO, CAPÍTULO, LIBRO)."""
    return bool(_ENCABEZADO.match(parrafo) or _ENCABEZADO_PARTE.match(parrafo))


def _marca(parrafo):
    """(estilo, orden) si el párrafo es un apartado de una enumeración («a)», «1.», «1.º», «–»), o None."""
    m = _APARTADO.match(parrafo)
    if not m:
        return None
    if m["letra"]:
        return "letra", _LETRAS.index(m["letra"])
    if m["num"]:
        return "num" + re.sub(r"\s", "", m["sufijo"]), int(m["num"])
    return "guion", None


def _sigue_a(marca, anterior):
    """True si «marca» es el apartado que viene después de «anterior» en la misma enumeración."""
    (estilo, orden), (estilo_ant, orden_ant) = marca, anterior
    if estilo != estilo_ant:
        return False
    if estilo == "guion":
        return True
    salta_enie = estilo == "letra" and _LETRAS[orden_ant] == "n" and _LETRAS[orden] == "o"  # listas sin «ñ)»
    return orden == orden_ant + 1 or salta_enie


def _apartados(introduccion, siguientes, en_cita):
    """Párrafos literales de la enumeración que anuncia una frase acabada en «:».

    introduccion: párrafo de la frase; siguientes: los párrafos que van detrás. Para en un encabezado, en el primer
    párrafo que no continúa la enumeración o al llegar al tope; si la lista se queda a medias, acaba en _SIGUE.
    Tras una sublista se admite un párrafo sin marca que empiece por «Estas/Dichas…» y repita el nombre usado en el
    apartado que la abrió; cualquier otro corte dentro de una sublista lleva _SIGUE.
    """
    numerada = re.match(r"(\d+)\.\s", introduccion)
    apartado_siguiente = ("num.", int(numerada.group(1)) + 1) if numerada else None
    resultado, niveles, largo = [], [], 0  # niveles: última marca de cada nivel de la enumeración
    abren = []  # apartado acabado en «:» que abre cada sublista
    resto = iter([p for p in siguientes if p])

    def cierra_cita(p):
        return en_cita and (p.count("»") > p.count("«") or p.count("”") > p.count("“"))

    for p in resto:
        if _es_encabezado(p):
            return resultado
        marca = _marca(p)
        if marca == apartado_siguiente and marca and any(n[0] == marca[0] for n in niveles):
            return resultado + [_SIGUE]  # «2.» tras «1. …:»: no se sabe si es de la lista o del artículo
        nivel = next((n for n in reversed(range(len(niveles))) if marca and _sigue_a(marca, niveles[n])), None)
        anafora = _ANAFORA.match(p) if abren and not marca else None
        if nivel is not None:
            niveles[nivel:] = [marca]
            del abren[nivel:]
        elif (marca and marca[1] in (None, _PRIMERO.get(marca[0], 1)) and all(marca[0] != n[0] for n in niveles)
              and (not resultado or resultado[-1].endswith(":"))):
            if niveles:
                abren.append(resultado[-1])
            niveles.append(marca)  # primera lista, o sublista de un apartado acabado en «:»
        elif anafora and re.search(rf"\b{anafora[1]}\b", abren[-1], re.IGNORECASE):
            niveles.pop()  # remata la sublista y la cierra
            abren.pop()
        else:
            break
        largo += len(p)
        if largo > _TOPE_APARTADOS:
            return resultado + [_SIGUE]
        resultado.append(p)
        if cierra_cita(p):
            return resultado
    else:
        return resultado
    if not resultado:
        return [_SIGUE]  # sigue algo que no se reconoce como lista
    if abren:
        return resultado + [_SIGUE]  # corte dentro de una sublista: no se sabe si lo que sigue es parte de ella
    for q in (p, *resto):  # ¿la lista continúa tras un párrafo intercalado?
        if _es_encabezado(q):
            break
        marca = _marca(q)
        if marca and _sigue_a(marca, niveles[0]):
            return resultado + [_SIGUE]
        if cierra_cita(q):
            break
    return resultado


def candidatas_de_texto(texto):
    """Candidatas de un texto (un párrafo por línea).

    [{lugar, frase, tipo, plazo_texto, desde_texto, desde_tipo, alcance, condicional, en_texto_modificado,
    norma_modificada}] y, si la frase acaba en «:», apartados (los párrafos de la lista que sigue).
    """
    lugar, resultado = None, []
    en_cita, parrafos_cita, cabecera_idx, norma_mod, norma_idx = False, 0, None, None, None
    cita_en_curso = False
    parrafos = [re.sub(r"\s+", " ", p).strip() for p in texto.split("\n")]
    # Preámbulo: lo anterior al primer encabezado de la parte dispositiva (si no hay ninguno, todo vale).
    hay_parte_dispositiva = any(_es_encabezado(p) for p in parrafos if p and not _CITA_ABRE.match(p))
    en_preambulo = hay_parte_dispositiva
    for i, parrafo in enumerate(parrafos):
        if not parrafo:
            continue
        sola = False  # cita de un solo párrafo (tras una cabecera sin comillas)
        if _CITA_ABRE.match(parrafo):
            en_cita, parrafos_cita = True, 0
        elif cabecera_idx is not None and i == cabecera_idx + 1:
            sola = True
        cita = en_cita or sola
        if cita and not cita_en_curso and norma_idx is not None and i - norma_idx > 4:
            norma_mod = None  # la distancia se mide desde el inicio de la cita, no en cada párrafo
        encabezado = _ENCABEZADO.match(parrafo) if not cita else None
        if encabezado:
            lugar = encabezado.group(1)
        if en_preambulo and not cita and _es_encabezado(parrafo):
            en_preambulo = False
        for frase in ([] if en_preambulo else _frases(parrafo)):
            hallada = _candidata(frase)
            if hallada:
                tipo, plazo, desde, desde_tipo, alcance = hallada
                resultado.append({
                    "lugar": lugar, "frase": frase, "tipo": tipo, "plazo_texto": plazo, "desde_texto": desde,
                    "desde_tipo": desde_tipo, "alcance": alcance,
                    **({"sentido": "a_partir_de" if _PLAZO_TRANSCURRIDO.search(frase) and not _PLAZO.search(frase)
                        else "maximo"} if tipo == "plazo" else {}),
                    "condicional": bool(_CONDICIONAL.match(frase)),
                    "en_texto_modificado": cita,
                    "norma_modificada": norma_mod if cita else None})
                apartados = _apartados(parrafo, parrafos[i + 1:], cita) if frase.endswith(":") else []
                if apartados:
                    resultado[-1]["apartados"] = apartados
        if not cita and parrafo.endswith(":") and _MODIFICA.search(parrafo):
            cabecera_idx = i
            n = _NORMA_CITADA.search(parrafo)
            norma_mod, norma_idx = (n.group(1).strip() if n else None), i
        if en_cita:
            parrafos_cita += 1
            if _CITA_CIERRA.search(parrafo) or parrafos_cita > 80:
                en_cita = False
        cita_en_curso = en_cita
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


_UNIDADES = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8,
             "nueve": 9, "diez": 10, "once": 11, "doce": 12, "quince": 15, "dieciocho": 18, "veinte": 20,
             "veintiuno": 21, "veintiuna": 21, "veinticuatro": 24, "treinta": 30, "cuarenta": 40, "cincuenta": 50,
             "sesenta": 60, "noventa": 90, "ciento veinte": 120, "ciento ochenta": 180}
_REF_PRESENTE = r"(?:de\s+(?:la\s+presente|esta|este)|del\s+presente)\s+(?:ley\s+org[áa]nica|ley|real\s+decreto-ley|norma)"
_INI_VIGOR = re.compile(rf"^(?:la\s+entrada\s+en\s+vigor(?:\s+{_REF_PRESENTE}|\s+esta\s+ley)|la\s+entrada\s+en\s+vigor\s+de\s+esta\s+disposici[óo]n)$",
                        re.IGNORECASE)
_INI_PUBLICACION = re.compile(
    rf"^(el\s+d[íi]a\s+siguiente\s+al\s+de\s+)?la\s+publicaci[óo]n\s+(?:en\s+el\s+[“\"«]?Bolet[íi]n\s+Oficial\s+del\s+Estado[”\"»]?|"
    rf"{_REF_PRESENTE})$", re.IGNORECASE)
_INI_APROBACION = re.compile(rf"^la\s+aprobaci[óo]n\s+{_REF_PRESENTE}$", re.IGNORECASE)


def _cantidad(texto):
    """Número de un plazo escrito en cifra o letra («seis», «3», «cuarenta y cinco») o None."""
    t = re.sub(r"\([^)]*\)", "", texto).strip().lower()
    if t.isdigit():
        return int(t)
    total = 0
    for parte in re.split(r"\s+y\s+", t):
        if parte not in _UNIDADES:
            return None
        total += _UNIDADES[parte]
    return total


def sumar_plazo(inicio, plazo_texto):
    """(fecha ISO, None) o (None, motivo). Cómputo de fecha a fecha (art. 5 del Código Civil)."""
    m = re.match(rf"({_NUM})\s+(d[íi]as?|semanas?|mes(?:es)?|a[ñn]os?)(?:\s+(naturales|h[áa]biles))?$", plazo_texto.strip(), re.IGNORECASE)
    n = _cantidad(m.group(1)) if m else None
    if n is None:
        return None, "el plazo no se puede leer"
    unidad, calif = m.group(2).lower(), (m.group(3) or "").lower()
    base = date.fromisoformat(inicio)
    if unidad.startswith(("d", "sem")):
        if calif.startswith("h"):
            return None, "plazo en días hábiles"
        if unidad.startswith("d") and not calif:
            return None, "plazo en días sin decir si son hábiles o naturales"
        return (base + timedelta(days=n * (7 if unidad.startswith("sem") else 1))).isoformat(), None
    meses = n if unidad.startswith("mes") else 12 * n
    k = base.year * 12 + base.month - 1 + meses
    anio, mes = divmod(k, 12)
    mes += 1
    dia = min(base.day, calendar.monthrange(anio, mes)[1])
    return date(anio, mes, dia).isoformat(), None


def _varias_fechas(frase):
    """True si la frase de entrada en vigor tiene salvedades, apartados o varias fechas/plazos distintos."""
    from boe.exportar import _VIGOR_CON_SALVEDADES, MESES
    if not frase:
        return False
    frase = re.sub(r"\s+", " ", frase).strip()
    momentos = (len(re.findall(rf"\d{{1,2}} de (?:{'|'.join(MESES)}) de \d{{4}}", frase, re.I))
                + len(re.findall(r"a\s+los\s+\S+\s+(?:d[íi]as|meses)|d[íi]a\s+siguiente|mismo\s+d[íi]a", frase, re.I)))
    return bool(_VIGOR_CON_SALVEDADES.search(frase) or len(re.findall(r"(?:^|\s)\d+\.\s", frase)) >= 2
                or re.match(r"\d+\.", frase) or momentos >= 2)


def vencimiento(c, norma):
    """{inicio, inicio_regla, vence, vence_motivo} de una candidata de plazo, según el texto y los datos de la norma."""
    from boe.exportar import vigencia_desde_frase

    def res(inicio=None, regla=None, motivo=None, fuente=None):
        fecha = None
        if inicio:
            fecha, motivo = sumar_plazo(inicio, c["plazo_texto"])
        a_partir = c.get("sentido") == "a_partir_de" and fecha is not None
        out = {"inicio": inicio, "inicio_regla": regla if inicio else None,
               "inicio_fuente": fuente if inicio else None}
        if a_partir:  # «transcurridos…»: la fecha es el punto desde el que se puede hacer el encargo, no un plazo máximo
            out.update({"desde_fecha": fecha, "vence": None, "vence_motivo": "a partir de", "vence_aprox": True})
        else:
            out.update({"vence": fecha, "vence_motivo": motivo if fecha is None else None,
                        "vence_aprox": fecha is not None})
        return out

    desde = re.sub(r"\s+", " ", c.get("desde_texto") or "").strip()
    if not desde:
        return res(motivo="el plazo no dice desde cuándo cuenta")
    publicada = norma.get("fecha_publicacion")
    if c.get("en_texto_modificado") and (_INI_VIGOR.match(desde) or _INI_PUBLICACION.match(desde)
                                         or _INI_APROBACION.match(desde)):
        return res(motivo="cuenta desde la norma modificada")  # «esta ley» es la ley que se modifica
    if _INI_VIGOR.match(desde):
        frase = ((norma.get("textos_oficiales") or {}).get("entrada_en_vigor") or {}).get("texto")
        v = vigencia_desde_frase(frase, publicada)
        if v:
            return res(v["fecha"], f"entrada en vigor: {v['fecha']}", fuente="frase")
        if _varias_fechas(frase):
            return res(motivo="la entrada en vigor tiene varias fechas")
        if norma.get("fecha_vigencia") and not re.search(r"esta\s+disposici", desde, re.IGNORECASE):
            return res(norma["fecha_vigencia"], "entrada en vigor según el BOE (fecha de vigencia)",
                       fuente="fecha_vigencia_boe")
        return res(motivo="la entrada en vigor no se puede fechar")
    m = _INI_PUBLICACION.match(desde)
    if m and publicada:
        if m.group(1):
            return res((date.fromisoformat(publicada) + timedelta(days=1)).isoformat(), "día siguiente a la publicación", fuente="frase")
        return res(publicada, "publicación en el BOE", fuente="frase")
    if _INI_APROBACION.match(desde) and norma.get("fecha_disposicion"):
        return res(norma["fecha_disposicion"], "aprobación de la ley (fecha de la disposición)",
                   fuente="frase")
    return res(motivo=f"cuenta desde otro hecho: {desde}")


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
            extra = vencimiento(c, d) if c["tipo"] == "plazo" else {}
            candidatas.append({"id_norma": d["id"], "rango": d["rango"], "numero": d.get("numero_oficial"),
                               "titulo_corto": _titulo_corto(d["titulo"]), **c, **extra,
                               "clave": clave(d["id"], c["lugar"], c["frase"])})
    return candidatas, con_texto, sin_xml


def avisos_revision(candidatas):
    """(claves de revisados que ya no están en candidatas, claves de candidatas sin decisión)."""
    if not REVISADOS.exists():
        return [], sorted(c["clave"] for c in candidatas)
    revisadas = {r["clave"] for r in json.loads(REVISADOS.read_text(encoding="utf-8"))["revision"]}
    actuales = {c["clave"] for c in candidatas}
    return sorted(revisadas - actuales), sorted(actuales - revisadas)


def main():
    candidatas, con_texto, sin_xml = generar()
    SALIDA.write_text(json.dumps(candidatas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tipos = Counter(c["tipo"] for c in candidatas)
    con_plazo = {c["id_norma"] for c in candidatas if c["tipo"] == "plazo"}
    plazos = [c for c in candidatas if c["tipo"] == "plazo"]
    print(f"Normas madre con texto: {con_texto} (sin XML: {len(sin_xml)} {sin_xml})")
    print(f"Candidatas: {len(candidatas)} (plazo={tipos['plazo']}, habilitacion={tipos['habilitacion']})")
    print(f"Normas con al menos una candidata de plazo: {len(con_plazo)}")
    print(f"condicional: {sum(c['condicional'] for c in candidatas)}; "
          f"en_texto_modificado: {sum(c['en_texto_modificado'] for c in candidatas)} "
          f"(con norma_modificada: {sum(bool(c['norma_modificada']) for c in candidatas)})")
    print("desde_tipo (plazo): " + ", ".join(f"{k}={v}" for k, v in Counter(c["desde_tipo"] for c in plazos).most_common()))
    print("alcance (habilitacion): " + ", ".join(
        f"{k}={v}" for k, v in Counter(c["alcance"] for c in candidatas if c["tipo"] == "habilitacion").most_common()))
    hoy = date.today().isoformat()
    con_vence = [c for c in plazos if c["vence"]]
    print(f"Plazos con fecha de vencimiento: {len(con_vence)} de {len(plazos)}; "
          f"vencidos a {hoy}: {sum(c['vence'] < hoy for c in con_vence)}")
    print(f"Entrada en vigor tomada de fecha_vigencia del BOE: "
          f"{sum(c.get('inicio_fuente') == 'fecha_vigencia_boe' for c in plazos)}; "
          f"a_partir_de con desde_fecha: {sum(bool(c.get('desde_fecha')) for c in plazos)}")
    print("vence_motivo (sin fecha): " + "; ".join(
        f"{k}={v}" for k, v in Counter(c["vence_motivo"] for c in plazos if not c["vence"]).most_common()))
    claves = Counter(c["clave"] for c in candidatas)
    print(f"Claves repetidas: {sum(1 for v in claves.values() if v > 1)}")
    huerfanas, sin_decision = avisos_revision(candidatas)
    print(f"AVISO revisados que ya no existen en candidatos: {len(huerfanas)} {huerfanas}")
    print(f"AVISO candidatas sin decisión en revisados: {len(sin_decision)} {sin_decision}")
    print(f"Escrito: {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
