"""¿A quién obliga? y ¿Quién la aplica?, sin IA (fase 2 de la ficha; aún sin conectar a `exportar`).

Solo con lo que dicen los metadatos oficiales del BOE (rango, origen, epígrafe, título, la
clasificación de `boe.tribunales` y `boe.presupuestos`) y frases literales del texto (el título
competencial ya extraído por `boe.extractos` y el párrafo «Ámbito de aplicación»). Si ninguna regla
casa, el valor es "sin_dato": nunca se deduce del tema ni se adivina.

Cada respuesta es {"valor": …, "motivo": "…"}: el motivo dice qué dato ha decidido, para poder
auditarla y para mostrarlo en la web.

«¿Quién la aplica?» sale del título competencial: es lo que la norma DICE (una comunidad puede
discutirlo ante el Tribunal Constitucional) y lo que dice el artículo 149.1 de la Constitución para
cada materia. El reparto de cada regla del 149.1 está en `REGLAS_149` y se explica, marcando lo que
es interpretación, en docs/borrador-competencias.md.
"""

import re

from boe import extractos

# ---------- ¿A quién obliga? ----------

A_QUIEN = {
    "general": "A quien esté en la situación que regula",
    "sector": "A un sector concreto",
    "administraciones": "A las administraciones o instituciones públicas",
    "caso_concreto": "A una persona o entidad concreta",
    "ayuda": "Reparte dinero público: obliga a quien lo recibe",
    "exterior": "Al Estado ante otros países",
    "tribunal": "Es una decisión de un tribunal",
    "corrige": "Corrige otra norma",
    "informa": "No obliga: solo informa",
    "sin_dato": "Sin dato",
}

RANGOS_CON_FUERZA_DE_LEY = {
    "Ley", "Ley Orgánica", "Real Decreto-ley", "Decreto-ley", "Decreto Legislativo", "Ley Foral",
    "Decreto Foral Legislativo", "Decreto-ley Foral",
}
RANGOS_REGLAMENTO = {"Real Decreto", "Orden", "Decreto"}

# Precios que fija o publica la Administración para que los apliquen quienes venden.
EPIGRAFES_SECTOR = {
    "Tabaco. Precios": "precios de venta al público que deben aplicar los expendedores de tabaco",
    "Productos petrolíferos. Precios": "precios máximos que deben aplicar quienes venden estos productos",
    "Gas natural. Precios": "precios o tarifas que deben aplicar las empresas del gas",
}
EPIGRAFES_AYUDA = {"Subvenciones", "Ayudas"}

_AYUDA = re.compile(r"concesi[óo]n(?: directa)? de (?:una |un |la |las |los )?(?:subvenci|ayuda|pr[ée]stamo)"
                    r"|bases reguladoras|concesi[óo]n directa", re.I)
_CONCESION_DIRECTA = re.compile(r"concesi[óo]n directa|subvenci[óo]n(?:es)? directas?", re.I)
# Una decisión sobre una persona o entidad con nombre: condecoraciones, honores.
_CASO_CONCRETO = re.compile(r"por (?:el|la) que se concede (?:el|la|los|las) (?:Collar|Gran Cruz|Medalla|Cruz|Placa|Encomienda"
                            r"|t[íi]tulo de|dignidad|distinci[óo]n)", re.I)
_ORGANIZACION = re.compile(
    r"estructura org[áa]nica|plantilla org[áa]nica|relaci[óo]n de puestos de trabajo"
    r"|normas de organizaci[óo]n y funcionamiento|operaciones de cierre del ejercicio"
    r"|(?:aprueba|modifica) el Estatuto(?: Org[áa]nico)? (?:de la|del) (?:Agencia|Organismo|Instituto|Consorcio|Entidad"
    r"|Centro|Autoridad)"
    r"|por (?:el|la) que se crea(?:n)?(?: y (?:se )?regula(?:n)?)? (?:el|la|los|las) (?:Oficina|Comisi[óo]n|Comit[ée]|Consejo|Unidad"
    r"|Observatorio|Foro|Grupo|[ÓO]rgano|Delegaci[óo]n|Subdelegaci[óo]n|Divisi[óo]n|Secretar[íi]a|Direcci[óo]n)"
    r"|por (?:el|la) que se regula(?:n)? (?:la composici[óo]n|el funcionamiento|el Foro|la Comisi[óo]n|el Consejo|el Comit[ée])"
    r"|acu[ñn]aci[óo]n", re.I)
_PUBLICA_CONVALIDACION = re.compile(r"ordena la publicaci[óo]n del Acuerdo de (?:convalidaci[óo]n|derogaci[óo]n)", re.I)
_AVISO_TRATADO = re.compile(r"^(?:Entrada en vigor|Aplicaci[óo]n provisional|Terminaci[óo]n|Denuncia|Declaraci[óo]n|Retirada)\b", re.I)
_REGLAMENTO_PARLAMENTO = re.compile(r"Reglamento (?:del Congreso|del Senado|de las Cortes|de les Corts|de la Asamblea|del Parlamento"
                                    r"|de las Corts|de la Junta General|de las Juntas Generales)", re.I)


def _resultado(valor, motivo):
    return {"valor": valor, "motivo": motivo}


def a_quien_obliga(norma):
    """{"valor", "motivo"} con lo que digan rango, epígrafe y título. Ver `A_QUIEN` para los valores."""
    rango = norma.get("rango") or ""
    titulo = norma.get("titulo") or ""
    epigrafe = norma.get("epigrafe") or ""

    if rango == "Corrección (errores o erratas)":
        return _resultado("corrige", "corrección de errores: obliga lo mismo que la norma que corrige")
    if norma.get("tribunal"):
        decision = (norma["tribunal"].get("decision") or "").lower()
        if decision == "admite a trámite":
            if norma["tribunal"].get("suspension_161_2"):
                return _resultado("tribunal", "el tribunal admite a trámite un recurso: aún no decide el fondo, pero el "
                                              "Gobierno invoca el artículo 161.2 de la Constitución y la norma recurrida "
                                              "queda suspendida; el tribunal debe ratificar o levantar la suspensión en "
                                              "un plazo no superior a cinco meses")
            return _resultado("tribunal", "el tribunal admite a trámite un recurso: aún no decide el fondo")
        return _resultado("tribunal", f"decisión de un tribunal sobre una norma ({decision or 'sin tipo'})")
    if rango == "Acuerdo Internacional":
        return _resultado("exterior", "acuerdo internacional: obliga a España ante los demás países y, "
                                      "publicado, forma parte del derecho español (artículo 96.1 de la Constitución)")
    if rango == "Nota Diplomática" or (epigrafe == "Tratados internacionales" and _AVISO_TRATADO.search(titulo)):
        return _resultado("informa", "aviso sobre un tratado (entrada en vigor, aplicación, terminación…)")
    if _PUBLICA_CONVALIDACION.search(titulo):
        return _resultado("informa", "publica la votación del Congreso sobre un real decreto-ley")
    if norma.get("creditos"):
        return _resultado("administraciones", "autoriza un gasto público (crédito extraordinario o suplemento)")
    if _CASO_CONCRETO.search(titulo):
        return _resultado("caso_concreto", "decisión sobre una persona o entidad con nombre (según el título)")
    if epigrafe in EPIGRAFES_AYUDA or _AYUDA.search(titulo):
        return _resultado("ayuda", "regula ayudas o subvenciones: fija quién puede recibirlas y con qué condiciones")
    if _ORGANIZACION.search(titulo):
        return _resultado("administraciones", "organización interna de la Administración (según el título)")
    if rango in {"Reglamento", "Reforma"} and _REGLAMENTO_PARLAMENTO.search(titulo):
        return _resultado("administraciones", "funcionamiento interno de un parlamento")
    if epigrafe in EPIGRAFES_SECTOR:
        return _resultado("sector", f"{EPIGRAFES_SECTOR[epigrafe]} (lectura del epígrafe del BOE; quien compra "
                                    "solo paga ese precio)")
    if rango == "Circular":
        return _resultado("sector", "circular de un supervisor: obliga a las entidades que supervisa")
    if rango == "Reforma":
        return _resultado("general", "reforma de la Constitución")
    if rango in RANGOS_CON_FUERZA_DE_LEY:
        return _resultado("general", f"norma con rango de ley ({rango})")
    if rango in RANGOS_REGLAMENTO:
        return _resultado("general", f"norma general ({rango}): obliga a quien esté en el caso que regula")
    return _resultado("sin_dato", f"el rango ({rango or 'sin rango'}) no basta para saberlo")


# Párrafo literal «Ámbito de aplicación»: dice, con las palabras de la norma, a quién se aplica.
_ENCABEZADO_AMBITO = re.compile(r"[áa]mbito(?:s)? (?:de aplicaci[óo]n|subjetivo|personal)\.?$", re.I)


def ambito_de_aplicacion(texto):
    """{"parrafo", "texto"} del párrafo que sigue al encabezado «Ámbito de aplicación», o None.

    Se exige una frase de verdad (no otro encabezado ni una línea de índice)."""
    lista = [p.strip() for p in (texto or "").replace("\xa0", " ").splitlines() if p.strip()]
    i = extractos._tras_encabezado(lista, _ENCABEZADO_AMBITO)
    if i is None or len(lista[i]) < extractos.MIN_FRASE or re.match(r"^(?:Art[íi]culo|Disposici[óo]n|Cap[íi]tulo)\b", lista[i]):
        return None
    return extractos._extracto(lista, i)


# ---------- ¿Quién la aplica? ----------

QUIEN_APLICA = {
    "estado": "El Estado",
    "compartida": "El Estado fija lo común; las comunidades lo desarrollan o lo aplican",
    "depende": "Depende de la parte de la norma o de la comunidad",
    "comunidad": "La comunidad autónoma",
    "sin_dato": "Sin dato",
}

# Regla del artículo 149 de la Constitución → (reparto, materia, matiz).
# "estado": el artículo da al Estado toda la materia (legislación y ejecución).
# "compartida": el artículo da al Estado solo las bases, la legislación básica o la legislación
#   «sin perjuicio de su ejecución» por las comunidades.
# "depende": el texto del artículo no basta para resumirla en una casilla (mezcla partes, o la
#   práctica no coincide con la letra); el matiz dice por qué. Decisión de la autora del 05/12/2026,
#   en docs/borrador-competencias.md (apartado 4).
REGLAS_149 = {
    "149.1.1.ª": ("depende", "condiciones básicas de igualdad en los derechos",
                  "el Estado fija las condiciones básicas de igualdad; el resto de la materia es de quien tenga "
                  "la competencia sobre ella"),
    "149.1.2.ª": ("estado", "nacionalidad, inmigración, extranjería y asilo", None),
    "149.1.3.ª": ("estado", "relaciones internacionales", None),
    "149.1.4.ª": ("estado", "defensa y Fuerzas Armadas", None),
    "149.1.5.ª": ("depende", "Administración de Justicia",
                  "es del Estado, pero los estatutos de algunas comunidades les permiten gestionar los medios "
                  "materiales y el personal de la justicia"),
    "149.1.6.ª": ("depende", "legislación mercantil, penal, penitenciaria y procesal",
                  "el Estado hace la ley; la aplican tribunales y registros, y algunas comunidades gestionan "
                  "prisiones por traspaso del Estado"),
    "149.1.7.ª": ("compartida", "legislación laboral, sin perjuicio de su ejecución por las comunidades", None),
    "149.1.8.ª": ("depende", "legislación civil (con los derechos civiles forales o especiales)",
                  "es del Estado, pero las comunidades con derecho civil propio legislan sobre él"),
    "149.1.9.ª": ("estado", "propiedad intelectual e industrial", None),
    "149.1.10.ª": ("estado", "aduanas, aranceles y comercio exterior", None),
    "149.1.11.ª": ("depende", "sistema monetario; bases de la ordenación del crédito, la banca y los seguros",
                   "lo monetario es del Estado; las bases del crédito, la banca y los seguros, compartidas"),
    "149.1.12.ª": ("estado", "pesas y medidas y hora oficial", None),
    "149.1.13.ª": ("depende", "bases y coordinación de la planificación general de la economía",
                   "son bases y coordinación, pero en la práctica el Estado la usa también para ayudas que gestiona "
                   "él mismo"),
    "149.1.14.ª": ("estado", "Hacienda general y deuda del Estado", None),
    "149.1.15.ª": ("depende", "fomento y coordinación general de la investigación",
                   "el Estado fomenta y coordina; en la práctica las comunidades también investigan y financian"),
    "149.1.16.ª": ("depende", "sanidad exterior, bases y coordinación de la sanidad, productos farmacéuticos",
                   "la sanidad exterior y la legislación de fármacos son del Estado; la sanidad la gestionan las "
                   "comunidades"),
    "149.1.17.ª": ("depende", "legislación básica y régimen económico de la Seguridad Social",
                   "el artículo deja la ejecución a las comunidades, pero las pensiones y prestaciones las gestiona "
                   "el Estado"),
    "149.1.18.ª": ("compartida", "bases del régimen jurídico de las administraciones, procedimiento y contratos", None),
    "149.1.19.ª": ("depende", "pesca marítima (la ordenación del sector, con las comunidades)",
                   "la pesca marítima es del Estado; la ordenación del sector pesquero, compartida"),
    "149.1.20.ª": ("estado", "marina mercante, puertos y aeropuertos de interés general, espacio aéreo", None),
    "149.1.21.ª": ("depende", "transportes de más de una comunidad, tráfico, correos y telecomunicaciones",
                   "es del Estado, pero los estatutos de algunas comunidades les permiten gestionar el tráfico"),
    "149.1.22.ª": ("estado", "aguas y electricidad que pasan de una comunidad a otra", None),
    "149.1.23.ª": ("compartida", "legislación básica de medio ambiente, montes y vías pecuarias", None),
    "149.1.24.ª": ("estado", "obras públicas de interés general o de más de una comunidad", None),
    "149.1.25.ª": ("compartida", "bases del régimen minero y energético", None),
    "149.1.26.ª": ("estado", "armas y explosivos", None),
    "149.1.27.ª": ("compartida", "normas básicas de prensa, radio, televisión y medios de comunicación", None),
    "149.1.28.ª": ("depende", "patrimonio cultural frente a la exportación y el expolio; museos y archivos estatales",
                   "es del Estado, pero el artículo permite que las comunidades gestionen esos museos y archivos"),
    "149.1.29.ª": ("depende", "seguridad pública (con las policías autonómicas)",
                   "es del Estado, pero el artículo permite que las comunidades creen su propia policía según "
                   "sus estatutos"),
    "149.1.30.ª": ("compartida", "títulos académicos y normas básicas de la educación", None),
    "149.1.31.ª": ("estado", "estadística para fines estatales", None),
    "149.1.32.ª": ("estado", "autorización de referendos", None),
    "149.2": ("depende", "el servicio de la cultura",
              "el Estado y las comunidades tienen competencia sobre la cultura a la vez"),
}

# Aviso que acompaña a «depende»: es una lectura nuestra y puede haber matices.
AVISO_DEPENDE = ("Es nuestra lectura del artículo 149 de la Constitución: el reparto real puede tener matices "
                 "que solo resuelve el Tribunal Constitucional.")

# «Este real decreto tiene carácter básico», «constituye legislación básica», «normativa básica»…
_CARACTER_BASICO = re.compile(
    r"car[áa]cter (?:de )?(?:legislaci[óo]n |norma(?:tiva)? |normas )?b[áa]sic"
    r"|constituye(?:n)? (?:legislaci[óo]n|normativa|norma) b[áa]sica"
    r"|(?:tiene|tienen|tendr[áa]n?) (?:la )?consideraci[óo]n de (?:legislaci[óo]n|normativa) b[áa]sica", re.I)
_NO_BASICO = re.compile(r"\bno tiene(?:n)? (?:el )?car[áa]cter (?:de )?(?:legislaci[óo]n |normativa )?b[áa]sic", re.I)
# Fin del bloque de la disposición: el siguiente encabezado.
_ENCABEZADO = re.compile(r"^(?:Disposici[óo]n|Art[íi]culo|Cap[íi]tulo|T[íi]tulo|Anexo|ANEXO)\b")
MAX_BLOQUE = 8
_CONTINUA = re.compile(r"amparo|149\.|t[íi]tulo competencial|se dictan? |car[áa]cter (?:de )?(?:legislaci[óo]n |norma(?:tiva)? )?b[áa]sic"
                      r"|(?:legislaci[óo]n|normativa|norma) b[áa]sica", re.I)


def bloque_competencial(norma, texto=None):
    """Texto de la disposición del título competencial: el párrafo ya extraído y, si hay texto,
    los apartados que le siguen hasta el siguiente encabezado (ahí suele ir el «carácter básico»)."""
    competencia = (norma.get("textos_oficiales") or {}).get("competencia")
    if not competencia:
        return ""
    if not texto:
        return competencia["texto"]
    lista = [p.strip() for p in texto.replace("\xa0", " ").splitlines() if p.strip()]
    i = competencia["parrafo"] - 1
    if not (0 <= i < len(lista)):
        return competencia["texto"]
    partes = [lista[i]]
    for p in lista[i + 1:i + 1 + MAX_BLOQUE]:
        # Solo apartados seguidos que siguen hablando de la competencia: si la frase estaba en el preámbulo, lo
        # siguiente es otra cosa (principios de buena regulación, «CAPÍTULO I»…).
        if _ENCABEZADO.match(p) or not _CONTINUA.search(p):
            break
        partes.append(p)
    return "\n".join(partes)


_AUTOORGANIZACION = re.compile(r"art[íi]culo (?:97|103(?:\.2)?) de la Constituci[óo]n|autoorganizaci[óo]n", re.I)


def reglas_149(bloque):
    """Reglas del artículo 149 que cita el bloque (`extractos.articulos_149`)."""
    return extractos.articulos_149(bloque)


_REPARTO_CORTO = {"estado": "del Estado", "compartida": "compartida", "depende": "depende"}


def _regla_en_motivo(regla):
    reparto, materia, matiz = REGLAS_149[regla]
    texto = f"{regla} ({materia}): {_REPARTO_CORTO[reparto]}"
    return f"{texto}, porque {matiz}" if matiz else texto


def caracter_basico(bloque):
    """True si el bloque competencial dice que la norma (o parte) es básica; False si no lo dice."""
    sin_negaciones = _NO_BASICO.sub("", bloque)
    return bool(_CARACTER_BASICO.search(sin_negaciones))


def quien_la_aplica(norma, texto=None, a_quien=None):
    """{"valor", "motivo"[, "reglas"]}: ver `QUIEN_APLICA`. `texto` (opcional) es el texto completo,
    para leer los apartados del título competencial que siguen al primer párrafo."""
    a_quien = a_quien or a_quien_obliga(norma)
    if a_quien["valor"] in {"tribunal", "corrige", "informa", "exterior"}:
        return _resultado("sin_dato", "no es una norma que se aplique por sí misma")
    if (norma.get("origen_legislativo") or "").lower().startswith("auton"):
        return _resultado("comunidad", f"norma de la propia comunidad ({norma.get('ambito') or norma.get('departamento')})")
    if a_quien["valor"] == "ayuda" and _CONCESION_DIRECTA.search(norma.get("titulo") or ""):
        return _resultado("estado", "concesión directa: la da la Administración del Estado (según el título)")
    if a_quien["valor"] == "administraciones":
        return _resultado("estado", "organiza la propia Administración del Estado o autoriza su gasto (según el título)")
    if a_quien["valor"] == "caso_concreto":
        return _resultado("estado", "la decide un órgano del Estado sobre un caso concreto")

    bloque = bloque_competencial(norma, texto)
    if not bloque:
        return _resultado("sin_dato", "la norma no dice con qué competencia se dicta")
    reglas = reglas_149(bloque)
    if caracter_basico(bloque):
        resultado = _resultado("compartida", "la propia norma dice que es básica: el Estado fija lo común "
                                             "y las comunidades lo desarrollan y lo aplican")
    elif reglas and all(r in REGLAS_149 for r in reglas):
        repartos = {REGLAS_149[r][0] for r in reglas}
        materias = "; ".join(_regla_en_motivo(r) for r in reglas)
        if len(repartos) == 1 and "depende" not in repartos:
            resultado = _resultado(repartos.pop(), f"según su título competencial: {materias}")
        elif len(repartos) > 1:
            # Mezcla: no se resume en una casilla; se muestran las partes (decisión 3).
            resultado = _resultado("depende", f"su título competencial cita reglas con reparto distinto: {materias}. "
                                              f"{AVISO_DEPENDE}")
        else:
            resultado = _resultado("depende", f"según su título competencial: {materias}. {AVISO_DEPENDE}")
    elif _AUTOORGANIZACION.search(bloque):
        return _resultado("estado", "se dicta con la potestad del Gobierno para organizar la Administración del Estado "
                                    "(artículos 97 o 103 de la Constitución)")
    else:
        return _resultado("sin_dato", "el título competencial no cita reglas del artículo 149 de la Constitución")
    if reglas:
        resultado["reglas"] = reglas
    return resultado


def competencias(norma, texto=None):
    """Para la ficha: {"a_quien", "quien_aplica"[, "ambito_aplicacion", "titulo_competencial"]}.

    Para la web, cada respuesta lleva además "texto" (la frase de `A_QUIEN` o `QUIEN_APLICA`) y, si cita
    reglas del 149, "detalle_reglas" con el reparto y el matiz de cada una; con «depende», "aviso"."""
    a_quien = a_quien_obliga(norma)
    quien = quien_la_aplica(norma, texto, a_quien)
    a_quien = {**a_quien, "texto": A_QUIEN[a_quien["valor"]]}
    quien = {**quien, "texto": QUIEN_APLICA[quien["valor"]]}
    if quien.get("reglas"):
        quien["detalle_reglas"] = [{"regla": r, "materia": REGLAS_149[r][1], "reparto": REGLAS_149[r][0],
                                    **({"matiz": REGLAS_149[r][2]} if REGLAS_149[r][2] else {})}
                                   for r in quien["reglas"] if r in REGLAS_149]
    if quien["valor"] == "depende":
        quien["aviso"] = AVISO_DEPENDE
    datos = {"a_quien": a_quien, "quien_aplica": quien}
    # La disposición del título competencial entera (con los apartados que siguen al primero), si añade algo:
    # para que «¿Con qué competencia?» cite lo mismo que lee «¿Quién la aplica?».
    competencia = (norma.get("textos_oficiales") or {}).get("competencia")
    bloque = bloque_competencial(norma, texto) if texto else ""
    if competencia and bloque.count("\n") > competencia["texto"].count("\n"):
        datos["titulo_competencial"] = {"texto": bloque, "reglas": reglas_149(bloque)}
    ambito = ambito_de_aplicacion(texto) if texto else None
    if ambito:
        datos["ambito_aplicacion"] = ambito
    return datos


def resumen(carpeta_normas="datos/normas", carpeta_crudo="datos/crudo/normas"):
    """Cuántas normas caen en cada valor (para validar las reglas contra los datos). No escribe nada."""
    import json
    from collections import Counter
    from pathlib import Path

    from boe.guardar import texto_de_xml

    cuentas = {"a_quien": Counter(), "quien_aplica": Counter(), "ambito_aplicacion": Counter()}
    for archivo in sorted(Path(carpeta_normas).glob("*.json")):
        norma = json.loads(archivo.read_text(encoding="utf-8"))
        xml = Path(carpeta_crudo) / f"{norma['id']}.xml"
        datos = competencias(norma, texto_de_xml(xml.read_bytes()) if xml.exists() else None)
        cuentas["a_quien"][datos["a_quien"]["valor"]] += 1
        cuentas["quien_aplica"][datos["quien_aplica"]["valor"]] += 1
        cuentas["ambito_aplicacion"]["con párrafo" if "ambito_aplicacion" in datos else "sin párrafo"] += 1
    return cuentas


def main():
    for campo, cuenta in resumen().items():
        total = sum(cuenta.values())
        print(f"{campo} ({total} normas)")
        for valor, n in cuenta.most_common():
            print(f"  {valor:18} {n:5}  {100 * n / total:5.1f} %")


if __name__ == "__main__":
    main()
