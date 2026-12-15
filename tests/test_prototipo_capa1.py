"""Pruebas del prototipo de capa 1 (reglas, sin IA): textos cortos de ejemplo, sin depender de datos/crudo."""

import importlib.util
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("prototipo_capa1", RAIZ / "herramientas" / "prototipo_capa1.py")
p1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p1)

BUTANO = "\n".join([
    "La Orden IET/389/2015, de 5 de marzo, establece que los precios producirán efectos a partir del tercer martes.",
    "El artículo 3 del Real Decreto-ley 25/2026, de 29 de septiembre, regula las medidas desde la entrada en vigor "
    "de este real decreto-ley hasta el 30 de junio de 2027.",
    "Esta Dirección General de Política Energética y Minas ha resuelto lo siguiente:",
    "Primero. Ámbito de aplicación.",
    "1. Esta resolución se aplicará al butano comercial en envases de carga igual o superior a 8 kg e inferior a 20 kg.",
    "Segundo. Precio máximo de venta antes de impuestos.",
    "Desde las cero horas del día 17 de noviembre de 2026, el precio máximo de venta, antes de impuestos, "
    "será de 127,7838 cts.€/kg.",
    "El coste de comercialización, según la Ley 38/2003, de 17 de noviembre, es de 60,8099 cts.€/Kg.",
    "Quinto. Eficacia.",
    "Esta resolución surtirá efectos desde el día 17 de noviembre de 2026.",
    "Contra la presente resolución puede interponerse recurso de alzada en el plazo de un mes.",
    "Madrid, 12 de noviembre de 2026.–El Director General.",
])

DECRETO = "\n".join([
    "El presente real decreto se dicta al amparo del artículo 149.1.3.ª de la Constitución, en el ejercicio 2026.",
    "Artículo 1. Objeto.",
    "1. Este real decreto tiene por objeto regular la concesión directa de una subvención a una fundación.",
    "Artículo 2. Beneficiarios.",
    "La entidad beneficiaria de la subvención será la Fundación Ejemplo.",
    "Artículo 3. Cuantía.",
    "El importe máximo asciende a cincuenta y nueve mil trescientos diez euros (59.310,00 €), con cargo al presupuesto.",
    "Artículo 4. Solicitud.",
    "En el plazo máximo de diez días hábiles desde la fecha de entrada en vigor, deberá presentarse la solicitud.",
    "Disposición final única. Entrada en vigor.",
    "Este real decreto entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado».",
])


def test_cuanto_cts_euro_kg_con_kg_en_mayusculas():
    lista = BUTANO.splitlines()
    ini, _ = p1.inicio_dispositivo(lista)
    f = p1.fila_cuanto(lista, ini)
    assert f["importe"] == "127,7838 cts.€/kg" and f["parrafo"] == 7
    assert [lista[7][a:b] for a, b in p1.importes(lista[7])] == ["60,8099 cts.€/Kg"]


def test_cuanto_y_plazo_solo_en_la_parte_que_manda():
    lista = ["Según datos, la limpieza costó 11,6 millones de euros en 2023, en el plazo de un año.",
             "En su virtud, dispongo:", "Artículo único. Se aprueba el programa sin más cifras que explicar aquí."]
    ini, _ = p1.inicio_dispositivo(lista)
    assert ini == 1 and p1.fila_cuanto(lista, ini) is None and p1.fila_plazo(lista, ini) is None


def test_entro_en_vigor_es_cuando_y_no_que():
    lista = ["El presente Acuerdo entró en vigor el 24 de enero de 2024, fecha de la última de sus firmas.",
             "Ha resuelto lo siguiente:"]
    assert p1.fila_cuando(lista, 0)["parrafo"] == 1
    assert p1.fila_que(["Ha resuelto lo siguiente:", lista[0]], 0, True) is None


def test_ninguna_y_las_cinco_solo_cuentan_citas_literales():
    solo_clasificado = {"filas": {"a_quien": {"clasificado": {"texto": "x"}}}}
    c = p1._cuenta([solo_clasificado])
    assert c["ninguna"]["n"] == 1 and c["a_quien_literal"]["n"] == 0 and c["a_quien_o_competencias"]["n"] == 1


def test_cuanto_descarta_anios_normas_y_articulos():
    for texto in ["Ley 38/2003, de 17 de noviembre, del ejercicio 2026 y el artículo 149.1.3.ª y el 22.2.c).",
                  "Real Decreto 1001/2026, de 18 de noviembre, para 2026 y 2027.",
                  "Los euros se pagan a quien corresponda; el euro es la moneda."]:
        assert p1.importes(texto) == []


def test_cuanto_cifras_en_letra_y_porcentajes():
    t = "La cuantía será de ciento veinte mil euros, y un 15 % más."
    assert [t[a:b] for a, b in p1.importes(t)] == ["ciento veinte mil euros", "15 %"]
    t = "Se pagará un 10 por ciento del total."
    assert [t[a:b] for a, b in p1.importes(t)] == ["10 por ciento"]
    f = p1.fila_cuanto(DECRETO.splitlines(), 1)
    assert f["parrafo"] == 7 and f["importe"] == "cincuenta y nueve mil trescientos diez euros"


def test_cuando_surtira_efectos_y_no_toma_el_preambulo():
    lista = BUTANO.splitlines()
    ini, formula = p1.inicio_dispositivo(lista)
    assert ini == 2 and formula  # «ha resuelto lo siguiente:» marca el inicio de la parte que manda
    f = p1.fila_cuando(lista, ini)
    assert f["parrafo"] == 10
    assert f["cita"] == "Esta resolución surtirá efectos desde el día 17 de noviembre de 2026."
    # El preámbulo (párrafos 1-2) habla de efectos y entrada en vigor de OTRAS normas: no cuenta.
    assert p1.fila_cuando(lista[:2], 0) is None


def test_cuando_vacio_si_no_hay_parrafo_claro():
    lista = ["Se aprueba el reglamento.", "La entrada en vigor de la norma se comunicará.", "Entrada en vigor.",
             "Disposición final. Entrada en vigor."]
    assert p1.fila_cuando(lista, 0) is None


def test_cuando_exige_que_hable_de_si_misma_y_largo_minimo():
    # Corto (< MIN_PARRAFO_VIGENCIA): se descarta aunque sea correcto
    assert p1.fila_cuando(["Esta orden entrará en vigor mañana."], 0) is None
    lista = ["Los precios de la Orden anterior surtirán efectos desde el día siguiente a la publicación oficial."]
    assert p1.fila_cuando(lista, 0) is None


def test_plazo_fuerte_y_no_recurso():
    lista = DECRETO.splitlines()
    f = p1.fila_plazo(lista, 1)
    assert f["parrafo"] == 9 and f["tipo"] == "plazo" and f["cita"].startswith("En el plazo máximo de diez días")
    # El recurso de alzada «en el plazo de un mes» es texto estándar: no es el plazo de la norma
    ini, _ = p1.inicio_dispositivo(BUTANO.splitlines())
    assert p1.fila_plazo(BUTANO.splitlines(), ini) is None


def test_plazo_a_partir_de_solo_si_es_temporal():
    assert p1.fila_plazo(["Se calculará a partir de los datos del conjunto del sistema productivo nacional."], 0) is None
    f = p1.fila_plazo(["Las ayudas se podrán solicitar a partir del día 1 de marzo de 2027 en la sede."], 0)
    assert f and f["tipo"] == "a_partir_de"


def test_que_y_a_quien():
    lista = DECRETO.splitlines()
    ini, _ = p1.inicio_dispositivo(lista)
    q = p1.fila_que(lista, ini, False)
    assert q["parrafo"] == 3 and q["cita"].startswith("Este real decreto tiene por objeto regular")
    a = p1.fila_a_quien(lista, ini, {"competencias": {"a_quien": {"valor": "ayuda", "texto": "Reparte dinero"}}})
    assert a["parrafo"] == 5 and "beneficiaria" in a["cita"]
    assert a["clasificado"] == {"valor": "ayuda", "texto": "Reparte dinero"}


def test_a_quien_solo_competencias_no_es_cita():
    a = p1.fila_a_quien(["Algo sin ámbito."], 0, {"competencias": {"a_quien": {"valor": "x", "texto": "Texto"}}})
    assert "cita" not in a and a["clasificado"]["texto"] == "Texto"
    assert p1.fila_a_quien(["Algo sin ámbito."], 0, {}) is None


def test_a_quien_ignora_de_aplicacion_supletoria_de_otra_norma():
    lista = ["Será también de aplicación la Ley 40/2015, de 1 de octubre, de Régimen Jurídico del Sector Público."]
    assert p1.fila_a_quien(lista, 0, {}) is None


def test_a_quien_descarta_disposicion_que_modifica_otra_norma():
    modifica = ("Disposición final duodécima. Modificación del Real Decreto 9/2015, de 16 de enero. "
                "Se modifican las condiciones de aplicación de la normativa comunitaria a las explotaciones.")
    assert p1.fila_a_quien([modifica], 0, {}) is None
    # «condiciones de aplicación» contenía «es de aplicación» (sin límite de palabra)
    cuerpo = "El Real Decreto 9/2015, por el que se regulan las condiciones de aplicación de la normativa, queda modificado como sigue:"
    assert p1.fila_a_quien([cuerpo], 0, {}) is None
    legitima = "Será de aplicación a las personas que residan en el territorio nacional."
    assert p1.fila_a_quien([modifica, legitima], 0, {}) is None  # sin encabezado de ámbito, no hay «A quién»
    a = p1.fila_a_quien(["Artículo 2. Ámbito de aplicación.", legitima], 0, {})
    assert a["parrafo"] == 2 and a["cita"].startswith("Será de aplicación a las personas")


def test_a_quien_descarta_otro_encabezado_y_citas_que_acaban_en_dos_puntos():
    enc = "Artículo 2. Ámbito de aplicación."
    assert p1.fila_a_quien([enc, "Artículo 3. Requisitos de las personas solicitantes y su forma de acreditarlos"], 0, {}) is None
    assert p1.fila_a_quien([enc, "Podrán solicitar la ayuda las personas que cumplan los siguientes requisitos:"], 0, {}) is None


def test_citas_que_empiezan_en_minuscula_se_descartan():
    assert p1.fila(["que contengan mezclas con un 0,1 % de cadmio en peso total."], 0, 0) is None
    assert p1.fila(["Se destinan 3 millones de euros a esta línea de ayudas."], 0, 0)["parrafo"] == 1


def test_frases_no_corta_en_siglas_con_puntos():
    p = "Renfe Viajeros S.M.E. SA aplicará un descuento. Otra frase. La empresa S.A. Gamma firma."
    assert [p[a:b].strip() for a, b in p1.frases(p)] == [
        "Renfe Viajeros S.M.E. SA aplicará un descuento.", "Otra frase.", "La empresa S.A. Gamma firma."]


def test_cuanto_y_plazo_ignoran_preambulo_y_anexo_modelo():
    lista = ["PREÁMBULO", "Según datos de la empresa, la limpieza costó 11,6 millones de euros en 2023 y requiere plazo de diez días.",
             "Artículo 1. Objeto.", "Esta ley regula las sanciones aplicables a la conducta descrita en la norma.",
             "ANEXO I", "Modelo de convenio",
             "La aportación será de 5.000 euros y se abonará en el plazo de diez días desde la firma."]
    ini, _ = p1.inicio_dispositivo(lista)
    assert p1.inicio_cuanto_plazo(lista, ini) == 2
    modelo = p1.parrafos_modelo(lista)
    assert modelo == {4, 5, 6}
    assert p1.fila_cuanto(lista, 2, modelo) is None and p1.fila_plazo(lista, 2, None, modelo) is None


def test_que_resolucion_no_repite_el_ambito():
    lista = BUTANO.splitlines()
    ini, formula = p1.inicio_dispositivo(lista)
    q = p1.fila_que(lista, ini, formula)
    assert q["parrafo"] == 7 and q["cita"].startswith("Desde las cero horas")


def test_frases_no_corta_en_enumeradores_ni_abreviaturas():
    p = "1. Esta resolución se aplicará según el art. 4 y el núm. 5 del anexo. Otra frase distinta."
    assert [p[a:b].strip() for a, b in p1.frases(p)] == [
        "1. Esta resolución se aplicará según el art. 4 y el núm. 5 del anexo.", "Otra frase distinta."]


def test_cita_salta_encabezados_y_numerales_sueltos():
    assert p1.cita_en("Uno. Se modifica el artículo 5 de la ley en los términos siguientes.", 0)[0].startswith("Se modifica el artículo 5")
    assert p1.cita_en("Artículo único. Se aprueba el reglamento adjunto a esta orden ministerial.", 0)[0].startswith("Se aprueba")


def test_cita_recortada_sigue_siendo_literal():
    p = "Esta frase muy larga " + "con palabras de relleno " * 40 + "y fija un importe de 12,5 euros para todos " + "y más " * 40 + "fin."
    ini = p.index("12,5")
    cita, truncada = p1.cita_en(p, ini)
    assert truncada and "12,5" in cita and cita in p and len(cita) <= p1.CAP_CITA


def test_cita_literal_normaliza_espacios_y_comprueba_el_parrafo():
    texto = DECRETO
    f = p1.extraer({"id": "X", "competencias": {}}, texto)
    assert f["que"]["cita"] == "Este real decreto tiene por objeto regular la concesión directa de una subvención a una fundación."
    assert p1.cita_literal(texto, f["que"])
    falsa = {"cita": "Este real decreto entrará en vigor el 1 de enero", "parrafo": 3}  # está en el texto, en OTRO párrafo
    assert not p1.cita_literal(texto, falsa)
    assert not p1.cita_literal(texto, {"cita": "x", "parrafo": 999})


def test_extraer_todas_las_filas_son_citas_literales():
    f = p1.extraer({"id": "X", "competencias": {}}, DECRETO)
    assert set(f) == {"que", "a_quien", "cuando", "cuanto", "plazo"}
    for fila in f.values():
        assert fila and p1.cita_literal(DECRETO, fila)
    assert f["cuando"]["parrafo"] == 11 and f["cuanto"]["parrafo"] == 7


def test_texto_sin_evidencia_deja_filas_vacias():
    f = p1.extraer({"id": "X"}, "Un texto corto sin nada que extraer.\nOtro párrafo cualquiera más.")
    assert all(v is None for v in f.values())


def test_texto_de_xml():
    xml = "<documento><metadatos/><texto><p>Uno</p><p> </p><p>Dos <i>y</i> tres</p></texto></documento>"
    assert p1.texto_de_xml(xml) == "Uno\nDos y tres"
    assert p1.texto_de_xml("<documento/>") == ""


def test_cobertura_separa_los_sin_texto_suficiente(tmp_path):
    normas = [{"id": "A", "rango": "Real Decreto", "competencias": {}},
              {"id": "B", "rango": "Real Decreto", "competencias": {}},
              {"id": "C", "rango": "Ley", "competencias": {}}]
    textos = {"A": DECRETO, "B": "Texto corto sin nada importante que decir aquí.", "C": ""}
    res = p1.analizar(normas, textos.get, min_texto=len(DECRETO) - 1)
    assert [r["texto_suficiente"] for r in res.values()] == [True, False, False]
    cob = p1.cobertura(res, min_normas_rango=1)
    assert cob["sin_texto_suficiente"] == 2 and cob["con_texto_suficiente"] == 1
    assert cob["global"]["normas"] == 1 and cob["global"]["que"] == {"n": 1, "pct": 100.0}
    assert cob["global"]["las_cinco"]["pct"] == 100.0 and cob["citas_no_literales"] == 0
    assert list(cob["por_rango"]) == ["Real Decreto"]


def test_acuerdo_con_la_ficha():
    norma = {"id": "A", "rango": "Real Decreto", "competencias": {},
             "textos_oficiales": {"entrada_en_vigor": {"parrafo": 11}, "objeto": {"parrafo": 4}}}
    res = p1.analizar([norma], lambda _i: DECRETO, min_texto=10)
    assert res["A"]["acuerdo_numeracion"] == {"cuando": True, "que": False}


MAQUETA_HTML = """<h1>Maqueta</h1><a href="https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-1">x</a>
<h4>Capa 1 · Lo esencial</h4><dl class="esencial"><div class="fila"><dt>Qué</dt><dd>«este real decreto tiene por objeto regular» <span class="par">párrafo 3</span></dd></div>
<div class="fila"><dt>Cuánto (comercialización)</dt><dd>«es de 60,8099 cts.€/Kg» <span class="par">párrafo 8</span></dd></div></dl>"""


def test_maqueta_se_lee_del_html_y_se_compara(tmp_path):
    ruta = tmp_path / "maqueta.html"
    ruta.write_text(MAQUETA_HTML, encoding="utf-8")
    maq = p1.leer_maqueta(ruta)
    assert maq == {"BOE-A-2026-1": {"que": [("Qué", "este real decreto tiene por objeto regular", 3)],
                                    "cuanto": [("Cuánto (comercialización)", "es de 60,8099 cts.€/Kg", 8)]}}
    res = {"BOE-A-2026-1": {"filas": p1.extraer({"id": "x"}, DECRETO)}}
    comp = p1.comparar_con_maqueta(maq, res)["BOE-A-2026-1"]
    assert comp["que"]["mismo_parrafo"] and comp["que"]["contiene_cita_maqueta"] is False  # «Este» con mayúscula
    assert comp["cuanto"]["mismo_parrafo"] is False
    assert comp["plazo"]["maqueta"] == [] and p1.leer_maqueta(tmp_path / "no_existe.html") == {}


def test_ejecutar_de_principio_a_fin_solo_escribe_en_la_salida(tmp_path):
    normas, xmls, salida = tmp_path / "normas", tmp_path / "xml", tmp_path / "salida"
    normas.mkdir()
    xmls.mkdir()
    relleno = "".join(f"<p>Párrafo de relleno número {k} para llegar al mínimo de texto.</p>" for k in range(40))
    for i in range(1, 4):
        ident = f"BOE-A-2026-{i}"
        (normas / f"{ident}.json").write_text(json.dumps(
            {"id": ident, "rango": "Orden", "titulo": "t", "competencias": {}}), encoding="utf-8")
        cuerpo = "".join(f"<p>{p}</p>" for p in DECRETO.splitlines())
        (xmls / f"{ident}.xml").write_text(f"<documento><texto>{cuerpo}{relleno}</texto></documento>", encoding="utf-8")
    datos, base = p1.ejecutar(normas, xmls, salida, maqueta=tmp_path / "sin.html", fecha="2026-12-15")
    assert base == salida / "capa1_cobertura_2026-12-15"
    assert sorted(a.name for a in salida.iterdir()) == ["capa1_cobertura_2026-12-15.json", "capa1_cobertura_2026-12-15.md"]
    assert datos["cobertura"]["citas_no_literales"] == 0 and datos["cobertura"]["con_texto_suficiente"] == 3
    assert json.loads(base.with_suffix(".json").read_text(encoding="utf-8"))["cobertura"]["global"]["normas"] == 3
    assert "Cobertura" in base.with_suffix(".md").read_text(encoding="utf-8")
    assert len(datos["ejemplos"]) == 3


def test_a_quien_no_salta_un_parrafo_que_empieza_como_encabezado_pero_es_frase():
    lista = ["Artículo 2. Ámbito de aplicación.", "Primero. Será de aplicación a todas las personas empleadas."]
    a = p1.fila_a_quien(lista, 0, {})
    assert a and a["parrafo"] == 2


def test_a_quien_con_beneficiarios_sin_articulo():
    a = p1.fila_a_quien(["Primero. Beneficiarios.", "Podrán ser beneficiarias las entidades locales de la provincia."], 0, {})
    assert a and a["parrafo"] == 2 and a["cita"].startswith("Podrán ser beneficiarias")


def test_anexo_modelo_solo_por_titulo():
    cuantias = ["ANEXO I", "Cuantías de las ayudas", "Según el modelo de financiación vigente, la ayuda será de 5.000 euros.",
                "ANEXO II", "Modelo de solicitud", "Texto tipo.", "ANEXO III", "Cuantías finales", "Total 3.000 euros."]
    assert p1.parrafos_modelo(cuantias) == {3, 4, 5}
    assert p1.parrafos_modelo(["ANEXO", "Convenio marco de colaboración", "texto"]) == set()
    assert p1.parrafos_modelo(["ANEXO", "Convenio tipo de colaboración", "texto"]) == {0, 1, 2}


def test_arranque_articulado_art_con_punto_y_sin_articulos():
    assert p1.inicio_cuanto_plazo(["Preámbulo largo.", "Art. 1. Objeto."], 0) == 1
    assert p1.inicio_cuanto_plazo(["Texto sin articulado.", "Otro texto."], 0) == 0


def test_cita_recortada_no_empieza_por_siglas():
    p = "Empresa Pública Ejemplo, SA, a través del servicio de ayudas " + "con relleno de palabras " * 30 + "abonará 12,5 euros."
    cita, trunc = p1.cita_en(p, p.index("12,5"))
    assert trunc and not cita.startswith("SA,") and "12,5" in cita and cita in p
