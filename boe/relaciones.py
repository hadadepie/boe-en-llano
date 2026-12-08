"""Las «relaciones posteriores» de la legislación consolidada del BOE (vida.despues): su catálogo
cerrado y lo que la web hace con cada una.

El catálogo es el de https://www.boe.es/datosabiertos/api/datos-auxiliares/relaciones-posteriores
(consultado el 8 de diciembre de 2026), copiado tal cual. Si el BOE añade una relación,
`python -m boe.avisos` lo dice.

DECLARA_DESPUES y NOTAS_SIN_VIGENCIA son copia de los patrones de web/app.js (tests/test_avisos.py
comprueba que coinciden).
"""

import re

_CATALOGO_BOE = {
    "201": "CORRECCIÓN de errores", "202": "CORRECCIÓN de erratas", "203": "SE CORRIGEN errores",
    "204": "SE CORRIGEN erratas", "210": "SE DEROGA", "211": "SE DEROGA lo indicado",
    "212": "SE DEROGA con la excepción indicada", "213": "SE DEROGA en cuanto se oponga",
    "214": "SE DEROGA en la forma indicada", "215": "SE DEROGA parcialmente", "216": "Se DEROGA de forma reiterada",
    "217": "SE DEROGA tácitamente ", "220": "SE ANULA", "221": "SE ANULAN las ediciones anteriores de las normas",
    "230": "SE DEJA SIN EFECTO", "231": "SE SUSPENDE", "235": "SE SUPRIME", "245": "SE SUSTITUYE",
    "247": "SE PUBLICA Enmienda", "270": "SE MODIFICA", "271": "SE MODIFICA el plan",
    "272": "SE MODIFICAN determinados preceptos", "300": "SE PUBLICA", "301": "SE PUBLICA  Acuerdo de convalidación",
    "303": "SE PUBLICA el texto revisado", "330": "-", "331": "SE DICTA EN RELACIÓN", "400": "SE ACEPTA",
    "401": "SE PRORROGA", "402": "SE INTERPRETA", "404": "SE ACTUALIZA", "406": "SE AMPLÍA", "407": "SE AÑADE",
    "408": "SE COMPLETA", "420": "SE APRUEBA", "421": "SE AUTORIZA", "422": "SE RATIFICA", "426": "SE TRANSPONE",
    "427": "SE TRANSPONE parcialmente", "430": "ADHESIÓN", "440": "SE DICTA DE CONFORMIDAD", "470": "SE DECLARA",
    "480": "SE DECLARA la vigencia", "490": "SE DESARROLLA", "520": "Conflicto", "530": "Cuestión",
    "540": "SE DISPONE el cumplimiento de la Sentencia", "552": "Recurso", "693": "SE DICTA", "694": "Recurso",
}


def limpiar(texto):
    return re.sub(r"\s+", " ", (texto or "")).strip().lstrip(",").strip()


def normalizar(relacion):
    """El texto de una relación tal como se guarda en vida.despues: «SE DEROGA» → «Se deroga»."""
    texto = limpiar(relacion)
    return texto[:1].upper() + texto[1:].lower()


CATALOGO = {codigo: normalizar(texto) for codigo, texto in _CATALOGO_BOE.items()}
# «Recurso» tiene dos códigos (552 y 694): por el texto sale el primero.
_POR_TEXTO = {}
for _codigo, _texto in CATALOGO.items():
    _POR_TEXTO.setdefault(_texto, _codigo)


def codigo_de(hecho):
    """El código de un hecho de vida.despues o, si no lo trae (datos ya guardados), el de su texto."""
    return str(hecho.get("codigo") or "") or _POR_TEXTO.get(hecho.get("relacion"))


DEROGACIONES = frozenset(str(c) for c in range(210, 218))
SE_ANULA = "220"
SE_DEJA_SIN_EFECTO = "230"
SE_SUSPENDE = "231"
SE_DECLARA = "470"

# Lo que web/app.js trata: las de GRUPOS_DESPUES y las dos que van aparte («Se declara», con su regla, y la
# publicación de la convalidación, que ya va en su paso).
EN_GRUPOS_WEB = DEROGACIONES | {SE_ANULA, SE_DEJA_SIN_EFECTO, SE_SUSPENDE, "552", "694", "530", "520", "270", "407", "245", "235", "406",
                                "404", "401", "440", "331", "490", "201", "202", "203", "204"}
APARTE_EN_WEB = frozenset({SE_DECLARA, "301"})
TEXTOS_TRATADOS = frozenset(CATALOGO[c] for c in EN_GRUPOS_WEB | APARTE_EN_WEB)

DECLARA_DESPUES = re.compile(r"^(?:en (?:el|la) (?:recurso|cuestión)[^,]*,\s*)?(?:conforme al fj[^,]*,\s*)?(la nulidad|la inconstitucionalidad y nulidad|la inconstitucionalidad)\b", re.IGNORECASE)
NOTAS_SIN_VIGENCIA = (
    re.compile(r"^Esta (norma|disposición) ha dejado de estar vigente"),
    re.compile(r"^Esta (norma|disposición) se entiende implícitamente derogada"),
)


def declaracion(texto):
    """«nulidad», «inconstitucionalidad» o None: lo que dice un «Se declara» (como declaracionTribunal en app.js)."""
    casa = DECLARA_DESPUES.search(texto or "")
    if not casa:
        return None
    # «la inconstitucionalidad de…, y la inconstitucionalidad y nulidad de…» también anula.
    nula = casa.group(1).lower() == "la nulidad" or "inconstitucionalidad y nulidad" in texto.lower()
    return "nulidad" if nula else "inconstitucionalidad"
