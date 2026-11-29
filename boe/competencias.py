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
            return _resultado("tribunal", "el tribunal admite a trámite un recurso: aún no decide nada")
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
        return _resultado("sector", EPIGRAFES_SECTOR[epigrafe])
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
    "comunidad": "La comunidad autónoma",
    "sin_dato": "Sin dato",
}

# Regla del artículo 149.1 de la Constitución → quién la aplica según el propio artículo.
# "estado": el artículo da al Estado toda la materia (legislación y ejecución).
# "compartida": el artículo da al Estado solo las bases, la legislación básica o la legislación
#   «sin perjuicio de su ejecución» por las comunidades.
# Las marcadas «interpretación» en docs/borrador-competencias.md las debe revisar la autora.
REGLAS_149 = {
    "149.1.1.ª": ("compartida", "condiciones básicas de igualdad en los derechos"),
    "149.1.2.ª": ("estado", "nacionalidad, inmigración, extranjería y asilo"),
    "149.1.3.ª": ("estado", "relaciones internacionales"),
    "149.1.4.ª": ("estado", "defensa y Fuerzas Armadas"),
    "149.1.5.ª": ("estado", "Administración de Justicia"),
    "149.1.6.ª": ("estado", "legislación mercantil, penal, penitenciaria y procesal"),
    "149.1.7.ª": ("compartida", "legislación laboral, sin perjuicio de su ejecución por las comunidades"),
    "149.1.8.ª": ("estado", "legislación civil (con los derechos civiles forales o especiales)"),
    "149.1.9.ª": ("estado", "propiedad intelectual e industrial"),
    "149.1.10.ª": ("estado", "aduanas, aranceles y comercio exterior"),
    "149.1.11.ª": ("compartida", "sistema monetario; bases de la ordenación del crédito, la banca y los seguros"),
    "149.1.12.ª": ("estado", "pesas y medidas y hora oficial"),
    "149.1.13.ª": ("compartida", "bases y coordinación de la planificación general de la economía"),
    "149.1.14.ª": ("estado", "Hacienda general y deuda del Estado"),
    "149.1.15.ª": ("compartida", "fomento y coordinación general de la investigación"),
    "149.1.16.ª": ("compartida", "sanidad exterior, bases y coordinación de la sanidad, productos farmacéuticos"),
    "149.1.17.ª": ("compartida", "legislación básica y régimen económico de la Seguridad Social"),
    "149.1.18.ª": ("compartida", "bases del régimen jurídico de las administraciones, procedimiento y contratos"),
    "149.1.19.ª": ("estado", "pesca marítima (la ordenación del sector, con las comunidades)"),
    "149.1.20.ª": ("estado", "marina mercante, puertos y aeropuertos de interés general, espacio aéreo"),
    "149.1.21.ª": ("estado", "transportes de más de una comunidad, tráfico, correos y telecomunicaciones"),
    "149.1.22.ª": ("estado", "aguas y electricidad que pasan de una comunidad a otra"),
    "149.1.23.ª": ("compartida", "legislación básica de medio ambiente, montes y vías pecuarias"),
    "149.1.24.ª": ("estado", "obras públicas de interés general o de más de una comunidad"),
    "149.1.25.ª": ("compartida", "bases del régimen minero y energético"),
    "149.1.26.ª": ("estado", "armas y explosivos"),
    "149.1.27.ª": ("compartida", "normas básicas de prensa, radio, televisión y medios de comunicación"),
    "149.1.28.ª": ("estado", "patrimonio cultural frente a la exportación y el expolio; museos y archivos estatales"),
    "149.1.29.ª": ("estado", "seguridad pública (con las policías autonómicas)"),
    "149.1.30.ª": ("compartida", "títulos académicos y normas básicas de la educación"),
    "149.1.31.ª": ("estado", "estadística para fines estatales"),
    "149.1.32.ª": ("estado", "autorización de referendos"),
    "149.2": ("compartida", "el servicio de la cultura (también de las comunidades)"),
}

# «Este real decreto tiene carácter básico», «constituye legislación básica», «normativa básica»…
_CARACTER_BASICO = re.compile(
    r"car[áa]cter (?:de )?(?:legislaci[óo]n |norma(?:tiva)? |normas )?b[áa]sic"
    r"|constituye(?:n)? (?:legislaci[óo]n|normativa|norma) b[áa]sica"
    r"|(?:tiene|tienen|tendr[áa]n?) (?:la )?consideraci[óo]n de (?:legislaci[óo]n|normativa) b[áa]sica", re.I)
_NO_BASICO = re.compile(r"\bno tiene(?:n)? (?:el )?car[áa]cter (?:de )?(?:legislaci[óo]n |normativa )?b[áa]sic", re.I)
# Fin del bloque de la disposición: el siguiente encabezado.
_ENCABEZADO = re.compile(r"^(?:Disposici[óo]n|Art[íi]culo|Cap[íi]tulo|T[íi]tulo|Anexo|ANEXO)\b")
MAX_BLOQUE = 8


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
        if _ENCABEZADO.match(p):
            break
        partes.append(p)
    return "\n".join(partes)


# «149.1.21.º» (con º) y «artículo 149, apartado 1, numerales 15.ª y 16.ª»: `extractos.articulos_149` no las lee.
_ORDINAL_MASCULINO = re.compile(r"(149\.\s*1\.?\s*\d{1,2}\.?\s*)º|(?<![\d.])(\d{1,2}\.?\s*)º")
_APARTADO_1 = re.compile(r"art[íi]culo 149,? apartado 1,?", re.I)
_AUTOORGANIZACION = re.compile(r"art[íi]culo (?:97|103(?:\.2)?) de la Constituci[óo]n|autoorganizaci[óo]n", re.I)


def reglas_149(bloque):
    """Reglas del artículo 149 que cita el bloque, como `extractos.articulos_149` y con dos formas más."""
    normalizado = _ORDINAL_MASCULINO.sub(lambda m: (m.group(1) or m.group(2)) + "ª", bloque)
    normalizado = _APARTADO_1.sub("artículo 149.1", normalizado)
    return extractos.articulos_149(normalizado)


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
        valor = "compartida" if "compartida" in repartos else "estado"
        materias = "; ".join(f"{r} ({REGLAS_149[r][1]})" for r in reglas)
        resultado = _resultado(valor, f"según su título competencial: {materias}")
    elif _AUTOORGANIZACION.search(bloque):
        return _resultado("estado", "se dicta con la potestad del Gobierno para organizar la Administración del Estado "
                                    "(artículos 97 o 103 de la Constitución)")
    else:
        return _resultado("sin_dato", "el título competencial no cita reglas del artículo 149 de la Constitución")
    if reglas:
        resultado["reglas"] = reglas
    return resultado


def competencias(norma, texto=None):
    """Los tres datos juntos, para la ficha: {"a_quien", "quien_aplica"[, "ambito_aplicacion"]}."""
    a_quien = a_quien_obliga(norma)
    datos = {"a_quien": a_quien, "quien_aplica": quien_la_aplica(norma, texto, a_quien)}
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
