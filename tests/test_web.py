"""Pruebas de la web estática (sin navegador): versiones de caché, ids y sintaxis del JavaScript."""

import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
WEB = RAIZ / "web"
sys.path.insert(0, str(RAIZ / "herramientas"))
import versionar  # noqa: E402
from boe import capa1  # noqa: E402

PAGINAS = sorted(WEB.glob("*.html"))
REDIRECCION = "vistazo.html"  # «En un vistazo», retirada: sin cabecera ni contenido, solo lleva a otra página
CON_CABECERA = [p for p in PAGINAS if p.name != REDIRECCION]
# Cada script de página y el HTML que lo carga (app.js es común y se prueba con cada página).
SCRIPT_DE = {"portada.js": "index.html", "explorar.js": "datos.html", "legislatura.js": "legislatura.html", "como.js": "como.html",
             "correcciones.js": "correcciones.html",
             "informe.js": "legislatura.html", "dinero.js": "dinero.html", "tribunales.js": "tribunales.html",
             "umbrales.js": "umbrales.html"}


def test_cada_html_lleva_la_version_de_su_contenido():
    """Si falla: se cambió un .js o el .css sin pasar `python herramientas/versionar.py`."""
    malos = [f"{p.name}: {recurso}?v={v} (toca {versionar.version(WEB / recurso)})"
             for p in PAGINAS for recurso, v in versionar.enlaces(p.read_text(encoding="utf-8"))
             if v != versionar.version(WEB / recurso)]
    assert not malos, "Pasa python herramientas/versionar.py:\n" + "\n".join(malos)


def test_todos_los_recursos_llevan_version():
    sin = [f"{p.name}: {m}" for p in PAGINAS
           for m in re.findall(r'(?:src|href)="([\w.-]+\.(?:js|css))"', p.read_text(encoding="utf-8"))]
    assert not sin, sin


@pytest.mark.parametrize("script,pagina", sorted(SCRIPT_DE.items()))
def test_los_ids_que_usa_cada_script_existen_en_su_pagina(script, pagina):
    """$("id") en el script de una página debe tener su id="…" en el HTML (o crearse en el propio JS)."""
    js = (WEB / script).read_text(encoding="utf-8")
    html = (WEB / pagina).read_text(encoding="utf-8")
    usados = set(re.findall(r'\$\("([\w-]+)"\)', js))
    existentes = set(re.findall(r'\bid="([\w-]+)"', html)) | set(re.findall(r'\bid: "([\w-]+)"', js))
    assert not usados - existentes, f"{script} usa ids que no están en {pagina}: {sorted(usados - existentes)}"


@pytest.mark.parametrize("pagina", [p.name for p in PAGINAS])
def test_ningun_id_se_repite_en_la_pagina(pagina):
    """Con un id repetido, $("id") devuelve el primero y el script pinta en el elemento equivocado
    (pasó con el glosario de como.html)."""
    ids = re.findall(r'\sid="([^"]+)"', (WEB / pagina).read_text(encoding="utf-8"))
    repetidos = sorted({i for i in ids if ids.count(i) > 1})
    assert not repetidos, f"{pagina}: ids repetidos {repetidos}"


def test_los_enlaces_a_otra_pagina_llevan_a_un_ancla_que_existe():
    """«Cómo se calcula», «Correcciones» y demás enlaces pagina.html#ancla: el ancla tiene que estar en esa página.
    Las fichas (#BOE-…) las abre el JavaScript y no son anclas del HTML."""
    ids = {p.name: set(re.findall(r'\sid="([^"]+)"', p.read_text(encoding="utf-8"))) for p in PAGINAS}
    rotos = [f"{p.name} → {destino}#{ancla}" for p in PAGINAS
             for destino, ancla in re.findall(r'href="([\w-]+\.html)#([\w-]+)"', p.read_text(encoding="utf-8"))
             if destino in ids and ancla not in ids[destino] and not ancla.startswith("BOE-")]
    assert not rotos, rotos


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
@pytest.mark.parametrize("script", sorted(p.name for p in WEB.glob("*.js")))
def test_el_javascript_no_tiene_errores_de_sintaxis(script):
    r = subprocess.run(["node", "--check", str(WEB / script)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


# Carga app.js en Node con un DOM mínimo y devuelve el texto que se ve en la tira de cada norma.
GUION_TIRA = r"""
const fs = require("fs"), vm = require("vm");
const nodo = () => ({ hijos: [], append(...h) { this.hijos.push(...h); }, setAttribute() {}, addEventListener() {} });
const contexto = { console, window: {}, document: { title: "", createElement: nodo, addEventListener() {} } };
vm.createContext(contexto);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), contexto);
console.log(vm.runInContext(`
  estado.indice = { generado: "2026-12-08" };
  const texto = (x) => typeof x === "string" ? x : x.className === "solo-lectores" ? "" : (x.textContent || "") + x.hijos.map(texto).join("");
  JSON.stringify(${process.argv[2]}.map((n) => texto(tiraEnLinea(n))));
`, contexto));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_la_tarjeta_cambia_nada_aun_por_la_fecha_solo_si_no_hay_nada_mas_que_decir():
    def norma(fecha="2025-10-08", vigor="2025-10-28", notas=(), despues=(), **mas):
        vida = {"consolidada": True, "notas": list(notas), "despues": list(despues)}
        return {"rango": "Real Decreto", "ambito": "Estatal", "decision": "gobierno", "fecha": fecha,
                "fecha_vigencia": vigor, "vida": vida, **mas}

    calculada = {"fecha": "2025-10-28", "regla": "fecha_escrita", "frase": "Entrará en vigor el 28 de octubre de 2025."}
    casos = [
        norma(),
        norma(fecha="2023-12-06", vigor="2024-03-06"),
        norma(fecha="2026-12-05", vigor="2027-01-12"),
        norma(notas=["Esta norma se entiende implícitamente derogada."]),
        norma(despues=[{"relacion": "Se declara", "texto": "la nulidad de un artículo", "id": "BOE-A-2026-1"}]),
        norma(vigor=None, vigencia_calculada=calculada),
        norma(sentencias_tc=[{"id": "BOE-A-2026-2", "resultado": "nulidad"}]),
    ]
    r = subprocess.run(["node", "-e", GUION_TIRA, str(WEB / "app.js"), json.dumps(casos)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    normal, otro_anio, futura, con_nota, declarada, con_calculada, con_sentencia = json.loads(r.stdout)
    assert normal.endswith("En vigor desde el 28 oct") and "Después" not in normal
    assert otro_anio.endswith("En vigor desde el 6 mar 2024")
    assert futura.endswith("En vigor el 12 ene 2027") and "Después" not in futura
    for tira, final in ((con_nota, "derogación implícita"), (declarada, "nulidad (total o parcial)"),
                        (con_calculada, "nada aún")):
        assert tira.endswith(f"Después: {final}") and "desde el" not in tira, tira
    assert con_sentencia.endswith("Después: Constitucional") and "desde el" not in con_sentencia


# El «Después» de cada norma de prueba: (corto, detalle, ayuda).
GUION_DESPUES = GUION_TIRA.replace("texto(tiraEnLinea(n))", "((p) => [p.corto, p.detalle, p.ayuda])(pasoDespues(n))")


def casos_despues():
    """(norma, corto esperado) con las formas reales de «Se declara» y de las notas del BOE."""
    def norma(declara=(), notas=(), otros=(), **mas):
        despues = [{"relacion": "Se declara", "texto": t, "id": f"BOE-A-2026-{i}"} for i, t in enumerate(declara)]
        return {"fecha": "2025-01-02", "vida": {"consolidada": True, "notas": list(notas),
                                                "despues": despues + list(otros)}, **mas}

    nula, nada = "Después: nulidad (total o parcial)", "Después: nada aún"
    cambia = {"relacion": "Se modifica", "texto": "por otra", "id": "BOE-A-2026-90"}
    return [
        (norma(["la nulidad, por Sentencia de TS de 6 de octubre de 2026"]), nula),
        (norma(["en el Recurso 1/2024, la inconstitucionalidad y nulidad del art. 1"]), nula),
        (norma(["en la Cuestión 164/2025, conforme al fj 3 A) c), la inconstitucionalidad del art. 1.1"]),
         "Después: inconstitucionalidad"),
        (norma(["en el Recurso 1/2024, la inconstitucionalidad del art. 17 y la inconstitucionalidad y nulidad del art. 4"]), nula),
        (norma(["en el Recurso 1/2024, su desestimación", "la suspensión cautelar del art. 1",
                "en el Recurso 2/2024, el levantamiento de la suspensión", "la constitucionalidad del art. 2",
                "en la Cuestión 3/2024, la extinción por la pérdida sobrevenida del objeto",
                "en el recurso 4/2024, la pérdida sobrevenida de objeto y la nulidad"]), nada),
        (norma(notas=["Esta disposición ha dejado de estar vigente"]), "Después: ya no vigente"),
        (norma(notas=["Esta norma se entiende implícitamente derogada por la Ley 7/2026."], otros=[cambia]),
         "Después: derogación implícita, cambios"),
        (norma(notas=["Esta disposición dejará de estar vigente el 31 de diciembre de 2028.",
                      "La derogación del Decreto 1/2000 se establece por la modificación de esta norma.",
                      "Contiene : relación de normas derogadas."]), nada),
        (norma(["la nulidad del art. 1"], sentencias_tc=[{"id": "BOE-A-2026-50", "resultado": "nulidad"}]),
         "Después: Constitucional"),
    ]


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_despues_dice_la_nulidad_y_la_perdida_de_vigencia():
    casos, esperados = zip(*casos_despues())
    r = subprocess.run(["node", "-e", GUION_DESPUES, str(WEB / "app.js"), json.dumps(casos)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    salida = json.loads(r.stdout)
    assert [corto for corto, _, _ in salida] == list(esperados)
    assert "Nota del BOE: «Esta disposición ha dejado de estar vigente»" in salida[5][2]
    assert salida[6][1].startswith("el BOE la da por derogada implícitamente; la cambia otra norma")


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_despues_no_dice_nada_aun_si_hay_una_relacion_que_no_trata():
    def norma(*relaciones, **mas):
        despues = [{"relacion": r, "texto": "por otra", "id": f"BOE-A-2026-{i}"} for i, r in enumerate(relaciones)]
        return {"fecha": "2025-01-02", "vida": {"consolidada": True, "notas": [], "despues": despues}, **mas}

    casos = [norma("Se publica el texto revisado"), norma("Se modifica", "Se interpreta"), norma("Se deroga parcialmente"),
             norma("Se desarrolla"), norma("Se publica acuerdo de convalidación"),
             norma("Recurso", sentencias_tc=[{"id": "BOE-A-2026-50", "resultado": "desestima"}]),
             norma("Se modifica", "Se anula"), norma("Se suspende")]
    r = subprocess.run(["node", "-e", GUION_DESPUES, str(WEB / "app.js"), json.dumps(casos)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    salida = json.loads(r.stdout)
    assert [corto for corto, _, _ in salida] == [
        "Después: otras novedades", "Después: cambios, otras novedades", "Después: derogación (total o parcial)",
        "Después: desarrollo", "Después: nada aún", "Después: Constitucional",
        "Después: anulación (total o parcial), cambios", "Después: suspensión"]
    assert salida[0][1] == "el BOE anota otras novedades; el detalle, en la ficha"
    assert salida[6][1] == "el BOE anota que se anula, en todo o en parte; la cambia otra norma"
    assert salida[7][1] == "el BOE anota su suspensión, en todo o en parte"


def test_los_patrones_de_despues_van_anclados_al_principio():
    """Sin Node: los patrones de app.js son expresiones que Python entiende igual."""
    js = (WEB / "app.js").read_text(encoding="utf-8")
    declara = re.compile(re.search(r"const DECLARA_DESPUES = /(.+)/i;", js).group(1), re.IGNORECASE)
    notas = [re.compile(p) for p in re.findall(r"patron: /(.+?)/, texto:", js)]
    assert len(notas) == 2
    for norma, esperado in casos_despues():
        if "sentencias_tc" in norma:
            continue
        halla = any(declara.search(h["texto"]) for h in norma["vida"]["despues"] if h["relacion"] == "Se declara") \
            or any(p.search(t) for p in notas for t in norma["vida"]["notas"])
        assert halla == (not esperado.endswith("nada aún")), norma
    assert all(p.pattern.startswith("^") for p in [declara, *notas])


def test_la_ficha_usa_las_notas_de_perdida_de_vigencia():
    """Sin Node: ni «Nada por ahora» ni «Desde cuándo» cuando la nota del BOE dice que la norma ya no rige."""
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert "partes.unshift(...primero);" in js
    assert "!esNotaSinVigencia(n.vida.entrada_en_vigor)" in js
    assert "t !== v.entrada_en_vigor || esNotaSinVigencia(t)" in js


# La respuesta plegada de «¿Qué ha pasado después?» de cada norma de prueba.
GUION_PREGUNTA = GUION_TIRA.replace("texto(tiraEnLinea(n))",
                                    "texto(preguntaDespues(n).hijos[0].hijos.find((h) => h.className === 'pregunta-r'))")


def casos_pregunta():
    """(norma, respuesta esperada): la nota del BOE y la declaración van delante, haya o no otros cambios."""
    def norma(despues=(), notas=()):
        return {"fecha": "2025-01-02", "vida": {"consolidada": True, "notas": list(notas), "despues": list(despues),
                                                "consultado": "2026-11-25", "enlace": "https://www.boe.es/"}}

    nota = "Esta disposición ha dejado de estar vigente"
    cambia = {"relacion": "Se modifica", "texto": "por otra", "id": "BOE-A-2026-90", "fecha": "2026-03-05"}
    nula = {"relacion": "Se declara", "texto": "la nulidad del art. 1", "id": "BOE-A-2026-91", "fecha": "2026-04-06"}
    frase = "El BOE indica que ha dejado de estar vigente."
    declarada = "Un tribunal declaró nula una parte o toda la norma, según el BOE."
    return [
        (norma(notas=[nota]), frase),
        (norma([cambia], [nota]), f"{frase} La cambia otra norma (5 mar 2026)."),
        (norma([nula]), declarada),
        (norma([cambia, nula]), f"{declarada} La cambia otra norma (5 mar 2026)."),
        (norma(), "Nada por ahora, según el BOE."),
    ]


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_la_respuesta_de_que_ha_pasado_despues_empieza_por_la_nulidad_o_la_nota():
    casos, esperadas = zip(*casos_pregunta())
    r = subprocess.run(["node", "-e", GUION_PREGUNTA, str(WEB / "app.js"), json.dumps(casos)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == list(esperadas)


# Frases que quedaron desfasadas (revisión del 25/11/2026): que no vuelvan.
FRASES_DESFASADAS = [
    "solo BOE y Congreso",
    "desde finales de agosto de 2026",
    "suplemento aparte del BOE que aún no recogemos",
    "todavía no sus cifras de votación",
    "se pidió 43 veces",
    "Los resúmenes son orientativos",
]


@pytest.mark.parametrize("pagina", sorted(p.name for p in WEB.glob("*.html")))
def test_sin_frases_desfasadas(pagina):
    texto = (WEB / pagina).read_text(encoding="utf-8")
    # Las correcciones citan las frases antiguas entre comillas: se miran fuera de ese apartado.
    if pagina == "correcciones.html":
        texto = re.sub(r'<section[^>]*id="correcciones".*?</ul>', "", texto, flags=re.S)
    for frase in FRASES_DESFASADAS:
        assert frase not in texto, f"{pagina}: «{frase}»"


def test_fecha_de_la_norma_sale_del_titulo_solo_si_empieza_por_su_rango():
    """Copia en Python de fechaDeLaNorma() de app.js (sin Node en el portátil); la regex se lee del propio app.js."""
    js = (WEB / "app.js").read_text(encoding="utf-8")
    patron = re.search(r"resto\.match\(/(.+?)/\);", js).group(1)
    meses = re.search(r"^const MESES = \[(.*?)\];", js, re.M).group(1).replace('"', "").split(", ")

    def fecha(titulo, rango):
        if not titulo.startswith(rango):
            return None
        m = re.match(patron, titulo[len(rango):])
        if not m or m[3] not in meses:
            return None
        anio = m[4] or (re.search(r"/(\d{4})$", m[1] or "") or [None, None])[1]
        return f"{int(m[2])} de {m[3]} de {anio}" if anio else None

    assert fecha("Real Decreto-ley 5/2026, de 3 de marzo, por el que...", "Real Decreto-ley") == "3 de marzo de 2026"
    assert fecha("Orden INT/985/2023, de 16 de agosto, por la que...", "Orden") == "16 de agosto de 2023"
    assert fecha("Resolución de 1 de septiembre de 2023, de la Presidencia...", "Resolución") == "1 de septiembre de 2023"
    assert fecha("Corrección de errores del Real Decreto 676/2023, de 18 de julio, por...", "Corrección (errores o erratas)") is None
    assert fecha("Recurso de inconstitucionalidad n.º 5580-2023, contra la Ley 4/2023, de 6 de julio, ...", "Providencia") is None


def test_cada_correccion_dice_su_tipo():
    """La línea de tiempo de «Correcciones» (correcciones.js) pinta cada entrada según su data-tipo, puesto a mano."""
    html = (WEB / "correcciones.html").read_text(encoding="utf-8")
    i = html.index('id="correcciones"')
    bloque = html[i:html.index("</ul>", i)]
    entradas = re.findall(r"<li[^>]*>", bloque)
    assert entradas
    sin_tipo = [e for e in entradas if not re.search(r'data-tipo="(novedad|correccion|mejora)"', e)]
    assert not sin_tipo, f"Entradas de «Correcciones» sin data-tipo: {sin_tipo}"


def test_el_registro_de_correcciones_tiene_pagina_propia():
    """como.html conserva el ancla #correcciones con un enlace a la vista; ningún enlace sigue apuntando allí."""
    como = (WEB / "como.html").read_text(encoding="utf-8")
    assert '<p class="plegable" id="correcciones"><a href="correcciones.html">' in como and "data-tipo=" not in como
    for p in PAGINAS:
        html = p.read_text(encoding="utf-8")
        assert 'href="como.html#correcciones"' not in html, p.name
        if 'class="pie-enlaces"' in html:
            assert '<a href="correcciones.html">Correcciones</a>' in html, p.name
    assert "pintarCorrecciones" not in (WEB / "como.js").read_text(encoding="utf-8")
    # Los enlaces de las entradas a apartados de método siguen llevando a como.html, no a un ancla que aquí no existe.
    registro = (WEB / "correcciones.html").read_text(encoding="utf-8")
    assert set(re.findall(r'href="#([\w-]+)"', registro)) == {"correcciones"}


def test_los_graficos_usan_el_formato_espanol():
    """Chart.js usa «en-US» por defecto («1,071»); el texto de la web usa «1.071» (miles() en app.js)."""
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert 'Chart.defaults.locale = "es-ES"' in js
    assert "Chart.defaults.scales.linear.ticks.callback" in js
    for pagina in PAGINAS:
        html = pagina.read_text(encoding="utf-8")
        if "chart-4.4.1.umd.js" in html:
            assert html.index("chart-4.4.1.umd.js") < html.index("app.js"), f"{pagina.name}: Chart.js debe cargarse antes que app.js"


def test_vistazo_redirige_cada_ancla_a_donde_esta_ahora_su_tema():
    """Las direcciones antiguas de «En un vistazo» siguen funcionando: noindex, enlace de respaldo y location.replace."""
    html = (WEB / "vistazo.html").read_text(encoding="utf-8")
    assert '<meta name="robots" content="noindex">' in html
    assert re.search(r'<a href="legislatura\.html">[^<]+</a>', html)
    assert re.search(r'src="redirige-vistazo\.js\?v=\w+"></script>', html)  # sin defer: redirige antes de pintar
    assert 'http-equiv="refresh"' not in html and not (WEB / "vistazo.js").exists()
    js = (WEB / "redirige-vistazo.js").read_text(encoding="utf-8")
    destinos = dict(re.findall(r'"#(v-[\w-]+)": "([^"]+)"', js))
    assert destinos == {"v-elige": "guia.html#v-quien", "v-ley": "guia.html#v-orden", "v-decide": "guia.html#g-decide",
                        "v-dinero": "dinero.html", "v-tribunales": "tribunales.html", "v-umbral": "umbrales.html"}
    assert 'location.replace(DESTINOS_VISTAZO[location.hash] || "legislatura.html")' in js
    creados = (WEB / "funciona.js").read_text(encoding="utf-8")
    for destino in destinos.values():
        pagina, _, ancla = destino.partition("#")
        texto = (WEB / pagina).read_text(encoding="utf-8")
        # #v-quien y #v-orden no están en el HTML: los crea funciona.js, que guia.js necesita antes para bajar.
        assert not ancla or f'id="{ancla}"' in texto + creados, destino
    guia = (WEB / "guia.html").read_text(encoding="utf-8")
    assert guia.index("funciona.js") < guia.index("guia.js")


def test_nada_enlaza_ya_a_vistazo():
    quedan = [p.name for p in [*PAGINAS, *WEB.glob("*.js"), *WEB.glob("*.css")]
              if p.name != "redirige-vistazo.js" and "vistazo.html" in p.read_text(encoding="utf-8")]
    assert not quedan, quedan


def test_la_legislatura_enlaza_en_tres_filas_antes_de_las_frases():
    html = (WEB / "legislatura.html").read_text(encoding="utf-8")
    filas = re.search(r'<ul class="filas-enlace">(.*?)</ul>', html, re.S)
    assert filas and filas.start() < html.index('<section id="pocas-frases"')
    assert re.findall(r'<a href="([^"]+)">([^<]+)</a>', filas.group(1)) == [
        ("dinero.html", "¿Hay Presupuestos nuevos?"), ("tribunales.html", "¿Cuánto tarda el Constitucional?"),
        ("umbrales.html", "¿Lo de ahora es excepcional?")]
    assert not re.search(r"\d", re.sub(r"<[^>]+>", "", filas.group(1)))
    css = (WEB / "estilos.css").read_text(encoding="utf-8")
    assert "min-height: 44px" in re.search(r"^\.filas-enlace a \{([^}]*)\}", css, re.M).group(1)


def test_decide_selector_en_la_guia():
    """decide.js existe, se carga antes que el script de la guía, y esta conserva la tabla completa plegada y el aviso."""
    js = (WEB / "decide.js").read_text(encoding="utf-8")
    assert "Si el Estado y una comunidad chocan, decide el Tribunal Constitucional." in js
    assert js.count('et: [') >= 24  # 8 temas x 3 niveles
    guia = (WEB / "guia.html").read_text(encoding="utf-8")
    assert 'decide-selector' in guia and re.search(r'src="decide\.js\?v=\w+"', guia)
    assert guia.index("decide.js") < guia.index("guia.js")
    assert 'Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial.' in guia
    m = re.search(r'<details class="mas-detalle">\s*<summary>Ver la tabla completa con artículos</summary>(.*?)</details>', guia, re.S)
    assert m and "tabla-decide" in m.group(1)


def test_funciona_js_se_carga_en_la_guia_antes_que_su_script():
    """funciona.js pinta «¿Quién elige a quién?» y los carriles de ley/decreto-ley en guia.html."""
    js = (WEB / "funciona.js").read_text(encoding="utf-8")
    for texto in ("¿Quién elige a quién?", "Ley o decreto-ley: ¿se vota antes o después?", "Entra en vigor", "Se vota",
                  "Entra en vigor (BOE)", "el Congreso elige al presidente", "los tribunales pueden anular", "Ver el esquema completo →"):
        assert texto in js, texto
    assert "En la legislatura" not in js  # sin cifras: son dibujos fijos
    guia = (WEB / "guia.html").read_text(encoding="utf-8")
    assert re.search(r'src="funciona\.js\?v=\w+"', guia)
    assert guia.index("funciona.js") < guia.index("guia.js")
    assert 'class="funciona-elige"' in guia and 'class="funciona-ley"' in guia


def test_guia_dibuja_leyes_y_decretos_ley_con_los_datos():
    """El dibujo de cuadrados va en la tarjeta de ley/decreto-ley, oculto hasta que guia.js lee las cifras."""
    guia = (WEB / "guia.html").read_text(encoding="utf-8")
    tarjeta = re.search(r'aria-labelledby="v-orden">(.*?)</section>', guia, re.S).group(1)
    assert '<div id="guia-cuadros" hidden>' in tarjeta
    assert "Más normas no es mejor gobierno" in tarjeta and "Fuente: BOE, datos abiertos." in tarjeta
    js = (WEB / "guia.js").read_text(encoding="utf-8")
    assert 'await leer("informe.json")' in js and "informe.categorias" in js and '"aria-label"' in js
    assert all(f'id="{i}"' in tarjeta for i in re.findall(r'(?:porId|cuadros)\("([\w-]+)"', js))
    css = (WEB / "estilos.css").read_text(encoding="utf-8")
    assert ".vistazo-cuadros-rdl i" in css and ".vistazo-fila {" in css


def test_guia_empieza_por_las_imagenes_y_pliega_los_esquemas():
    """Orden de la guía: g-funciona, g-decide, g-actores, g-preguntas; los tres esquemas, dentro del details; la tabla, plegada."""
    guia = (WEB / "guia.html").read_text(encoding="utf-8")
    pos = [guia.index(f'<h2 id="{i}"') for i in ("g-funciona", "g-decide", "g-actores", "g-preguntas")]
    assert pos == sorted(pos)
    assert guia.index('href="#g-funciona"') < guia.index('href="#g-decide"') < guia.index('href="#g-preguntas"')
    assert 'href="#g-actores">Quién es quién' not in guia
    assert 'data-enlace="#g-actores"' in guia
    m = re.search(r'<details class="mas-detalle" id="g-actores-detalle">(.*?)</details>\s*</section>', guia, re.S)
    assert m, "falta #g-actores-detalle"
    for titulo in ("1. Quién elige a quién", "2. Tres caminos para llegar al BOE", "3. Quién puede llevar una norma a los tribunales"):
        assert titulo in m.group(1), titulo
    assert "tabla-decide" not in m.group(1)
    t = re.search(r'<details class="mas-detalle">\s*<summary>Ver la tabla completa con artículos</summary>(.*?)</details>', guia, re.S)
    assert t and "tabla-decide" in t.group(1)
    assert "abrirHasta" in (WEB / "guia.js").read_text(encoding="utf-8")


# Pie de dato: filas «Detalle y fuente» y líneas «No dice:» de cada página (como.html y correcciones.html no lo usan).
PIE_DE_DATO = {"index.html": (2, 0), "datos.html": (1, 1), "legislatura.html": (7, 7), "dinero.html": (3, 3),
               "tribunales.html": (2, 2), "umbrales.html": (3, 3), "guia.html": (0, 1)}
# Lo que anuncia cada fila, en orden de aparición en la página.
RESUMENES = {
    "index.html": ["todas las vías", "qué cuenta cada cifra"],
    "datos.html": ["la lista"],
    "legislatura.html": ["mes a mes y por tema", "por tipo y ministerio", "norma por norma", "temas y votaciones",
                         "votos y Senado", "tipos y más cambiadas", "por órgano"],
    "dinero.html": ["año a año y normas", "flujo y cifras", "cada comunidad"],
    "tribunales.html": ["quién y qué se recurre", "norma a norma"],
    "umbrales.html": ["año a año", "cada renovación", "cada reforma"],
    "guia.html": [],
}
# «La legislatura en pocas frases» no tiene detalle: su fuente sigue a la vista. «El dinero, por tema» tampoco
# (solo el aviso «No dice:», sin fila de fuente).
# El histórico de renovaciones del Constitucional tampoco: gráfico y tabla a la vista, con su fuente al pie.
SIN_DETALLE = {("legislatura.html", "pocas-frases"), ("legislatura.html", "dinero-tema-seccion"),
               ("tribunales.html", "bloque-renovaciones-tc")}
SIN_CIERRE = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Arbol(HTMLParser):
    """Árbol mínimo del HTML: aguanta <details> anidados, que una expresión regular corta por el primero."""

    def __init__(self, texto):
        super().__init__()
        self.raiz = {"tag": "", "attrs": {}, "hijos": [], "padre": None}
        self.actual, self.todos = self.raiz, []
        self.feed(texto)

    def handle_starttag(self, tag, attrs):
        nodo = {"tag": tag, "attrs": dict(attrs), "hijos": [], "padre": self.actual}
        self.actual["hijos"].append(nodo)
        self.todos.append(nodo)
        if tag not in SIN_CIERRE:
            self.actual = nodo

    def handle_endtag(self, tag):
        nodo = self.actual
        while nodo["padre"] and nodo["tag"] != tag:
            nodo = nodo["padre"]
        if nodo["padre"]:
            self.actual = nodo["padre"]

    def handle_data(self, datos):
        self.actual["hijos"].append(datos)

    def con_clase(self, clase):
        return [n for n in self.todos if clase in (n["attrs"].get("class") or "").split()]


def texto_de(nodo):
    return nodo if isinstance(nodo, str) else "".join(texto_de(h) for h in nodo["hijos"])


def elementos(nodo):
    return [h for h in nodo["hijos"] if not isinstance(h, str)]


def seccion_de(nodo):
    while nodo["padre"] and nodo["tag"] != "section":
        nodo = nodo["padre"]
    return nodo["attrs"].get("id")


def test_el_pie_de_dato_cubre_todas_las_paginas():
    assert {p.name for p in PAGINAS} == set(PIE_DE_DATO) | {"como.html", "correcciones.html", "vistazo.html"}


@pytest.mark.parametrize("pagina", sorted(PIE_DE_DATO))
def test_pie_de_dato_linea_no_dice_y_fila_con_detalle_y_fuente(pagina):
    """Cada aviso es una línea «No dice:» a la vista, antes de la fila plegada «Detalle y fuente»; cada fuente va
    dentro de una de esas filas, la última, y detrás de algún detalle."""
    html = (WEB / pagina).read_text(encoding="utf-8")
    arbol = Arbol(html)
    filas, avisos = arbol.con_clase("detalle-fuente"), arbol.con_clase("no-dice")
    assert (len(filas), len(avisos)) == PIE_DE_DATO[pagina]
    assert "Más detalle</summary>" not in html and "<summary>Más detalle" not in html
    assert "no-dice-etiqueta" not in html

    assert [texto_de(elementos(f)[0]) for f in filas] == [f"Detalle y fuente: {x}" for x in RESUMENES[pagina]]
    for fila in filas:
        assert fila["tag"] == "details" and "open" not in fila["attrs"]
        hijos = elementos(fila)
        assert hijos[0]["tag"] == "summary"
        assert len(hijos) > 2, "fila sin detalle: " + str(seccion_de(fila))
        assert hijos[-1]["tag"] == "p" and hijos[-1]["attrs"].get("class") == "fuente", seccion_de(fila)
        assert [h["attrs"].get("class") for h in hijos].count("fuente") == 1
        assert texto_de(hijos[-1]).startswith("Fuente:")

    for fuente in arbol.con_clase("fuente"):
        if (pagina, seccion_de(fuente)) not in SIN_DETALLE:
            assert any(fuente["padre"] is f for f in filas), f"fuente fuera de su fila: {seccion_de(fuente)}"

    for aviso in avisos:
        primero = aviso["hijos"][0]
        assert aviso["tag"] == "p" and not isinstance(primero, str) and primero["tag"] == "strong", seccion_de(aviso)
        assert texto_de(primero) == "No dice:" and len(texto_de(aviso)) > 40
        nodo = aviso
        while nodo["padre"]:
            assert nodo["tag"] != "details", "aviso plegado: " + str(seccion_de(aviso))
            nodo = nodo["padre"]
        hermanos = [id(n) for n in elementos(aviso["padre"])]
        posteriores = [f for f in filas if f["padre"] is aviso["padre"]]
        if posteriores:
            assert hermanos.index(id(aviso)) + 1 == hermanos.index(id(posteriores[0])), seccion_de(aviso)
        else:
            assert pagina == "guia.html" or (pagina, seccion_de(aviso)) in SIN_DETALLE, seccion_de(aviso)


def test_la_fila_detalle_y_fuente_mide_44_px_y_tiene_un_solo_triangulo():
    css = (WEB / "estilos.css").read_text(encoding="utf-8")
    summary = re.search(r"^\.detalle-fuente > summary \{([^}]*)\}", css, re.M).group(1)
    assert "min-height: 44px" in summary and "list-style: none" in summary
    assert ".detalle-fuente > summary::-webkit-details-marker { display: none; }" in css
    # Ninguna regla posterior de esa fila le vuelve a cambiar el alto o el relleno.
    otras = re.findall(r"\.detalle-fuente > summary \{([^}]*)\}", css)[1:]
    assert not [r for r in otras if "padding" in r or "height" in r]


def test_decretos_ley_y_despues_ensenan_la_cifra_sin_desplegar():
    html = (WEB / "legislatura.html").read_text(encoding="utf-8")
    js = (WEB / "legislatura.js").read_text(encoding="utf-8")
    for sec in ("legislatura", "despues"):
        bloque = re.search(rf'<section id="{sec}".*?</section>', html, re.S).group(0)
        frase = f'<div class="esencial"><p id="esencial-{sec}" class="esencial-texto"></p></div>'
        assert frase in bloque, sec
        assert bloque.index(frase) < bloque.index('class="no-dice"') < bloque.index('<details class="detalle-fuente"'), sec
        assert f'$("esencial-{sec}").textContent' in js, sec


def test_dinero_publico_se_lee_en_dos_capas():
    """«El dinero público»: cada sección lleva lo esencial, «No dice:» y «Detalle y fuente», con la fuente dentro; el dibujo
    de «¿Hay Presupuestos nuevos?» está en informe.js."""
    html = (WEB / "dinero.html").read_text(encoding="utf-8")
    for sec in ("sin-presupuestos", "presupuestos", "comunidades"):
        m = re.search(rf'<section id="{sec}".*?</section>', html, re.S)
        assert m, sec
        bloque = m.group(0)
        assert 'class="esencial"' in bloque and 'class="no-dice"' in bloque, sec
        assert '<details class="detalle-fuente"' in bloque and 'class="fuente"' in bloque, sec
        assert bloque.index('class="esencial"') < bloque.index('class="no-dice"') < bloque.index('<details class="detalle-fuente"') < bloque.index('class="fuente"'), sec
        assert re.search(r'<p class="fuente">(?:(?!</p>).)*</p>\s*</details>\s*</section>', bloque, re.S), sec
        assert "style=" not in bloque
    assert re.search(r'id="sankey-presupuestos"', re.search(r'<details class="detalle-fuente" id="mas-detalle-presupuestos".*?<p class="fuente"', html, re.S).group(0))
    informe = (WEB / "informe.js").read_text(encoding="utf-8")
    assert "function pintarImagenSinPresupuestos(" in informe and "function pintarBarraEsencial(" in informe
    assert "pintarImagenSinPresupuestos(" in (WEB / "dinero.js").read_text(encoding="utf-8")
    assert "pintarBarraEsencial(" in (WEB / "comunidades.js").read_text(encoding="utf-8")
    # Los años van en una tabla (no en tarjetas), con título para lector de pantalla y cabeceras de fila y columna.
    assert '<table id="esencial-ejercicios"' in html
    assert 'el("caption"' in informe and 'scope: "col"' in informe and 'scope: "row"' in informe
    css = (WEB / "estilos.css").read_text(encoding="utf-8")
    assert ".vistazo-ejercicio-" not in css and ".vistazo-ejercicio " not in css


def test_tribunales_se_lee_en_dos_capas():
    """«Los tribunales»: cada sección lleva lo esencial, «No dice:» y «Detalle y fuente», con la fuente dentro; el dibujo de
    «¿Cuánto tarda el Constitucional?» está en informe.js."""
    html = (WEB / "tribunales.html").read_text(encoding="utf-8")
    for sec in ("tribunales", "bloque-sentencias-tc"):
        m = re.search(rf'<section id="{sec}".*?</section>', html, re.S)
        assert m, sec
        bloque = m.group(0)
        assert 'class="esencial"' in bloque and 'class="no-dice"' in bloque, sec
        assert '<details class="detalle-fuente"' in bloque and 'class="fuente"' in bloque, sec
        assert bloque.index('class="esencial"') < bloque.index('class="no-dice"') < bloque.index('<details class="detalle-fuente"') < bloque.index('class="fuente"'), sec
        assert re.search(r'<p class="fuente">(?:(?!</p>).)*</p>\s*</details>\s*</section>', bloque, re.S), sec
        assert "style=" not in bloque
    detalle = re.search(r'<details class="detalle-fuente" id="mas-detalle-tribunales".*?<p class="fuente"', html, re.S).group(0)
    assert 'id="grafico-promotores"' in detalle and 'id="tabla-recurridas"' in detalle
    detalle_tc = re.search(r'<details class="detalle-fuente" id="mas-detalle-sentencias-tc".*?<p class="fuente"', html, re.S).group(0)
    assert 'id="tabla-sentencias-tc"' in detalle_tc
    assert 'id="sentencias-tc"' in html
    informe = (WEB / "informe.js").read_text(encoding="utf-8")
    assert "function pintarImagenTribunales(" in informe
    assert "pintarImagenTribunales(" in (WEB / "tribunales.js").read_text(encoding="utf-8")


def test_renovaciones_del_tc_tienen_grafico_tabla_alternativa_aviso_y_fuente():
    """«Cómo se ha renovado el Tribunal Constitucional»: sección enlazada desde el índice, con el gráfico descrito, la tabla
    con los mismos datos, el aviso completo y la fuente; sin nombres de magistrados y con «Salen» aclarado en las mixtas."""
    html = (WEB / "tribunales.html").read_text(encoding="utf-8")
    assert '<a href="#renovaciones-tc">' in re.search(r'<nav class="indice-pagina".*?</nav>', html, re.S).group(0)
    m = re.search(r'<section id="bloque-renovaciones-tc".*?</section>', html, re.S)
    assert m
    bloque = m.group(0)
    assert 'aria-labelledby="renovaciones-tc"' in bloque and '<h2 id="renovaciones-tc"' in bloque and " hidden>" in bloque.split(">")[0] + ">"
    assert re.search(r'<canvas id="grafico-renovaciones" role="img" aria-label="[^"]{80,}"', bloque)
    assert 'id="tabla-renovaciones"' in bloque and "Ver los mismos datos en tabla" in bloque
    assert "Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial." in bloque
    assert 'href="umbrales.html#organos"' in bloque and re.search(r'<p class="fuente">Fuente: .*BOE', bloque)
    assert "style=" not in bloque
    js = (WEB / "tribunales.js").read_text(encoding="utf-8")
    assert 'cargarJson("tc_renovaciones.json")' in js and "(total del decreto)" in js
    assert "ficha" not in js[js.index("function filasRenovaciones"):js.index("function pintarRenovacionesTc")]


def test_quien_aprueba_una_norma_autonomica_depende_de_su_rango():
    """Las listas y la regex de pasosAutonomicos() se leen de app.js (sin Node en el portátil)."""
    js = (WEB / "app.js").read_text(encoding="utf-8")

    def lista(nombre):
        return re.findall(r'"([^"]+)"', re.search(rf"^const {nombre} = \[(.*?)\];", js, re.M).group(1))

    assert lista("AUTONOMICAS_DEL_PARLAMENTO") == ["Ley", "Ley Foral", "Reglamento"]
    assert lista("AUTONOMICAS_DECRETO_LEY") == ["Decreto-ley", "Decreto-ley Foral"]
    assert lista("AUTONOMICAS_DELEGADAS") == ["Decreto Legislativo", "Decreto Foral Legislativo"]
    assert lista("AUTONOMICAS_ADMINISTRATIVAS") == ["Decreto", "Resolución", "Acuerdo"]

    patron = re.compile(re.search(r"^const REGLAMENTO_PARLAMENTARIO = /(.+)/i;", js, re.M).group(1), re.I)
    # Títulos reales de acuerdos autonómicos.
    assert patron.search("Acuerdo de 17 de diciembre de 2025, del Pleno, por el que se aprueba la reforma del "
                         "Reglamento de Les Corts Valencianes.")
    assert patron.search("reforma del Reglamento del Parlamento de Andalucía")
    assert patron.search("reforma del Reglamento de la Asamblea de Madrid")
    assert not patron.search("Acuerdo GOV/62/2025, de 11 de marzo, por el que se aprueban los Estatutos de la "
                             "Universitat Autònoma de Barcelona.")
    assert not patron.search("Acuerdo de 28 de noviembre de 2025, del Consejo de Gobierno, por el que se fija el "
                             "calendario de días inhábiles para el año 2026 a efectos del cómputo administrativo.")


def cabecera(pagina):
    return re.search(r"<header.*?</header>", (WEB / pagina).read_text(encoding="utf-8"), re.S).group(0)


def test_la_cabecera_es_igual_en_todas_las_paginas_salvo_pastilla_y_pagina_actual():
    """Las nueve páginas repiten la cabecera: solo cambian la pastilla (selector de semana o texto fijo) y aria-current."""
    assert len(CON_CABECERA) == 9
    pastilla = re.compile(r' *<(details|span) class="(?:desplegable )?pastilla"(?: name="cabecera")?>.*?</\1>\n(?= *<details class="desplegable menu" name="cabecera">)', re.S)
    comunes = {}
    for p in CON_CABECERA:
        html = cabecera(p.name)
        sin_pastilla, n = pastilla.subn("", html)
        assert n == 1, p.name
        # Mismo name: al abrir un panel se cierra el otro, también sin JavaScript.
        assert all('name="cabecera"' in d for d in re.findall(r"<details[^>]*>", html)), p.name
        comunes[p.name] = sin_pastilla.replace(' aria-current="page"', "")
        # La página actual es la marcada en el menú.
        actual = re.findall(r'<a href="([\w.-]+)"[^>]*aria-current="page"', html)
        assert actual == [p.name], p.name
    distintas = [n for n, c in comunes.items() if c != comunes["index.html"]]
    assert not distintas, distintas
    menu = comunes["index.html"]
    assert re.findall(r'class="menu-grupo">([^<]+)<', menu) == ["Semana", "Legislatura", "Para entender", "Método"]
    assert '<form class="menu-buscador" action="index.html" method="get" role="search">' in menu and 'name="q"' in menu
    for p in CON_CABECERA:
        assert re.search(r'src="menu\.js\?v=\w+" defer', p.read_text(encoding="utf-8")), p.name


def test_solo_las_paginas_de_la_semana_tienen_selector_y_conserva_sus_ids():
    for p in CON_CABECERA:
        html = cabecera(p.name)
        if p.name in ("index.html", "datos.html"):
            for i in ("semana-corta", "f-edicion", "semana-anterior", "semana-siguiente", "edicion-etiqueta", "datos-al", "edicion-estado"):
                assert f'id="{i}"' in html, (p.name, i)
        else:
            assert "f-edicion" not in html and '<span class="pastilla">' in html, p.name
            assert 'id="datos-al"' in p.read_text(encoding="utf-8"), p.name


def test_cada_pagina_tiene_un_solo_h1_y_la_linea_de_principios():
    """La línea del pie lleva a los dos principios, que viven en «Cómo se ha hecho»."""
    for p in CON_CABECERA:
        html = p.read_text(encoding="utf-8")
        assert len(re.findall(r"<h1[ >]", html)) == 1, p.name
        assert ('href="como.html#principios">Método →</a>' in html) == (p.name != "como.html"), p.name
    como = (WEB / "como.html").read_text(encoding="utf-8")
    bloque = re.search(r'id="principios".*?</ul>', como, re.S).group(0)
    assert "Más normas no es mejor gobierno." in bloque and "Legislar no es aplicar." in bloque


def test_la_portada_empieza_por_la_semana_y_acaba_en_la_legislatura():
    """Rediseño móvil: cifra de la semana, cuadrados, destacadas, bienvenida, «¿Quién decidió?» y, al
    final, lo que va más allá de la semana. El buscador solo se ve si se llega con ?q= y los avisos propios se conservan."""
    html = (WEB / "index.html").read_text(encoding="utf-8")
    orden = ['id="titular-semana"', 'id="semana-resumen"', 'id="mosaico"', 'id="destacadas"', 'id="bienvenida"', 'id="t-decisiones"',
             'id="t-mas-alla"', 'id="informes-lista"', 'id="informes-capas"']
    posiciones = [html.index(x) for x in orden]
    assert posiciones == sorted(posiciones)
    # El buscador está siempre a la vista (13/12/2026), antes del titular de la semana.
    assert re.search(r'<form id="buscador"[^>]*>', html) and not re.search(r'<form id="buscador"[^>]*\shidden', html)
    assert html.index('id="buscador"') < html.index('id="titular-semana"')
    salto = re.search(r'class="saltar" href="#([\w-]+)"', html).group(1)
    assert f'id="{salto}"' in html
    assert 'class="no-dice"' not in html  # los dos de la portada solo repetían la línea del pie (08/12/2026)
    datos = (WEB / "datos.html").read_text(encoding="utf-8")
    assert "t-seguimiento" not in html and datos.index('id="normas"') < datos.index('id="t-seguimiento"')
    js = (WEB / "portada.js").read_text(encoding="utf-8")
    assert '$("buscador").hidden' not in js


def test_la_tarjeta_de_norma_es_una_sola_y_su_recorrido_no_se_parte():
    app = (WEB / "app.js").read_text(encoding="utf-8")
    assert "function tarjetaNorma(" in app and "(esRutinaria(n) ? null : tiraEnLinea(n)) || lineaDecision(n)" in app
    for script in ("explorar.js", "portada.js"):
        js = (WEB / script).read_text(encoding="utf-8")
        assert "tarjetaNorma(" in js and "tiraEnLinea(" not in js and "antetitulo" not in js, script
    tira = re.search(r"function tiraEnLinea\(n\) \{.*?\n\}", app, re.S).group(0)
    assert "title" not in tira
    assert "i === pasos.length - 1" in tira and '"Derogado"' in tira
    assert '"pendiente"' in tira
    assert 'p.estado === "neutro" && vigorConFecha(todos[i - 1])' in tira
    assert 'corto: "derogación (total o parcial)"' in app and 'cortos.length > 2 ? ", …" : ""' in app
    css = (WEB / "estilos.css").read_text(encoding="utf-8")
    for clase, propiedades in (
        ("tira-linea", ("display: flex", "flex-wrap: wrap")),
        ("tira-linea-corte", ("flex: 1 1 0", "white-space: nowrap", "overflow: hidden", "text-overflow: ellipsis")),
        ("tira-linea-fijo", ("flex: none", "max-width: 100%")),
    ):
        regla = re.search(rf"^\.{clase} \{{([^}}]*)\}}", css, re.M).group(1)
        for propiedad in propiedades:
            assert propiedad in regla, (clase, propiedad)


def test_el_mosaico_es_uno_solo_y_explorar_no_repite_los_cuadrados():
    app = (WEB / "app.js").read_text(encoding="utf-8")
    explorar = (WEB / "explorar.js").read_text(encoding="utf-8")
    assert "function pintarMosaicoPorTema(" in app
    for script in ("explorar.js", "portada.js"):
        js = (WEB / script).read_text(encoding="utf-8")
        assert "pintarMosaicoPorTema(" in js and "mosaico-teselas" not in js, script
    assert "embudo-cuadro" not in explorar and "Pasa el ratón" not in explorar
    assert "Toca un cuadrado para ver de qué trata." in explorar
    # Los recuentos por tema coinciden con la portada: las normas de una sola comunidad van aparte en las dos.
    assert "pintarMosaicoPorComunidad(" in explorar and 'id="mosaico-ccaa"' in (WEB / "datos.html").read_text(encoding="utf-8")
    datos = (WEB / "datos.html").read_text(encoding="utf-8")
    assert re.search(r'<form class="menu-buscador buscador-lista" action="index.html" method="get"', datos)
    assert 'id="ver-normas"' in datos and "const NORMAS_A_LA_VISTA = 10;" in explorar


@pytest.mark.parametrize("pagina", [p.name for p in PAGINAS])
def test_dos_scripts_de_una_pagina_no_declaran_el_mismo_nombre(pagina):
    """Comparten el ámbito global: un `const` repetido deja sin ejecutar el segundo archivo (`node --check` no lo ve)
    y una función repetida pisa a la otra sin avisar."""
    html = (WEB / pagina).read_text(encoding="utf-8")
    nombres = []
    for script in re.findall(r'<script src="([\w-]+\.js)\?', html):
        js = (WEB / script).read_text(encoding="utf-8")
        nombres += re.findall(r"^(?:const|let|(?:async )?function) (\w+)", js, re.M)
    repetidos = sorted({n for n in nombres if nombres.count(n) > 1})
    assert not repetidos, f"{pagina}: {repetidos}"


def test_las_preguntas_sin_dato_van_juntas_en_una_linea():
    app = (WEB / "app.js").read_text(encoding="utf-8")
    css = (WEB / "estilos.css").read_text(encoding="utf-8")
    assert "`Sin datos: ${faltan.join" in app and ".preguntas-sin-datos" in css
    for nombre in ("por qué", "quién la apoyó", "qué pasó después"):
        assert f'sinDato("{nombre}")' in app
    assert "detalle-rotulo" not in app + css


GUION_DECIDIO = r"""
const vm = require("vm"), fs = require("fs");
const salida = { textContent: "" };
const contexto = vm.createContext({ window: {}, document: { getElementById: () => salida, addEventListener() {} } });
for (const ruta of [process.argv[1], process.argv[2]]) vm.runInContext(fs.readFileSync(ruta, "utf8"), contexto);
console.log(vm.runInContext(`${process.argv[3]}.map((decisiones) => {
  estado.indice = { decisiones: Object.keys(DECISION) };
  const normas = decisiones.map((decision) => ({ decision }));
  const filas = estado.indice.decisiones.filter((d) => d !== "tribunal")
    .map((d) => ({ d, delGrupo: normas.filter((x) => x.decision === d) }))
    .filter((f) => f.delGrupo.length > 0 || f.d === "votada");
  pintarDecisionesEsencial(normas, filas);
  return $("decisiones-esencial").textContent;
}).join("\\n")`, contexto));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_la_frase_de_quien_decidio_suma_todas_las_normas_de_la_semana():
    casos = [
        ["votada"] + ["gobierno"] * 3 + ["autonomica"] * 7 + ["tribunal"] * 2 + ["otra"],
        ["gobierno", "autonomica", "tribunal"],
        ["votada", "votada", "otra", "otra"],
        ["votada", "gobierno"],
    ]
    r = subprocess.run(["node", "-e", GUION_DECIDIO, str(WEB / "app.js"), str(WEB / "portada.js"), json.dumps(casos)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    varios, solos, otros, sin_resto = r.stdout.strip().split("\n")
    assert varios.startswith("De las 14 normas") and varios.endswith(
        " El resto: 7 normas autonómicas (no recogemos sus votaciones), 2 decisiones de tribunales y 1 de otro tipo.")
    assert solos.endswith(" El resto: 1 norma autonómica (no recogemos sus votaciones) y 1 decisión de un tribunal.")
    assert otros.endswith(" El resto: 2 de otro tipo.")
    assert "El resto" not in sin_resto


GUION_CABECERA = r"""
const vm = require("vm"), fs = require("fs");
const contexto = vm.createContext({ window: {}, document: { getElementById: () => ({ textContent: "" }), addEventListener() {} } });
for (const ruta of [process.argv[1], process.argv[2]]) vm.runInContext(fs.readFileSync(ruta, "utf8"), contexto);
console.log(vm.runInContext(`${process.argv[3]}.map((I) => textoEtiquetaLegislatura(
  { legislatura: "XV", desde: "2023-08-17", hasta_pleno: "2026-10-06" }, I, I && I.generado)).join("\\n")`, contexto));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_la_cabecera_de_la_legislatura_dice_hasta_donde_llegan_los_datos():
    casos = [{"hasta": "2026-12-07", "fin": "2026-12-23"}, {"hasta": "2026-12-22", "fin": "2026-12-23"}, None,
             {"hasta": "2026-12-21", "fin": "2026-12-23", "generado": "2026-12-23T06:00:00+00:00"}]
    r = subprocess.run(["node", "-e", GUION_CABECERA, str(WEB / "app.js"), str(WEB / "informe.js"), json.dumps(casos)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    antes, despues, sin_datos, cerrada = r.stdout.strip().split("\n")
    assert antes == ("XV legislatura · desde el 17 de agosto de 2023 · datos hasta el 7 de diciembre de 2026. "
                     "Las Cortes se disolvieron el 6 de octubre de 2026; la legislatura acaba el 23 de diciembre de 2026, "
                     "al constituirse las nuevas.")
    assert despues == ("XV legislatura · del 17 de agosto de 2023 al 23 de diciembre de 2026. "
                       "Las Cortes se disolvieron el 6 de octubre de 2026. Cifras del BOE hasta el 22 de diciembre de 2026.")
    assert sin_datos == "Todavía no hay datos de la legislatura."
    assert cerrada == despues.replace("el 22 de diciembre", "el 21 de diciembre")


def test_con_umbral_fijo_no_lleva_la_etiqueta_de_la_legislatura():
    """Abarca desde 1977: bajo la cabecera solo «Datos actualizados el…», sin pedir informe.json."""
    html = (WEB / "umbrales.html").read_text(encoding="utf-8")
    js = (WEB / "umbrales.js").read_text(encoding="utf-8")
    assert '<span id="legislatura-etiqueta" hidden></span> <span id="datos-al"' in html
    assert "pintarEtiquetaLegislatura" not in js and "cargarInforme" not in js


@pytest.mark.skipif(not (WEB / "datos" / "informe.json").exists(),
                    reason="web/datos/ lo genera boe.exportar (no está en Git); en la Action pytest corre antes")
def test_la_guia_cita_las_cifras_de_tramitados_como_ley_del_informe():
    """«43 de los 53» de guia.html tiene que coincidir con los datos publicados."""
    informe = json.loads((WEB / "datos" / "informe.json").read_text(encoding="utf-8"))
    t = informe["tramitados_como_ley"]
    guia = (WEB / "guia.html").read_text(encoding="utf-8")
    assert f"{t['n']} de los {t['convalidados']} convalidados" in guia


# Carga app.js y portada.js en Node con un DOM mínimo y devuelve el JSON de la expresión que se le pasa.
GUION_PORTADA = r"""
const fs = require("fs"), vm = require("vm");
const nodo = () => ({ hijos: [], append(...h) { this.hijos.push(...h); }, setAttribute() {}, addEventListener() {} });
const contexto = { console, window: {}, document: { title: "", createElement: nodo, addEventListener() {} } };
vm.createContext(contexto);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), contexto);
vm.runInContext(fs.readFileSync(process.argv[2], "utf8"), contexto);
console.log(vm.runInContext(`
  estado.indice = { generado: "2026-12-08", temas: ["Trabajo y empleo"] };
  const texto = (x) => typeof x === "string" ? x : (x.textContent || "") + x.hijos.map(texto).join("");
  const clases = (x) => typeof x === "string" ? [] : [x.className, ...x.hijos.flatMap(clases)];
  ${process.argv[3]}
`, contexto));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_pastilla_de_ambito_solo_en_no_estatales_y_destacadas_solo_estatales():
    expresion = """
      const e = { id: "e", rango: "Ley", ambito: "Estatal", impacto: "Directo", fecha: "2026-12-01" };
      const a = { id: "a", rango: "Ley", ambito: "Illes Balears", impacto: "Directo", fecha: "2026-12-02" };
      const t = { id: "t", rango: "Ley", ambito: "Estatal", impacto: "Técnico", fecha: "2026-12-02" };
      const s = { id: "s", rango: "Real Decreto", ambito: "Estatal", impacto: "Subvención", fecha: "2026-12-02" };
      JSON.stringify({
        estatal: texto(tarjetaNorma(e)), autonomica: texto(tarjetaNorma(a)),
        pastillaEstatal: clases(tarjetaNorma(e)).includes("pastilla-ambito"),
        pastillaAutonomica: clases(tarjetaNorma(a)).includes("pastilla-ambito"),
        destacadas: elegirDestacadas([a, e, t, s]).destacadas.map((n) => n.id),
        soloAutonomicas: elegirDestacadas([a]).destacadas.length,
      });
    """
    r = subprocess.run(["node", "-e", GUION_PORTADA, str(WEB / "app.js"), str(WEB / "portada.js"), expresion],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["pastillaAutonomica"] and not d["pastillaEstatal"]
    assert d["autonomica"].startswith("Solo Illes Balears") and "Solo" not in d["estatal"]
    assert d["destacadas"] == ["e"] and d["soloAutonomicas"] == 0  # Subvención (como Técnico) no se destaca


def test_destacadas_excluyen_tabaco_en_el_codigo():
    js = (WEB / "portada.js").read_text(encoding="utf-8")
    assert "Comisionado para el Mercado de Tabacos" in js and "!esRutinaTabaco(n)" in js


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_destacadas_no_incluyen_precios_del_tabaco():
    expresion = """
      const t = { id: "t", titulo: "Resolución del Comisionado para el Mercado de Tabacos, por la que se publican los precios",
                  rango: "Resolución", ambito: "Estatal", impacto: "Directo", fecha: "2026-12-01" };
      const o = { id: "o", titulo: "Ley de otra cosa", rango: "Ley", ambito: "Estatal", impacto: "Directo", fecha: "2026-12-02" };
      JSON.stringify(elegirDestacadas([t, o]).destacadas.map((n) => n.id));
    """
    r = subprocess.run(["node", "-e", GUION_PORTADA, str(WEB / "app.js"), str(WEB / "portada.js"), expresion],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == ["o"]


def test_el_cuarto_nivel_subvencion_tiene_nombre_y_color():
    app = (WEB / "app.js").read_text(encoding="utf-8")
    css = (WEB / "estilos.css").read_text(encoding="utf-8")
    assert 'Subvención: { nombre: "Reparte dinero a una entidad"' in app
    assert ".tesela-Subvención" in css and ".cuadrito-Subvención" in css and "--imp-subvencion" in css


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_titular_de_la_semana_con_y_sin_autonomicas():
    expresion = """
      const n = (impacto, ambito = "Estatal") => ({ impacto, ambito });
      const t = (normas) => titularSemana(normas, "esta semana");
      JSON.stringify({
        sin: t([n("Directo"), n("Técnico")]),
        una: t([n("Directo"), n("Colectivos", "Illes Balears")]),
        varias: t([n("Directo"), n("Directo", "Galicia"), n("Técnico", "Illes Balears")]),
        todas: t([n("Directo", "Galicia"), n("Técnico", "Illes Balears")]),
        vacia: t([]),
        cero: t([n("Técnico"), n("Colectivos", "Galicia")]),
        ceroSin: t([n("Técnico")]),
      });
    """
    r = subprocess.run(["node", "-e", GUION_PORTADA, str(WEB / "app.js"), str(WEB / "portada.js"), expresion],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert "solo de una comunidad" not in d["sin"] and d["sin"].endswith("a mucha gente")
    assert d["sin"].startswith("2 normas esta semana")
    assert ", de ellas 1 solo de una comunidad." in d["una"] and "De todas," in d["una"]
    assert ", de ellas 2 solo de una comunidad." in d["varias"] and d["varias"].startswith("3 normas")
    assert ", de ellas 2 solo de una comunidad." in d["todas"] and "De todas, 1 afecta a mucha gente" in d["todas"]
    assert d["vacia"].startswith("0 normas") and "solo de una comunidad" not in d["vacia"]
    assert d["vacia"].endswith("Ninguna afecta a mucha gente")
    assert d["cero"].endswith("De todas, ninguna afecta a mucha gente")
    assert d["ceroSin"].endswith("Ninguna afecta a mucha gente")


def test_portada_tiene_los_bloques_estatal_y_autonomico():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    for literal in ["Para toda España", "Solo en una comunidad",
                    "Normas de parlamentos autonómicos que el BOE también publica. Solo valen en su comunidad."]:
        assert literal in html


# ---------- «De un vistazo»: etiquetas por reglas (pastillas, ficha y filtros de Explorar) ----------

LEYENDA_DV = {"a": {"crea": "Crea o regula algo nuevo", "ayudas": "Concede ayudas o subvenciones"},
              "d": {"concede": "Concede o reparte dinero", "nada": "No mueve dinero directamente"},
              "c": {"vivienda": "Vivienda", "mayores": "Personas mayores"},
              "e": {"ayuda": "Da ayuda o derechos", "general": "Obliga o regula a todos", "sin_dato": "Sin dato"},
              "u": {"temporal": "Temporal", "emergencia": "De emergencia", "sin_plazo": "Sin plazo conocido"}}

# Pastillas (texto sin el eje para lectores de pantalla) y filtro de una norma, con el DOM mínimo de GUION_TIRA.
GUION_DV = r"""
const fs = require("fs"), vm = require("vm");
const nodo = () => ({ hijos: [], className: "", textContent: "", append(...h) { this.hijos.push(...h); }, setAttribute() {}, addEventListener() {} });
const contexto = { console, window: {}, document: { title: "", createElement: nodo, addEventListener() {} } };
vm.createContext(contexto);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), contexto);
console.log(vm.runInContext(`
  const leyenda = ${process.argv[2]}, casos = ${process.argv[3]};
  const texto = (x) => typeof x === "string" ? x : x.className === "solo-lectores" ? "" : (x.textContent || "") + x.hijos.map(texto).join("");
  JSON.stringify({
    pastillas: casos.map(([e, max]) => { const u = pastillasUnVistazo(e, { max: max === null ? undefined : max, leyenda }); return u && u.hijos.map(texto); }),
    filtros: casos.map(([e]) => [{}, { dinero: "concede" }, { accion: "crea" }, { colectivo: "vivienda" }, { social: "1" }, { dinero: "concede", colectivo: "vivienda" }].map((f) => cumpleUnVistazo(e, f))),
  });
`, contexto));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_las_pastillas_de_un_vistazo_callan_lo_que_no_dice_nada_y_la_tarjeta_pone_tres():
    completa = {"a": ["crea", "ayudas"], "d": "concede", "c": ["vivienda"], "e": "ayuda", "u": "temporal", "s": 1}
    casos = [
        [completa, None],
        [completa, 3],
        [{"a": ["crea"], "d": "nada", "c": [], "e": "general", "u": "sin_plazo"}, None],
        [{"a": [], "d": "nada", "c": [], "e": "sin_dato", "u": "sin_plazo"}, None],
        [{"a": ["no_existe", "crea"], "d": "concede", "c": ["mayores"], "e": "general", "u": "emergencia"}, 3],
        [None, None],
    ]
    r = subprocess.run(["node", "-e", GUION_DV, str(WEB / "app.js"), json.dumps(LEYENDA_DV), json.dumps(casos)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    ficha, tarjeta, simple, vacia, rara, nula = d["pastillas"]
    # En la ficha va todo, por ejes; «Social» al final.
    assert ficha == ["Crea o regula algo nuevo", "Concede ayudas o subvenciones", "Concede o reparte dinero", "Vivienda",
                     "Da ayuda o derechos", "Temporal", "Social"]
    # En la tarjeta, como mucho tres: «Social», el dinero y la duración (si hay) antes que el resto.
    assert tarjeta == ["Social", "Concede o reparte dinero", "Temporal"]
    assert simple == ["Crea o regula algo nuevo", "Obliga o regula a todos"]  # ni «No mueve dinero» ni «Sin plazo conocido»
    assert vacia is None and nula is None  # «Sin dato» tampoco se pinta; sin etiquetas, nada
    assert rara == ["Concede o reparte dinero", "De emergencia", "Personas mayores"]  # el código que la leyenda no conoce se salta
    # Filtros: sin filtros todo pasa; con filtro, una norma sin etiquetas queda fuera; varios filtros se suman.
    assert d["filtros"][0] == [True, True, True, True, True, True]
    assert d["filtros"][2] == [True, False, True, False, False, False]
    assert d["filtros"][5] == [True, False, False, False, False, False]
    assert d["filtros"][4] == [True, True, True, False, False, False]  # rara: concede, crea, mayores; no vivienda, no social


def test_un_vistazo_esta_en_la_ficha_y_en_explorar_pero_no_en_la_portada():
    app = (WEB / "app.js").read_text(encoding="utf-8")
    explorar = (WEB / "explorar.js").read_text(encoding="utf-8")
    portada = (WEB / "portada.js").read_text(encoding="utf-8")
    datos = (WEB / "datos.html").read_text(encoding="utf-8")
    assert "Clasificado por reglas, no por IA; ver motivos" in app and "bloqueUnVistazo(n) ||" in app
    assert "unVistazo: true" in explorar and "unVistazo" not in portada  # la portada no crece con pastillas
    assert "MAX_PASTILLAS_TARJETA = 1" in app and "etiquetas_motivos" in app
    # Cada filtro de Explorar tiene su <select id="f-…"> (actualizar() los recorre por nombre, no por literal).
    for clave in re.search(r"filtros: \{([^}]*)\}", explorar).group(1).split(","):
        clave = clave.split(":")[0].strip()
        assert f'id="f-{clave}"' in datos, clave
    assert "(clasificado por reglas, no por IA)" in datos


def test_la_leyenda_de_un_vistazo_conoce_todos_los_codigos_de_las_semanas():
    """Si un código de web/datos/semanas no está en etiquetas.json, la pastilla no se pinta (sin avisar)."""
    if not (WEB / "datos" / "etiquetas.json").exists():
        pytest.skip("sin web/datos (se genera con python -m boe.exportar)")
    leyenda = json.loads((WEB / "datos" / "etiquetas.json").read_text(encoding="utf-8"))
    desconocidos = set()
    for semana in sorted((WEB / "datos" / "semanas").glob("*.json"))[-3:]:
        for norma in json.loads(semana.read_text(encoding="utf-8"))["normas"]:
            e = norma.get("etiquetas")
            if not e:
                continue
            for eje, valores in (("a", e["a"]), ("d", [e["d"]]), ("c", e["c"]), ("e", [e["e"]]), ("u", [e["u"]])):
                desconocidos |= {(eje, v) for v in valores if v not in leyenda[eje]}
    assert not desconocidos, desconocidos


def test_legislatura_tiene_la_tabla_de_dinero_por_tema():
    assert 'id="tabla-dinero-tema"' in (WEB / "legislatura.html").read_text(encoding="utf-8")
    assert 'id="tabla-dinero-tema"' not in (WEB / "datos.html").read_text(encoding="utf-8")
    js = (WEB / "legislatura.js").read_text(encoding="utf-8")
    assert "function pintarDineroPorTema" in js and "pintarDineroPorTema()" in js


def test_tribunales_tiene_la_seccion_de_renovaciones_de_instituciones():
    html = (WEB / "tribunales.html").read_text(encoding="utf-8")
    for id_ in ("bloque-renovaciones-inst", "lista-renovaciones-inst"):
        assert f'id="{id_}"' in html
    inicio = html.index('id="bloque-renovaciones-inst"')
    seccion = html[inicio:html.index("</section>", inicio)]
    assert "Resumen orientativo" in seccion


def test_tribunales_tiene_esquema_barras_y_linea_sin_no_figura():
    """«Los tribunales»: el esquema «Quién elige» y las barras de duración van encima de las fichas (plegadas en un
    solo detalle), la línea de tiempo la pinta el JS, y ningún texto publica «no figura» ni usa estilos en línea."""
    html = (WEB / "tribunales.html").read_text(encoding="utf-8")
    js = (WEB / "tribunales.js").read_text(encoding="utf-8")
    inicio = html.index('id="bloque-quien-elige"')
    seccion = html[inicio:html.index("</section>\n\n    <section", inicio)]
    assert seccion.index('id="esq-titulo"') < seccion.index('id="br-titulo"') < seccion.index("Ver el detalle y la norma de cada institución")
    assert seccion.count('class="via via-tri"') == 10 and seccion.count('class="br-fila"') == 9
    assert seccion.count('<details class="via via-tri" open>') == 10 and "rol-sin" not in seccion
    assert seccion.count("Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial.") >= 2 + 9
    aviso = "Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial."
    esquema = seccion[seccion.index('id="esq-titulo"'):seccion.index('id="br-titulo"')]
    barras = seccion[seccion.index('id="br-titulo"'):seccion.index("Ver el detalle y la norma")]
    assert aviso in esquema.split('class="via via-tri"')[-1] and aviso in barras.split('class="br-fila"')[-1]
    assert barras.count('class="br-barra') == 9 and barras.count('class="br-ext') == 3
    assert "15 años de servicios" in esquema and "15 años en la categoría" not in html
    assert "Mandato teórico de" in js and aviso in js[js.index("function pintarLineaRenovaciones"):js.index("function pintarRenovacionesInstituciones")]
    assert "Fiscal General" not in seccion[seccion.index('id="br-titulo"'):seccion.index("Ver el detalle")].split("No entran")[0]
    assert 'id="linea-renovaciones-inst"' in html and "Ver los mismos datos en tabla" in html
    assert "pintarLineaRenovaciones(" in js and "defensor_pueblo" in js and "2026-11-18" not in js
    for texto in (html, js):
        assert "no figura" not in texto.lower()
    assert "style=" not in seccion and "setAttribute(\"style\"" not in js
    permitidos = {"Propone o elige", "Mayoría exigida", "Nombra", "Mandato"}
    detalles = re.findall(r'<details class="via via-tri" open>(.*?)</details>', esquema, re.S)
    assert len(detalles) == 10
    for d in detalles:
        assert "<summary>" in d and "<h4>" in d
        rotulos = re.findall(r"<li><span class=\"tri-nodo.*?<strong>(.*?)</strong>", d, re.S)
        assert 3 <= len(rotulos) <= 4 and set(rotulos) <= permitidos
    assert 'matchMedia("(min-width: 761px)")' in js


def test_las_entradas_del_glosario_con_enlace_usan_https_y_dominios_permitidos():
    js = (WEB / "app.js").read_text(encoding="utf-8")

    def lista(nombre):
        return set(re.findall(r'"([a-z0-9.-]+\.[a-z]{2,})"', re.search(nombre + r" = \[(.*?)\];", js, re.S).group(1)))

    fuente = lista("DOMINIOS_FUENTE")
    glosario = lista("DOMINIOS_GLOSARIO") | fuente  # DOMINIOS_GLOSARIO reutiliza DOMINIOS_FUENTE con `...`
    nuevos = {"www.tribunalconstitucional.es", "www.poderjudicial.es", "www.tcu.es", "www.defensordelpueblo.es", "www.fiscal.es"}
    assert not (fuente & nuevos), "los enlaces hechos con datos de normas no deben admitir estos dominios"
    assert nuevos <= glosario
    bloque = js[js.index("const GLOSARIO"):js.index("const TIPO_A_TERMINO")]
    esperadas = ["tribunal constitucional", "consejo general del poder judicial", "tribunal supremo",
                 "tribunal de cuentas", "defensor del pueblo", "fiscal general del estado"]
    urls = re.findall(r'"(https?://[^"]+)"\]', bloque)
    assert len(urls) == len(esperadas)
    for clave in esperadas:
        linea = next(l for l in bloque.splitlines() if l.lstrip().startswith(f'"{clave}":'))
        m = re.search(r'"(https?://[^"]+)"\],?\s*$', linea)
        assert m, clave
        assert m.group(1).startswith("https://"), clave
        assert m.group(1).split("/")[2] in glosario, clave


def test_el_decreto_ley_autonomico_no_usa_la_definicion_del_estatal():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    mapa = js[js.index("const TIPO_A_TERMINO"):js.index("let contadorTerminos")]
    assert '"Decreto-ley": "decreto-ley autonómico"' in mapa
    definicion = js[js.index('  "decreto-ley autonómico": ["Decreto-ley autonómico",'):].split("],", 1)[0]
    assert "Congreso" not in definicion and "artículo 86" not in definicion


def test_la_ficha_pinta_la_lectura_por_capas_con_el_mismo_minimo_que_los_datos_y_marcada_como_reglas():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert f"const MIN_FILAS_CAPA1 = {capa1.MIN_FILAS};" in js  # la misma regla que boe.capa1.se_publica
    assert f"const MIN_FILAS_CAPA1_CON_QUE = {capa1.MIN_FILAS_CON_QUE};" in js
    assert "Extraído del texto por reglas, no por IA" in js
    assert 'const ETIQUETA_IMPORTE = { maximo: "Máximo:", total: "Total:" };' in js  # tipo_importe de Cuánto
    assert not re.search(r"innerHTML[^\n]*capa1|capa1[^\n]*innerHTML", js)


def test_la_ficha_pone_lo_esencial_tras_el_recorrido_y_un_solo_aviso():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    ficha = js[js.index("function pintarFicha(n)"):js.index("const TITULO_BASE")]
    orden = [ficha.index(x) for x in ('id: "ficha-titulo"', "bloqueUnVistazo(n)", "recorrido(n,", "bloqueLecturaPorCapas(n)")]
    assert orden == sorted(orden)
    assert ficha.count("Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial.") == 1
    capas = js[js.index("function bloqueLecturaPorCapas(n)"):js.index("function pintarFicha(n)")]
    assert 'clase: "aviso"' not in capas and "asesoramiento" not in capas


# Pinta la ficha entera con el resto de bloques sustituidos por marcas; queda el orden real y el aviso.
GUION_FICHA = r"""
const fs = require("fs"), vm = require("vm");
const nodo = () => ({ hijos: [], className: "", textContent: "", append(...h) { this.hijos.push(...h); }, setAttribute() {}, addEventListener() {} });
const caja = { hijos: [], replaceChildren(...h) { this.hijos = h; } };
const contexto = { console, window: {}, caja, document: { title: "", createElement: nodo, getElementById: () => caja, addEventListener() {} } };
vm.createContext(contexto);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), contexto);
console.log(vm.runInContext(`
  for (const f of ["etiquetas", "bloqueUnVistazo", "recorrido", "botonCompartir", "listaPreguntas", "identificadorBoe"]) globalThis[f] = () => f;
  for (const f of ["preguntaQueEs", "preguntaPorQue", "preguntaCompetencia", "preguntaQuienAplica", "preguntaQuienApoyo", "preguntaDespues", "preguntaEncargos"]) globalThis[f] = () => null;
  const texto = (x) => typeof x === "string" ? x : (x.textContent || "") + x.hijos.map(texto).join(" ");
  const fila = { cita: "una cita", parrafo: 1 };
  pintarFicha({ titulo: "titular", capa1: { que: fila, cuando: fila, plazo: fila } });
  JSON.stringify(caja.hijos.map(texto));
`, contexto));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_la_ficha_pintada_lleva_el_aviso_una_vez_aunque_falte_en_los_datos():
    r = subprocess.run(["node", "-e", GUION_FICHA, str(WEB / "app.js")], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d[1] == "titular" and d[2:4] == ["bloqueUnVistazo", "recorrido"] and d[4].startswith("Lo esencial del texto oficial")
    assert sum(x.count("no es asesoramiento jurídico") for x in d) == 1
    assert d[-1] == "Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial."


# «¿Qué es?» con distintas filas «Qué» en «Lo esencial»: devuelve el texto de la respuesta y el del detalle.
GUION_QUE_ES = r"""
const fs = require("fs"), vm = require("vm");
const nodo = () => ({ hijos: [], className: "", textContent: "", append(...h) { this.hijos.push(...h); }, setAttribute() {}, addEventListener() {} });
const contexto = { console, window: {}, document: { title: "", createElement: nodo, getElementById: nodo, addEventListener() {} } };
vm.createContext(contexto);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), contexto);
console.log(vm.runInContext(`
  for (const f of ["lineaTipo", "termino", "seccionCambios"]) globalThis[f] = () => f;
  bloqueCreditos = () => [];
  const texto = (x) => typeof x === "string" ? x : Array.isArray(x) ? x.map(texto).join(" ") : (x.textContent || "") + x.hijos.map(texto).join(" ");
  pregunta = (q, respuesta, detalle) => ({ respuesta: texto(respuesta), detalle: texto(detalle) });
  const fila = { cita: "una cita", parrafo: 1 };
  const objeto = "1. Esta orden tiene por objeto regular las ayudas al alquiler.";
  const caso = (capa1) => preguntaQueEs({ id: "x", fecha: "2026-12-01", titulo: "Orden", rango: "Orden", organo: "Ministerio",
    resumen_cambios: { articulos: 2, normas: 1 }, textos_oficiales: { objeto: { texto: objeto } }, capa1 });
  const bloque = (cita) => ({ que: { cita, parrafo: 1 }, cuando: fila, plazo: fila });
  JSON.stringify({
    contenida: caso(bloque("ESTA orden tiene por objeto regular  las ayudas al alquiler y fijar sus bases:")),
    corta: caso(bloque("Esta orden tiene por objeto regular las ayudas")),
    distinta: caso(bloque("Se convocan las becas del curso.")),
    sin_bloque: caso({ que: { cita: objeto, parrafo: 1 } }),
    filas: [["que"], ["que", "cuando"], ["cuando", "plazo"], ["cuando", "cuanto", "plazo"]]
      .map((claves) => (filasCapa1({ capa1: Object.fromEntries(claves.map((k) => [k, fila])) }) || []).length),
  });
`, contexto));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")
def test_que_es_no_repite_la_frase_que_ya_ensena_lo_esencial():
    r = subprocess.run(["node", "-e", GUION_QUE_ES, str(WEB / "app.js")], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    cambia = "Cambia 2 artículos de 1 norma."
    assert d["contenida"]["respuesta"].strip() == f"Orden (Ministerio). {cambia}"
    assert cambia not in d["contenida"]["detalle"]
    assert d["filas"] == [0, 2, 0, 3]  # dos filas bastan si una es «Qué»; si no, tres
    for caso in ("corta", "distinta", "sin_bloque"):
        assert "Según la propia norma:" in d[caso]["respuesta"], caso
        assert "regular las ayudas al alquiler" in d[caso]["respuesta"], caso
        assert d[caso]["detalle"].count(cambia) == 1, caso


# Buscador de la portada: ejecuta el buscarNormas real con filas de prueba y devuelve [ids, equivalencias] de cada consulta.
GUION_BUSCAR = r"""
const fs = require("fs"), vm = require("vm");
const nodo = () => ({ append() {}, setAttribute() {}, addEventListener() {} });
const contexto = { console, window: {}, document: { title: "", createElement: nodo, addEventListener() {} } };
vm.createContext(contexto);
for (const f of ["app.js", "equivalencias.js", "portada.js"]) vm.runInContext(fs.readFileSync(`${process.argv[1]}/${f}`, "utf8"), contexto);
const { filas, consultas } = JSON.parse(process.argv[2]);
Object.assign(contexto, { filas, consultas });
console.log(vm.runInContext(`
  const lista = filas.map(filaBuscable);
  JSON.stringify(consultas.map((q) => {
    const r = buscarNormas(lista, q);
    return r && [r.filas.map((f) => f[0]), r.equivalencias, textoCuenta(r.filas.length, r.equivalencias, r.porAno)];
  }));
`, contexto));
"""

# De la más reciente a la más antigua (como buscar.json). Titulares como los del BOE, algunos resumidos y con id de prueba.
NORMAS_BUSCAR = {
    "BOE-A-2026-26373": "Para la revalorización de las pensiones públicas y otras medidas urgentes en materia de Seguridad Social.",
    "BOE-A-2026-22617": "Subvenciones para la promoción de vivienda destinada al alquiler asequible.",
    "BOE-A-2026-20001": "Se adoptan medidas urgentes para reforzar la estabilidad de los contratos de arrendamiento de vivienda habitual.",
    "BOE-A-2025-20002": "Recurso de amparo n.º 2951/2025, interpuesto por el Ministerio Fiscal.",
    "BOE-A-2025-15741": "Se amplía el permiso de nacimiento y cuidado, mediante la modificación del texto refundido de la Ley del Estatuto de los Trabajadores…",
    "BOE-A-2025-10001": "Suspensión de autorizaciones de arrendamiento de vehículos con conductor y de licencias de autotaxi.",
    "BOE-A-2025-10000": "Se determinan las condiciones para la cobertura en caso de impagos del alquiler de viviendas.",
    "BOE-A-2024-10000": "Se adoptan medidas urgentes para la simplificación y mejora del nivel asistencial de la protección por desempleo.",
}


def buscar(*consultas, normas=None):
    filas = [[i, "2026-01-01", t, 0, "Directo", "46/2026" if i.endswith("26373") else None]
             for i, t in (normas or NORMAS_BUSCAR).items()]
    r = subprocess.run(["node", "-e", GUION_BUSCAR, str(WEB), json.dumps({"filas": filas, "consultas": consultas})],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


con_node = pytest.mark.skipif(not shutil.which("node"), reason="sin Node.js (en la Action sí está)")


@con_node
def test_el_buscador_entiende_palabras_corrientes_y_dice_que_ha_buscado():
    pensiones, de_las, paternidad, baja = buscar("subida pensiones", "Subida de las pensiones", "permiso paternidad", "baja por paternidad")
    assert pensiones == de_las == [["BOE-A-2026-26373"], ["revalorización"], "1 norma coincide. También se ha buscado: revalorización."]
    assert paternidad[:2] == baja[:2] == [["BOE-A-2025-15741"], ["nacimiento y cuidado"]]


@con_node
def test_el_buscador_pone_primero_lo_literal_y_al_final_lo_que_esta_dentro_de_otra_palabra():
    alquiler, paro = buscar("alquiler", "paro")
    # Las dos literales, aunque una sea más antigua que la equivalente; el alquiler de coches no entra.
    assert alquiler[:2] == [["BOE-A-2026-22617", "BOE-A-2025-10000", "BOE-A-2026-20001"], ["arrendamiento de vivienda"]]
    assert paro[:2] == [["BOE-A-2024-10000", "BOE-A-2025-20002"], ["desempleo"]]  # «amparo», detrás pero sin perderse


@con_node
def test_sin_equivalencia_la_busqueda_es_la_literal_de_siempre():
    pensiones, identificador, numero, nada, corta = buscar(
        "pensiones", "BOE-A-2025-15741", "46/2026", "subida zanahorias", "a")
    assert pensiones == [["BOE-A-2026-26373"], [], "1 norma coincide."]
    assert identificador[:2] == [["BOE-A-2025-15741"], []]
    assert numero[:2] == [["BOE-A-2026-26373"], []]
    assert nada[:2] == [[], []]  # la equivalencia no cubre la otra palabra: ni resultados ni aviso
    assert corta is None


@con_node
def test_las_coincidencias_dentro_de_palabra_no_tapan_la_equivalencia():
    normas = {f"BOE-A-2026-{i}": "Transposición de la Directiva (UE) 2019/1158." for i in range(100, 130)}
    normas["BOE-A-2025-1"] = "Se modifica el Reglamento del Impuesto sobre el Valor Añadido (Directiva 2006/112/CE)."
    (ids, usadas, cuenta), = buscar("iva", normas=normas)
    assert ids[0] == "BOE-A-2025-1" and len(ids) == len(set(ids)) == 31
    assert cuenta == ("31 normas coinciden; se muestran 25. Añade otra palabra para afinar. "
                      "También se ha buscado: impuesto sobre el valor añadido.")


@con_node
def test_el_diccionario_del_buscador_esta_bien_escrito():
    """Sin formas repetidas ni palabras vacías en `dice` (se quitan de la consulta y no coincidirían nunca)."""
    guion = GUION_BUSCAR.split("const { filas")[0] + (
        'console.log(vm.runInContext("JSON.stringify([EQUIVALENCIAS, [...PALABRAS_VACIAS], '
        'EQUIVALENCIAS.flatMap((e) => e.dice.map(raices))])", contexto));')
    r = subprocess.run(["node", "-e", guion, str(WEB)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    equivalencias, vacias, raices = json.loads(r.stdout)
    formas = [d for e in equivalencias for d in e["dice"]]
    assert len(raices) == len(set(raices))  # ni repetidas ni singular y plural de la misma
    assert not [d for d in formas if set(d.split()) & set(vacias)]
    assert all(e["dice"] and e["boe"] for e in equivalencias)


NORMAS_FORMAS = {
    "BOE-A-2026-1": "Se establece el permiso de conducción.",
    "BOE-A-2026-2": "Se amplía el permiso de nacimiento y cuidado.",
    "BOE-A-2026-3": "Se actualizan las retribuciones del personal al servicio del sector público; incremento retributivo de los funcionarios.",
    "BOE-A-2026-4": "Se fija el salario mínimo interprofesional.",
}


@con_node
def test_el_buscador_da_lo_mismo_en_singular_y_en_plural():
    pares = [("permiso de conducir", "permisos de conducir"), ("carnet de conducir", "carnets de conducir"),
             ("baja por maternidad", "bajas por maternidad"), ("permiso de paternidad", "permisos de paternidad"),
             ("sueldo funcionario", "sueldo funcionarios"), ("carné de conducir", "carnés de conducir"), ("subida sueldo funcionarios", "subida sueldos funcionarios"),
             ("subida de salario al funcionario", "subida de salarios a los funcionarios"), ("subida salarial", "subidas salariales")]
    r = buscar(*[q for par in pares for q in par], normas=NORMAS_FORMAS)
    for (uno, varios), a, b in zip(pares, r[::2], r[1::2]):
        assert a[0] and a[:2] == b[:2], (uno, varios, a, b)


@con_node
def test_el_buscador_no_confunde_interes_con_interior_ni_medicinas_con_medicina():
    normas = {"BOE-A-2026-1": "Revalorización de pensiones. Ministerio del Interior.", "BOE-A-2026-2": "Especialidad de Medicina del Trabajo."}
    interes, medicinas = buscar("subida interes", "medicinas", normas=normas)
    assert interes[0] == [] and medicinas[0] == []


@con_node
def test_las_retribuciones_del_sector_publico_no_dependen_de_un_porcentaje():
    normas = {"BOE-A-2026-1": "Retribuciones del personal al servicio del sector público."}
    (ids, usadas, _), = buscar("subida salario", normas=normas)
    assert ids == ["BOE-A-2026-1"] and usadas == ["retribuciones del personal al servicio del sector público"]
    assert "0,5 por ciento" not in (WEB / "equivalencias.js").read_text(encoding="utf-8")


@con_node
def test_un_ano_suelto_pone_primero_los_titulares_que_lo_llevan_sin_quitar_resultados():
    normas = {"BOE-A-2026-24189": "Se fija el salario mínimo interprofesional para 2027.",
              "BOE-A-2025-24000": "Se fija el salario mínimo interprofesional para 2026.",
              "BOE-A-2026-26373": "Revalorización de las pensiones."}
    smi, literal, completo, parcial, numero = buscar(
        "smi 2026", "salario 2026", "BOE-A-2026-24189", "26373", "46/2026", normas=normas)
    # La «para 2027» (publicada en 2026) no se pierde: va detrás.
    assert smi[0] == literal[0] == ["BOE-A-2025-24000", "BOE-A-2026-24189"]
    assert completo[0] == ["BOE-A-2026-24189"]
    assert parcial[0] == numero[0] == ["BOE-A-2026-26373"]


@con_node
def test_con_ano_en_el_titular_no_se_dice_que_son_las_mas_recientes():
    normas = {f"BOE-A-2026-{i}": "Impuestos." for i in range(100, 130)}
    normas["BOE-A-2025-1"] = "Impuestos para 2026."
    (ids, _, cuenta), = buscar("impuestos 2026", normas=normas)
    assert len(ids) == 31 and ids[0] == "BOE-A-2025-1"
    assert "se muestran 25." in cuenta and "recientes" not in cuenta


@con_node
def test_las_palabras_ajenas_a_la_equivalencia_se_buscan_como_se_escriben():
    normas = {"BOE-A-2026-1": "Impuesto sobre el Valor Añadido en el tratado de Madrid."}
    tras, tres, madres, escrita = buscar("iva tras", "iva tres", "iva madres", "iva tratado", normas=normas)
    assert tras[0] == tres[0] == madres[0] == []
    assert escrita[0] == ["BOE-A-2026-1"]


@con_node
def test_el_ano_ordena_dentro_de_cada_grupo_y_no_cuenta_un_numero_con_barra():
    normas = {"BOE-A-2025-1": "Recurso de amparo sobre el año 2025.",
              "BOE-A-2025-2": "Subsidio por desempleo, Ley 3/2025.",
              "BOE-A-2025-3": "Prestación por desempleo para 2025.",
              "BOE-A-2025-4": "Medidas contra el paro."}
    (ids, _, _), = buscar("paro 2025", normas=normas)
    # Palabras escritas, equivalencias (la del año en el titular, delante) y dentro de otra palabra.
    assert ids == ["BOE-A-2025-4", "BOE-A-2025-3", "BOE-A-2025-2", "BOE-A-2025-1"]


# Escribe en el buscador con un DOM mínimo y anota el estado justo después y pasado el aplazamiento.
GUION_ANUNCIO = r"""
const fs = require("fs"), vm = require("vm");
const nodo = () => ({ hidden: true, value: "", textContent: "", oyentes: {}, append() {}, setAttribute() {},
  replaceChildren(...h) { this.textContent = h.filter((x) => typeof x === "string").join(""); },
  addEventListener(tipo, f) { this.oyentes[tipo] = f; } });
const ids = {};
const contexto = { console, setTimeout, window: {},
  document: { title: "", createElement: nodo, addEventListener() {}, getElementById: (i) => ids[i] || (ids[i] = nodo()) } };
vm.createContext(contexto);
for (const f of ["app.js", "equivalencias.js", "portada.js"]) vm.runInContext(fs.readFileSync(`${process.argv[1]}/${f}`, "utf8"), contexto);
vm.runInContext("cargarBusqueda = async () => []; prepararBuscador();", contexto);
const $ = (i) => contexto.document.getElementById(i);
const foto = () => [$("resultados").hidden, $("resultados-cuenta").textContent.slice(0, 16)];
const escribe = async (q) => { $("q").value = q; await $("q").oyentes.input(); };
const espera = () => new Promise((r) => setTimeout(r, 300));
(async () => {
  const fotos = [];
  await escribe("zanahoria"); fotos.push(foto());
  await espera(); fotos.push(foto());
  await escribe(""); fotos.push(foto());
  await escribe("zanahoria"); await escribe(""); await espera(); fotos.push(foto());
  console.log(JSON.stringify(fotos));
})();
"""


@con_node
def test_el_recuento_se_anuncia_despues_de_mostrar_los_resultados():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert re.search(r'<p id="resultados-cuenta"[^>]*aria-live="polite"', html)
    assert not re.search(r'<section id="resultados"[^>]*aria-live', html)
    r = subprocess.run(["node", "-e", GUION_ANUNCIO, str(WEB)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == [[False, ""], [False, "No hay ninguna n"], [True, ""], [True, ""]]


@con_node
def test_un_fallo_de_carga_tras_borrar_la_busqueda_no_abre_la_seccion():
    guion = GUION_ANUNCIO.split("const espera")[0] + """
(async () => {
  let falla;
  contexto.cargarBusqueda = () => new Promise((_, rechaza) => { falla = rechaza; });
  contexto.console = { warn() {} };
  const primera = escribe("zanahoria");
  await escribe("");
  falla(new Error("sin red"));
  await primera;
  console.log(JSON.stringify(foto()));
})();
"""
    r = subprocess.run(["node", "-e", guion, str(WEB)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == [True, ""]
