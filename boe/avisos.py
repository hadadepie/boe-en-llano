"""Avisos: lo que el BOE anota sobre las normas y la web quizá no está contando bien.

Uso:
    python -m boe.avisos

No cambia nada ni falla nunca (la Action lo ejecuta tras descargar). Revisa datos/normas:
  - relaciones posteriores fuera del catálogo del BOE o que la web no trata;
  - normas que el BOE da por derogadas, anuladas o con la vigencia agotada («marcas») sin que
    «Después» lo diga;
  - «Se declara» que no se reconoce, o que menciona la nulidad o la inconstitucionalidad sin
    empezar por ella;
  - notas del BOE sobre derogación, nulidad, vigencia o suspensión que no encajan en lo conocido.
En GitHub Actions, además, cada aviso sale como «::warning::» y en el resumen de la ejecución.
"""

import json
import os
import re
import sys
from pathlib import Path

from boe import exportar, relaciones

CARPETA_DATOS = Path("datos")

# «Se declara» que la web no cuenta a propósito: desestimación, pérdida sobrevenida de objeto y suspensión.
DECLARA_EXCLUIDAS = re.compile(
    r"^(?:en (?:el|la) (?:recurso|cuestión)[^,]*,\s*)?(?:conforme al fj[^,]*,\s*)?"
    r"(?:(?:su|la) desestimación|(?:la extinción por )?la pérdida sobrevenida (?:del|de) objeto"
    r"|el (?:mantenimiento|levantamiento) de (?:la )?suspensión|la suspensión cautelar)\b", re.IGNORECASE)
_NOMBRE_DEL_ASUNTO = re.compile(r"(?:recurso|cuestión) de inconstitucionalidad", re.IGNORECASE)
_NULIDAD = re.compile(r"\binconstitucional(?:es|idad)?\b|\bnulidad\b|\bnul[oa]s?\b", re.IGNORECASE)

NOTA_QUE_IMPORTA = re.compile(r"derog|\banul|nulidad|\bnul[oa]s?\b|vigencia|vigente|sin efecto|suspen", re.IGNORECASE)
# Familias de notas que no dicen que la norma haya dejado de regir (vistas en los datos).
NOTAS_EXCLUIDAS = tuple(re.compile(p) for p in (
    r"^(?:Entrada en vigor|Efectos|Aplicable)\b",
    r"^Vigencia(?:,? en (?:la forma|los términos)| hasta| exclusiva)\b",
    r"^Esta (?:norma|disposición) dejará de estar vigente",
    # Sobre la derogación de OTRAS normas.
    r"^La derogación (?:del|de la|de los|de las) (?!presente\b|esta\b).+\bse establece (?:por|de acuerdo)\b",
    r"^La derogación del (?:Real )?Decreto \d+/\d{4}, de [^,]+, tiene efectos desde\b",
    r"^El dejar sin efecto la derogación\b",
    r"^Contiene\s*:\s*relación de normas derogadas",
))


def _relaciones_sin_tratar(vida):
    vistas = set()
    for h in vida.get("despues") or []:
        codigo, texto = relaciones.codigo_de(h), h.get("relacion")
        if codigo not in relaciones.CATALOGO:
            vistas.add(f"relación fuera del catálogo del BOE: «{texto}» (código {codigo or 'desconocido'})")
        elif texto not in relaciones.TEXTOS_TRATADOS:  # la web decide por el texto
            vistas.add(f"relación que la web no trata: «{texto}» (código {codigo})")
    return sorted(vistas)


def _la_tarjeta_lo_dice(vida, sentencias):
    """¿Dice «Después» que algo de la norma ya no rige? (como pasoDespues en web/app.js)."""
    if any(s["resultado"] == "nulidad" for s in sentencias):
        return True
    con_sentencia = {s["id"] for s in sentencias}
    for h in vida.get("despues") or []:
        if h.get("id") in con_sentencia:
            continue
        codigo = relaciones.codigo_de(h)
        if codigo in relaciones.DEROGACIONES or codigo in (relaciones.SE_ANULA, relaciones.SE_DEJA_SIN_EFECTO):
            return True
        if codigo == relaciones.SE_DECLARA and relaciones.declaracion(h.get("texto")):
            return True
    return any(p.search(t) for p in relaciones.NOTAS_SIN_VIGENCIA for t in vida.get("notas") or [])


def _marcas_sin_senal(vida, sentencias):
    marcas = sorted(m for m, activa in (vida.get("marcas") or {}).items() if activa)
    if not marcas or _la_tarjeta_lo_dice(vida, sentencias):
        return []
    return [f"el BOE la marca como {', '.join(m.replace('_', ' ') for m in marcas)} y «Después» no lo dice"]


def _declaraciones_raras(vida):
    avisos = []
    for h in vida.get("despues") or []:
        texto = h.get("texto") or ""
        if relaciones.codigo_de(h) != relaciones.SE_DECLARA or relaciones.declaracion(texto):
            continue
        if not DECLARA_EXCLUIDAS.search(texto):
            avisos.append(f"«Se declara» sin reconocer: «{texto}»")
        elif _NULIDAD.search(_NOMBRE_DEL_ASUNTO.sub("", texto)):
            avisos.append(f"«Se declara» que menciona nulidad o inconstitucionalidad y la web no la cuenta: «{texto}»")
    return avisos


def _notas_raras(vida):
    return [f"nota del BOE sin reconocer: «{t}»" for t in vida.get("notas") or []
            if NOTA_QUE_IMPORTA.search(t)
            and not any(p.search(t) for p in (*relaciones.NOTAS_SIN_VIGENCIA, *NOTAS_EXCLUIDAS))]


def revisar(normas, sentencias=()):
    """Lista de avisos «id: qué», a partir de las normas guardadas y las sentencias del Constitucional."""
    por_norma = {}
    for s in sentencias:
        for j in s.get("normas") or []:
            por_norma.setdefault(j["id"], []).append({"id": s["id"], "resultado": j["resultado"]})
    avisos = []
    for n in normas:
        vida = n.get("vida") or {}
        for aviso in (_relaciones_sin_tratar(vida) + _marcas_sin_senal(vida, por_norma.get(n["id"], []))
                      + _declaraciones_raras(vida) + _notas_raras(vida)):
            avisos.append(f"{n['id']}: {aviso}")
    return avisos


def leer_y_revisar(carpeta_datos=CARPETA_DATOS):
    carpeta_datos = Path(carpeta_datos)
    normas, avisos = [], []
    for archivo in sorted((carpeta_datos / "normas").glob("*.json")):
        try:
            normas.append(json.loads(archivo.read_text(encoding="utf-8")))
        except (OSError, ValueError) as error:
            avisos.append(f"{archivo.name}: no se puede leer ({error.__class__.__name__})")
    return avisos + revisar(normas, exportar.leer_sentencias_tc(carpeta_datos))


def publicar(avisos):
    """A la salida y, en GitHub Actions, como anotaciones y resumen de la ejecución."""
    en_action = bool(os.environ.get("GITHUB_ACTIONS"))
    for aviso in avisos:
        linea = " ".join(aviso.split())
        print(f"::warning::{linea.replace('%', '%25')}" if en_action else linea)
    print(f"Avisos: {len(avisos)}")
    resumen = os.environ.get("GITHUB_STEP_SUMMARY")
    if en_action and resumen:
        lineas = [f"- {' '.join(a.split())}" for a in avisos] or ["Sin avisos."]
        with open(resumen, "a", encoding="utf-8") as f:
            f.write("\n".join(["## Relaciones y marcas del BOE", "", *lineas, ""]))


def main(carpeta_datos=CARPETA_DATOS):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        publicar(leer_y_revisar(carpeta_datos))
    except Exception as error:  # es solo un aviso: nunca para la actualización
        aviso = "::warning::" if os.environ.get("GITHUB_ACTIONS") else ""  # que no quede escondido en el registro
        print(f"{aviso}No se pudieron calcular los avisos ({error.__class__.__name__}: {' '.join(str(error).split())})")


if __name__ == "__main__":
    main()
