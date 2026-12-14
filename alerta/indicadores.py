"""Estados de la alerta según `alerta/LIBRO_DE_CODIGOS.md`, y una página local para verlos.

Uso: python -m alerta.indicadores   (lee datos/alerta/*.json; antes, alerta.decretos, alerta.organos y alerta.reglas)

Escribe `datos/alerta/alerta.json` y `alerta/alerta.html`. La página es local, sin recursos externos, y no se
publica en la web.
"""

import html
import json
import statistics
from datetime import date
from pathlib import Path

from boe import renovaciones_detectar

CARPETA_DATOS = Path("datos")
VERSION = "0.2"
PERIODO_UMBRAL = (1983, 2015)
DIAS_ROJO_ORGANOS = 365
DIAS_ANTES_ELECCIONES = 365
TRES_QUINTOS = 210
URL_DOC = "https://www.boe.es/buscar/doc.php?id={id}"


def fecha_es(iso):
    """«2025-12-16» → «16/12/2025»."""
    return "/".join(reversed(iso.split("-"))) if iso else iso


def percentil_90(valores):
    return statistics.quantiles(valores, n=10, method="inclusive")[8]


def indicador_decretos(serie, hoy):
    por_anio = {f["anio"]: f["n"] for f in serie["por_anio"]}
    desde, hasta = PERIODO_UMBRAL
    umbral = percentil_90([por_anio[a] for a in range(desde, hasta + 1)])
    actual = por_anio.get(hoy.year, 0)
    anterior = por_anio.get(hoy.year - 1)
    return {
        "id": "decretos", "nombre": "Gobernar por decreto",
        "estado": "rojo" if actual > umbral else "sin alerta",
        "valor": f"{actual} decretos-ley en {hoy.year} (hasta el {hoy:%d/%m}); {anterior} en {hoy.year - 1}",
        "umbral": f"más de {umbral:.1f} al año (percentil 90 de {desde}-{hasta})".replace(".", ","),
        "no_dice": "El número no dice si cada decreto-ley era urgente ni si el Congreso lo convalidó.",
        "serie": serie["por_anio"], "umbral_valor": umbral,
    }


def indicador_organos(organos):
    filas = [dict(f, organo="CGPJ") for f in organos["cgpj"]["retrasos"]] + \
            [dict(f, organo="Tribunal Constitucional") for f in organos["tc"]["retrasos"]]
    pendientes = [f for f in filas if f.get("pendiente")]
    peor = max(pendientes, key=lambda f: f["dias_retraso"], default=None)
    rojo = bool(peor and peor["dias_retraso"] > DIAS_ROJO_ORGANOS)
    if peor:
        tramo = f" (tercio del {peor['serie']})" if peor["serie"] else ""
        valor = f"{peor['organo']}{tramo}: mandato vencido el {fecha_es(peor['fin_mandato'])}, {peor['dias_retraso']} días sin renovar"
    else:
        valor = "Ningún mandato vencido sin renovar"
    return {
        "id": "organos", "nombre": "Órganos de control: renovación a tiempo",
        "estado": "rojo" if rojo else "sin alerta", "valor": valor,
        "umbral": f"un mandato vencido hace más de {DIAS_ROJO_ORGANOS} días sin renovar",
        "no_dice": "El retraso no dice por qué ocurre ni a quién corresponde: el acuerdo lo necesitan varias fuerzas.",
        "filas": sorted(filas, key=lambda f: f["fin_mandato"]),
    }


def indicador_reglas(reglas, hoy):
    """Rojo si una reforma de la LOREG en vigor en los últimos 12 meses entró menos de 12 meses antes de unas generales.

    La votación (tres quintos = 210 de 350) es contexto: no cambia el estado.
    """
    filas = reglas["reformas"]
    for f in filas:
        f["cerca"] = f["dias_antes"] is not None and f["dias_antes"] < DIAS_ANTES_ELECCIONES
        v = f.get("votacion")
        if v:
            v["tres_quintos"] = v["a_favor"] >= TRES_QUINTOS
    recientes = [f for f in filas if 0 <= (hoy - date.fromisoformat(f["vigor"])).days <= 365]
    rojas = [f for f in recientes if f["cerca"]]
    cerca = sum(f["cerca"] for f in filas)
    if rojas:
        f = rojas[-1]
        valor = (f"{f['norma']} entró en vigor el {fecha_es(f['vigor'])}, {f['dias_antes']} días antes de las "
                 f"elecciones generales del {fecha_es(f['elecciones'])}")
    else:
        valor = "Ninguna reforma de la LOREG en los últimos 12 meses a menos de un año de unas elecciones generales"
    return {
        "id": "reglas", "nombre": "Reglas del juego: reformas de la ley electoral",
        "estado": "rojo" if rojas else "sin alerta", "valor": valor,
        "umbral": f"una reforma de la LOREG que entra en vigor menos de {DIAS_ANTES_ELECCIONES} días antes de unas "
                  f"elecciones generales. Desde 1985, {cerca} de {len(filas)} reformas lo cumplen",
        "no_dice": ("Cuenta cualquier cambio de la LOREG, también los técnicos, y no dice si la reforma afectó a "
                    "esas elecciones. La votación (tres quintos son 210 votos) se da como contexto: una ley "
                    "orgánica solo necesita 176, y aprobarla con menos de 210 no es irregular."),
        "filas": filas,
    }


def estado_general(indicadores):
    rojos = sum(i["estado"] == "rojo" for i in indicadores)
    return "alerta" if rojos >= 2 else "vigilancia" if rojos == 1 else "sin alerta"


def calcular(carpeta_datos=CARPETA_DATOS, hoy=None):
    hoy = hoy or date.today()
    leer = lambda nombre: json.loads((Path(carpeta_datos) / "alerta" / nombre).read_text(encoding="utf-8"))
    indicadores = [indicador_decretos(leer("decretos_ley_por_anio.json"), hoy),
                   indicador_organos(leer("organos.json")), indicador_reglas(leer("reglas.json"), hoy)]
    # Aviso aparte (T10): no es un indicador y no cuenta para el estado. Solo lo que aún no está en las tablas curadas.
    try:
        posibles = renovaciones_detectar.pendientes(carpeta_datos)
    except Exception as e:  # el aviso nunca impide generar el resto de la alerta
        print(f"Aviso: no se pudieron calcular las posibles renovaciones ({type(e).__name__}).")
        posibles = []
    return {"version": VERSION, "calculado": hoy.isoformat(), "estado": estado_general(indicadores),
            "indicadores": indicadores, "posibles_renovaciones": posibles}


# ---------- página local ----------

def _e(texto):
    return html.escape(str(texto))


def _enlace(ref):
    return f'<a href="{URL_DOC.format(id=ref)}">{_e(ref)}</a>'


def _tabla_decretos(i):
    filas = "".join(
        f"<tr><td>{f['anio']}</td><td class=n>{f['n']}</td><td>{'' if f['n'] <= i['umbral_valor'] else 'por encima'}</td>"
        f"<td>{_e(', '.join(map(str, f['faltan']))) if f['faltan'] else ''}</td></tr>" for f in reversed(i["serie"]))
    return ("<table><thead><tr><th>Año</th><th>Decretos-ley</th><th>Umbral</th>"
            "<th>Números sin encontrar en el BOE</th></tr></thead><tbody>" + filas + "</tbody></table>")


def _tabla_organos(i):
    filas = "".join(
        f"<tr><td>{_e(f['organo'])}{(' · ' + _e(f['serie'])) if f['serie'] else ''}</td><td>{_e(fecha_es(f['fin_mandato']))}</td>"
        f"<td>{_e(fecha_es(f.get('renovado')) or 'sin renovar')}</td><td class=n>{f['dias_retraso']}</td>"
        f"<td>{' '.join(_enlace(r) for r in f.get('ids', []))}</td></tr>" for f in i["filas"])
    return ("<table><thead><tr><th>Órgano</th><th>Fin del mandato</th><th>Renovado</th><th>Días de retraso</th>"
            "<th>BOE</th></tr></thead><tbody>" + filas + "</tbody></table>")


def _tabla_reglas(i):
    def votos(v):
        if not v:
            return ""
        marca = "tres quintos o más" if v["tres_quintos"] else "menos de tres quintos"
        return (f'<a href="{_e(v["fuente"])}">{v["a_favor"]} sí, {v["en_contra"]} no, {v["abstenciones"]} abst.</a> '
                f"({marca}); grupos: {v['grupos_a_favor']} a favor, {v['grupos_en_contra']} en contra, "
                f"{v['grupos_abstencion']} abst. (de {v['grupos']})")

    def elecciones(f):
        if not f["elecciones"]:
            return "sin elecciones después"
        texto = f"{f['dias_antes']} días antes de las del {fecha_es(f['elecciones'])}"
        return f"<strong>{_e(texto)}</strong>" if f["cerca"] else _e(texto)
    filas = "".join(f"<tr><td>{_e(f['norma'] or '')}</td><td>{_enlace(f['id'])}</td><td>{_e(fecha_es(f['vigor']))}</td>"
                    f"<td>{elecciones(f)}</td><td>{votos(f.get('votacion'))}</td></tr>" for f in reversed(i["filas"]))
    return ("<table><thead><tr><th>Norma</th><th>BOE</th><th>En vigor</th><th>Elecciones generales siguientes</th>"
            "<th>Votación final en el Congreso (solo XV, contexto)</th></tr></thead><tbody>" + filas + "</tbody></table>")


def _bloque_posibles(posibles):
    if not posibles:
        return ""
    filas = "".join(
        f"<tr><td>{_e(fecha_es(p['fecha']))}</td><td>{_e(p['institucion'])}</td><td>{_e(p['tipo'])}</td>"
        f"<td>{_enlace(p['id'])}</td><td>{_e(fecha_es(p['detectado']))}</td></tr>" for p in posibles)
    return ("<section><h2>Posibles renovaciones nuevas <span class='estado vigilancia'>por revisar</span></h2>"
            f"<p class=esencial>{len(posibles)} publicaciones del BOE parecen el nombramiento o el cese de una cabeza de "
            "institución y no están en la tabla de renovaciones.</p>"
            "<p class=nodice><strong>Lo que este dato no dice:</strong> solo mira el título de lo publicado. No sabe si es "
            "una renovación completa ni si hay más nombramientos pendientes; hay que revisarlo a mano antes de añadirlo "
            "a la tabla. Este aviso no cuenta para el estado general.</p>"
            "<details open><summary>Más detalle</summary><table><thead><tr><th>Publicado</th><th>Institución</th><th>Tipo</th>"
            "<th>BOE</th><th>Detectado</th></tr></thead><tbody>" + filas + "</tbody></table></details></section>")


def pagina(datos):
    tablas = {"decretos": _tabla_decretos, "organos": _tabla_organos, "reglas": _tabla_reglas}
    bloques = "".join(
        f"<section><h2>{_e(i['nombre'])} <span class='estado {i['estado'].replace(' ', '-')}'>{_e(i['estado'])}</span></h2>"
        f"<p class=esencial>{_e(i['valor'])}.</p><p>Umbral: {_e(i['umbral'])}.</p>"
        f"<p class=nodice><strong>Lo que este dato no dice:</strong> {_e(i['no_dice'])}</p>"
        f"<details><summary>Más detalle</summary>{tablas[i['id']](i)}</details></section>"
        for i in datos["indicadores"]) + _bloque_posibles(datos.get("posibles_renovaciones"))
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Alerta democrática (prueba)</title>
<style>
:root {{ --fondo:#fafaf8; --tinta:#1c1c1a; --tinta-2:#5c5c57; --linea:#dddcd6; --rojo:#b3261e; --ok:#2e6b3a; --gris:#6b6b66; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fondo:#161615; --tinta:#ecebe6; --tinta-2:#a9a8a1; --linea:#353532; --rojo:#ff8a80; --ok:#8fd19e; --gris:#a9a8a1; }} }}
body {{ background:var(--fondo); color:var(--tinta); font:16px/1.5 system-ui, sans-serif; max-width:60rem; margin:0 auto; padding:1rem; }}
a {{ color:inherit; }} h1 {{ font-size:1.5rem; }} h2 {{ font-size:1.15rem; margin-top:2rem; }}
.aviso {{ border-left:4px solid var(--linea); padding:.25rem .75rem; color:var(--tinta-2); }}
.estado {{ font-size:.8rem; padding:.1rem .5rem; border-radius:1rem; border:1px solid currentColor; margin-left:.5rem; }}
.rojo, .vigilancia, .alerta {{ color:var(--rojo); }} .sin-alerta {{ color:var(--ok); }} .sin-regla {{ color:var(--gris); }}
.esencial {{ font-size:1.05rem; }} .nodice {{ color:var(--tinta-2); }}
table {{ border-collapse:collapse; width:100%; font-size:.9rem; margin-top:.5rem; }}
th, td {{ border-bottom:1px solid var(--linea); padding:.3rem .4rem; text-align:left; vertical-align:top; }}
td.n {{ text-align:right; font-variant-numeric:tabular-nums; }}
details {{ overflow-x:auto; }}
</style></head><body>
<h1>Alerta democrática <span class="estado {datos['estado'].replace(' ', '-')}">{_e(datos['estado'])}</span></h1>
<p class=aviso>Prueba de concepto, sin publicar. Libro de códigos {_e(datos['version'])}, calculado el {_e(fecha_es(datos['calculado']))}.
Solo fuentes oficiales (BOE y Congreso); los mismos umbrales para cualquier gobierno; sin partidos ni personas.
Alerta con dos indicadores en rojo, vigilancia con uno.</p>
{bloques}
<p class=aviso>Fuera de esta versión: V-Dem y RSF (no son fuentes oficiales), el discurso de los dirigentes (obliga a
interpretar) y el registro de la Junta Electoral Central (su web responde 403 a las descargas automáticas).</p>
</body></html>
"""


def main():
    datos = calcular()
    (CARPETA_DATOS / "alerta" / "alerta.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    Path("alerta/alerta.html").write_text(pagina(datos), encoding="utf-8")
    for i in datos["indicadores"]:
        print(f"  {i['estado']:10} {i['nombre']}: {i['valor']} (umbral: {i['umbral']})")
    print(f"Estado general: {datos['estado']}. Página: alerta/alerta.html")


if __name__ == "__main__":
    main()
