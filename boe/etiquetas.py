"""Paso 3b: etiquetas «De un vistazo» de cada norma, por reglas y con su motivo.

Uso:
    python -m boe.etiquetas             # recalcula las etiquetas de todas las normas de datos/normas

Cinco ejes, siempre por reglas transparentes (sin IA). Cada etiqueta guarda el trozo de texto
o el dato que la ha decidido (`motivos`) para poder auditarla:

    acciones    (lista)  qué hace: crea, modifica, concede ayudas, deroga…  (título y rango)
    dinero      (1 valor) qué hace con el dinero público                    (título y `a_quien`)
    colectivos  (lista)  a quién llega: mayores, vivienda, empleo…          (SOLO el título)
    efecto      (1 valor) cómo le afecta a la gente: el `a_quien` de boe.competencias
    duracion    (1 valor) temporal, de emergencia o «sin plazo conocido»    (título y entrada en vigor)

Más `social`: hay algún colectivo Y el efecto es «Da ayuda o derechos». No es un juicio de valor,
solo un cruce de dos etiquetas.

En los datos se guardan códigos cortos (ver las tablas ACCIONES, DINERO, COLECTIVOS, EFECTOS y
DURACIONES, que traen también el texto para mostrar). La duración sin plazo conocido nunca se
llama «permanente»: que una norma no diga hasta cuándo rige no prueba que sea para siempre.

El campo `etiquetas` se calcula tras `boe.guardar` (necesita `competencias.a_quien`) y se exporta
a la web de forma compacta con `compactas()`; los motivos solo van en el detalle de cada norma.
"""

import json
import re
from pathlib import Path

from boe.clasificar import normalizar

CARPETA_NORMAS = Path("datos/normas")

# ---------- Qué hace (varias) ----------
# (código, texto, patrón sobre el título normalizado). Las de rango no llevan patrón: ver `_acciones`.
ACCIONES = [
    ("corrige", "Corrige errores", r"correccion de (errores|erratas)"),
    ("judicial", "Sentencia o resolución judicial", None),
    ("tratado", "Tratado o acuerdo internacional", None),
    ("deroga", "Deroga", r"\bse deroga"),
    ("prorroga", "Prorroga o amplía plazos", r"se prorroga|prorroga de|amplia(n|cion)? (el )?plazo"),
    ("ayudas", "Concede ayudas o subvenciones",
     r"subvenci|concesion directa|ayudas? (para|a |de |economic|publica)|becas|bases reguladoras"),
    ("precios", "Fija precios, tarifas o tipos", r"precios?\b|tarifa|peaje|tipos? de interes|cuantias?\b|salario minimo|revaloriza"),
    ("nombra", "Nombra o cesa personas",
     r"se nombra|nombramiento|\bceses? (de|del|como) (la |el |los |las )?"
     r"(director|presidente|vocal|subdirector|secretari|delegad|magistrad|consejer|ministr|embajador|cargo|"
     r"fiscal|juez|jueces|miembros?|titular|gobernador|jefe|personal|funcionari)|concurso de meritos|libre designacion|convoca (el )?proceso|oposicion"),
    ("crea", "Crea o regula algo nuevo",
     r"por (la|el) que se (regula|establece|crea|aprueba el reglamento|aprueban? las? normas)|^ley (organica )?de "),
    ("modifica", "Modifica otra norma", r"por (la|el) que se (modifica|modifican|adapta)"),
    ("aprueba", "Aprueba un plan, convenio o modelo", r"convenio|plan (estrategico|nacional|estatal)|modelo|se aprueban? (un |el |la |los |las )?(plan|planes|convenio)"),
    ("emergencia", "Menciona una emergencia", r"emergencia|catastrofe|calamidad|\bdana\b|incendio|volcan|inundacion"),
]
RANGOS_JUDICIALES = ("Sentencia", "Providencia", "Auto")

# ---------- Dinero (un valor) ----------
DINERO = {
    "concede": "Concede o reparte dinero",
    "recauda": "Trata de impuestos o tasas",
    "presupuesto": "Presupuesto o crédito",
    "pagos": "Fija pagos a personas",
    "nada": "No mueve dinero directamente",
}
_PALABRAS_DINERO = (r"subvenci|\bayudas?\b|\bbecas?\b|concesion directa|\bbonos?\b|prestacion(es)? economica|"
                    r"\bpremios?\b|\bsubsidio")
_DINERO_REGLAS = [
    ("recauda", r"impuesto|\btribut(o|os|aria|arias|ario|arios)\b|tasas?\b|deducciones? (fiscal|en la cuota|del impuesto)"
                r"|bonificacion(es)? (fiscal|de(l)? (impuesto|cuota)|en la cuota)|exencion(es)? (fiscal|de(l)? impuesto)"
                r"|irpf|\biva\b"),
    ("presupuesto", r"presupuest|credito extraordinario|suplemento de credito|creditos? (presupuestari|ampliable|iniciales)"),
    ("pagos", r"pension|prestacion|subsidio|indemnizacion|salario"),
]

# ---------- A quién llega (varios; solo por el título) ----------
COLECTIVOS = [
    ("mayores", "Personas mayores", r"\bmayores\b|\bjubilacion\b|\benvejecimiento\b"),
    ("discapacidad", "Discapacidad o dependencia", r"\bdiscapacidad\b|\bdependencia\b"),
    ("familias", "Familias, infancia y juventud",
     r"\bfamilias?\b(?! (de productos|profesional))|\bmenores\b|\binfancia\b|\bjuventud\b|\bnatalidad\b|\bcrianza\b"),
    ("mujeres", "Mujeres e igualdad", r"\bigualdad\b|\bviolencia de genero\b|\bmujeres?\b"),
    ("vivienda", "Vivienda", r"\bvivienda|\balquiler|\bhipoteca"),
    ("salud", "Salud", r"\bsanitari|\bsanidad\b|\bsalud\b|\bmedicamento"),
    ("educacion", "Educación y becas", r"\beducacion\b|\bbecas?\b|\bescolar|\buniversitari"),
    ("empleo", "Empleo y trabajo", r"\bempleo\b|\bdesempleo\b|\btrabajador|\bsalario|\blaboral|\bseguridad social\b"),
    ("migracion", "Migración y asilo", r"\binmigra|\bextranjer|\brefugi|\basilo\b|\bprotec[a-z]* internacional"),
    ("pobreza", "Pobreza y exclusión", r"\bpobreza\b|\bvulnerab|\bingreso minimo|\bexclusion social\b|\bservicios sociales\b"),
]

# El título suele empezar «Resolución de …, de la Universidad X / Dirección General de Y, por la que…»: el organismo
# emisor no dice a quién llega la norma. Se mira solo lo que viene tras «por la que/por el que»; si no hay, se
# quitan los organismos conocidos.
_POR_QUE = re.compile(r"\bpor (la|el|lo) que\b")
_ORGANISMOS = re.compile(r"tesoreria general de la seguridad social|instituto nacional de la seguridad social"
                         r"|instituto social de la marina|\buniversidad (politecnica |autonoma |complutense )?(de|del) [a-z]+( [a-z]+)?")


def _objeto(titulo):
    """La parte del título que dice qué hace la norma, sin el organismo emisor."""
    m = _POR_QUE.search(titulo)
    if m:
        return titulo[m.start():]
    return _ORGANISMOS.sub(" ", titulo)

# ---------- Efecto en mí (el `a_quien` de boe.competencias) ----------
EFECTOS = {
    "ayuda": "Da ayuda o derechos",
    "general": "Obliga o regula a todos",
    "sector": "Obliga a un sector",
    "administraciones": "Organización interna",
    "exterior": "Relaciones internacionales",
    "tribunal": "Decisión judicial",
    "corrige": "Corrección",
    "informa": "Solo informa",
    "caso_concreto": "Caso concreto",
    "sin_dato": "Sin dato",
}

# ---------- Duración ----------
DURACIONES = {
    "temporal": "Temporal",
    "emergencia": "Menciona una emergencia",
    "sin_plazo": "Sin plazo conocido",
}
_TEMPORAL = (r"vigente hasta|vigencia hasta|vigencia de (un|dos|tres|cuatro|cinco|seis|\d+) (ano|anos|mes|meses|dia|dias)\b"
             r"|hasta el \d+ de|durante (el|los) (ano|anos|ejercicio)\b|presupuestos?[a-z ]{0,40}ejercicio \d{4}"
             r"|presupuestos generales|para el ano|ano 20\d\d$")
_EMERGENCIA = r"emergencia|catastrofe|\bdana\b|incendio|volcan"
# «plan de prevención de incendios»: la prevención no es una emergencia
_PREVENCION = re.compile(r"\b(plan(es)? (de )?)?(prevencion|lucha|proteccion)( de| contra)?( los)? incendios?( forestales?)?")


def _buscar(patron, texto):
    """El trozo de `texto` que casa con `patron` (para el motivo), o None."""
    m = re.search(patron, texto)
    return m.group(0).strip() if m else None


def _acciones(norma, titulo):
    """Devuelve ({código: motivo}) en el orden de la tabla."""
    rango = norma.get("rango") or ""
    hechas = {}
    for codigo, _texto, patron in ACCIONES:
        if codigo == "judicial":
            if rango in RANGOS_JUDICIALES:
                hechas[codigo] = f"rango: {rango}"
        elif codigo == "tratado":
            if rango == "Acuerdo Internacional":
                hechas[codigo] = f"rango: {rango}"
        elif codigo == "corrige" and rango.startswith("Correc"):
            hechas[codigo] = f"rango: {rango}"
        elif codigo == "modifica" and rango in RANGOS_JUDICIALES:
            continue  # «recurso contra la ley que modifica…»: la resolución judicial no modifica nada
        else:
            trozo = _buscar(patron, _PREVENCION.sub(" ", titulo) if codigo == "emergencia" else titulo)
            if trozo:
                hechas[codigo] = f"título: «{trozo}»"
    return hechas


def _dinero(a_quien, titulo, acciones):
    # Que el efecto sea «ayuda» (p. ej. reconocer derechos) no basta: tiene que haber palabras de dinero
    if "ayudas" in acciones:
        return "concede", acciones["ayudas"]
    if a_quien == "ayuda":
        trozo = _buscar(_PALABRAS_DINERO, titulo)
        if trozo:
            return "concede", f"efecto «Da ayuda o derechos» y título: «{trozo}»"
    # «precios de venta, antes de impuestos» (carburantes, gas): el impuesto es una referencia, no lo que se fija
    titulo = re.sub(r"(antes|sin|incluidos?|excluidos?) (de |los )?impuestos?", "", titulo)
    for codigo, patron in _DINERO_REGLAS:
        trozo = _buscar(patron, titulo)
        if trozo:
            return codigo, f"título: «{trozo}»"
    return "nada", "sin palabras de dinero en el título"


def _colectivos(titulo):
    """Solo del título: las materias oficiales son tantas que casi toda norma acababa con colectivo."""
    hechos = {}
    titulo = _objeto(titulo)
    for codigo, _texto, patron in COLECTIVOS:
        trozo = _buscar(patron, titulo)
        if trozo:
            hechos[codigo] = f"título: «{trozo}»"
    return hechos


def _duracion(titulo, entrada_en_vigor):
    trozo = _buscar(_TEMPORAL, f"{titulo} {entrada_en_vigor}")
    if trozo:
        return "temporal", f"«{trozo}»"
    trozo = _buscar(_EMERGENCIA, _PREVENCION.sub(" ", titulo))
    if trozo:
        return "emergencia", f"título: «{trozo}»"
    return "sin_plazo", "ni el título ni la entrada en vigor dicen hasta cuándo rige"


def etiquetar(norma):
    """Devuelve el campo `etiquetas` de una norma (no la modifica)."""
    titulo = normalizar(norma.get("titulo"))
    a_quien = ((norma.get("competencias") or {}).get("a_quien") or {}).get("valor")
    efecto = a_quien if a_quien in EFECTOS else "sin_dato"
    vigor = normalizar(((norma.get("textos_oficiales") or {}).get("entrada_en_vigor") or {}).get("texto"))

    acciones = _acciones(norma, titulo)
    dinero, motivo_dinero = _dinero(a_quien, titulo, acciones)
    colectivos = _colectivos(titulo)
    duracion, motivo_duracion = _duracion(titulo, vigor)
    return {
        "acciones": list(acciones),
        "dinero": dinero,
        "colectivos": list(colectivos),
        "efecto": efecto,
        "duracion": duracion,
        "social": bool(colectivos) and efecto == "ayuda",
        "motivos": {
            "acciones": acciones,
            "dinero": motivo_dinero,
            "colectivos": colectivos,
            "efecto": ((norma.get("competencias") or {}).get("a_quien") or {}).get("motivo") or "sin dato",
            "duracion": motivo_duracion,
        },
        "metodo": "reglas",
    }


def etiquetar_carpeta(carpeta=CARPETA_NORMAS):
    """Recalcula `etiquetas` en todos los JSON de `carpeta` (reglas baratas y deterministas)."""
    resultado = []
    for archivo in sorted(Path(carpeta).glob("*.json")):
        norma = json.loads(archivo.read_text(encoding="utf-8"))
        norma["etiquetas"] = etiquetar(norma)
        archivo.write_text(json.dumps(norma, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        resultado.append(norma)
    return resultado


# ---------- Para la web ----------
def compactas(etiquetas):
    """Lo que va en los archivos de la web: códigos y sin motivos. None si la norma no tiene etiquetas.
    {"a": acciones, "d": dinero, "c": colectivos, "e": efecto, "u": duración, "s": 1 si es «social»}"""
    if not etiquetas:
        return None
    c = {"a": etiquetas["acciones"], "d": etiquetas["dinero"], "c": etiquetas["colectivos"],
         "e": etiquetas["efecto"], "u": etiquetas["duracion"]}
    if etiquetas.get("social"):
        c["s"] = 1
    return c


def leyenda():
    """Código → texto de cada eje, para `web/datos/etiquetas.json`."""
    return {
        "a": {c: t for c, t, _ in ACCIONES},
        "d": dict(DINERO),
        "c": {c: t for c, t, _ in COLECTIVOS},
        "e": dict(EFECTOS),
        "u": dict(DURACIONES),
    }


def main():
    from collections import Counter
    normas = etiquetar_carpeta()
    print(f"Etiquetadas {len(normas)} normas.")
    cuentas = {"acciones": Counter(), "dinero": Counter(), "colectivos": Counter(), "efecto": Counter(), "duracion": Counter()}
    for n in normas:
        e = n["etiquetas"]
        cuentas["acciones"].update(e["acciones"] or ["(sin acción)"])
        cuentas["colectivos"].update(e["colectivos"])
        for eje in ("dinero", "efecto", "duracion"):
            cuentas[eje][e[eje]] += 1
    for eje, cuenta in cuentas.items():
        print(eje, dict(cuenta.most_common()))
    print("con colectivo:", sum(1 for n in normas if n["etiquetas"]["colectivos"]),
          "· social:", sum(1 for n in normas if n["etiquetas"]["social"]))


if __name__ == "__main__":
    main()
