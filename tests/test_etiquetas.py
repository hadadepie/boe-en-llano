"""Pruebas de las etiquetas «De un vistazo» (boe.etiquetas). Sin red.

Los casos «de la muestra» salen de exploracion_dinero/muestra_etiquetas.csv. OJO: esa muestra todavía NO
está revisada por la autora (sus columnas «correcto» y «nota» están vacías), así que estos casos fijan el
comportamiento actual de las reglas, no lo validan; hay que ajustarlos cuando llegue la revisión."""

import json

from boe import etiquetas, exportar


def norma(titulo, rango="Resolución", a_quien="general", materias=(), vigor=None):
    return {
        "id": "BOE-A-2026-1", "titulo": titulo, "rango": rango, "materias": list(materias),
        "competencias": {"a_quien": {"valor": a_quien, "motivo": f"prueba: {a_quien}"}},
        "textos_oficiales": {"entrada_en_vigor": {"parrafo": 1, "texto": vigor} if vigor else None},
    }


# ---------- Casos de la muestra ----------
def test_muestra_precios_del_tabaco():
    e = etiquetas.etiquetar(norma(
        "Resolución de 6 de febrero de 2026, de la Presidencia del Comisionado para el Mercado de Tabacos, "
        "por la que se publican los precios de venta al público", a_quien="sector"))
    assert e["acciones"] == ["precios"]
    assert e["dinero"] == "nada"
    assert (e["efecto"], e["duracion"], e["colectivos"], e["social"]) == ("sector", "sin_plazo", [], False)


def test_muestra_presupuesto_autonomico_es_temporal_y_sin_colectivo():
    # Antes salía «Salud» por las materias oficiales; ahora los colectivos son solo del título.
    e = etiquetas.etiquetar(norma(
        "Ley 12/2023, de 26 de diciembre, del Presupuesto de la Comunidad Autónoma de Andalucía para el año 2024.",
        rango="Ley", materias=["Sanidad", "Salud pública"]))
    assert e["acciones"] == []
    assert e["dinero"] == "presupuesto"
    assert e["duracion"] == "temporal"
    assert e["colectivos"] == []


def test_muestra_subvencion_directa_da_ayuda_sin_colectivo_no_es_social():
    e = etiquetas.etiquetar(norma(
        "Real Decreto 959/2024, de 24 de septiembre, por el que se regula la concesión directa de una "
        "subvención a la Confederación Empresarial Española", rango="Real Decreto", a_quien="ayuda"))
    assert e["acciones"] == ["ayudas", "crea"]
    assert e["dinero"] == "concede"
    assert e["efecto"] == "ayuda"
    assert e["social"] is False


def test_muestra_ayuda_de_emergencia():
    e = etiquetas.etiquetar(norma(
        "Ley 2/2025, de 2 de octubre, de ayuda excepcional de emergencia a explotaciones ovinas y de cereza "
        "especialmente afectadas por desastres naturales", rango="Ley", a_quien="ayuda"))
    assert e["acciones"] == ["emergencia"]
    assert e["dinero"] == "concede"
    assert e["duracion"] == "emergencia"


def test_muestra_por_rango():
    assert etiquetas.etiquetar(norma("Corrección de errores del Real Decreto 159/2024", rango="Corrección (errores o erratas)",
                                     a_quien="corrige"))["acciones"][0] == "corrige"
    assert etiquetas.etiquetar(norma("Acuerdo entre el Reino de España y la Corte Penal Internacional",
                                     rango="Acuerdo Internacional", a_quien="exterior"))["acciones"] == ["tratado"]
    for rango in ("Sentencia", "Providencia", "Auto"):
        assert etiquetas.etiquetar(norma("Recurso n.º 1-2025", rango=rango, a_quien="tribunal"))["acciones"] == ["judicial"]


def test_muestra_impuestos_modifica_y_deroga():
    e = etiquetas.etiquetar(norma("Real Decreto 1171/2023, por el que se modifican el Reglamento del Impuesto "
                                  "sobre el Valor Añadido", rango="Real Decreto"))
    assert e["acciones"] == ["modifica"]
    assert e["dinero"] == "recauda"
    assert etiquetas.etiquetar(norma("Orden SND/222/2026, por la que se deroga la Orden SND/354/2020"))["acciones"] == ["deroga"]


# ---------- Cambios pedidos ----------
def test_colectivos_solo_del_titulo():
    sin = etiquetas.etiquetar(norma("Orden por la que se regula un procedimiento", materias=["Vivienda", "Sanidad", "Empleo"]))
    assert sin["colectivos"] == []
    con = etiquetas.etiquetar(norma("Real Decreto por el que se regula el bono de alquiler joven para vivienda y personas mayores"))
    assert con["colectivos"] == ["mayores", "vivienda"]


def test_social_exige_colectivo_y_efecto_de_ayuda():
    titulo = "Real Decreto por el que se regula la concesión directa de ayudas para la vivienda"
    assert etiquetas.etiquetar(norma(titulo, a_quien="ayuda"))["social"] is True
    assert etiquetas.etiquetar(norma(titulo, a_quien="general"))["social"] is False
    assert etiquetas.etiquetar(norma("Real Decreto por el que se regula la concesión directa de una subvención",
                                     a_quien="ayuda"))["social"] is False


def test_sin_plazo_conocido_nunca_es_permanente():
    e = etiquetas.etiquetar(norma("Orden por la que se regula algo"))
    assert e["duracion"] == "sin_plazo"
    assert etiquetas.DURACIONES["sin_plazo"] == "Sin plazo conocido"
    assert "permanente" not in json.dumps(etiquetas.leyenda(), ensure_ascii=False).lower()
    assert "permanente" not in json.dumps(e, ensure_ascii=False).lower()


def test_duracion_temporal_por_la_entrada_en_vigor():
    e = etiquetas.etiquetar(norma("Orden por la que se regula algo", vigor="Estará vigente hasta el 31 de diciembre."))
    assert e["duracion"] == "temporal"


# ---------- Estructura ----------
def test_cada_eje_lleva_su_motivo_y_los_codigos_estan_en_la_leyenda():
    e = etiquetas.etiquetar(norma("Real Decreto por el que se regula la concesión directa de ayudas para la vivienda",
                                  rango="Real Decreto", a_quien="ayuda"))
    assert e["metodo"] == "reglas"
    assert set(e["motivos"]) == {"acciones", "dinero", "colectivos", "efecto", "duracion"}
    assert set(e["motivos"]["acciones"]) == set(e["acciones"]) and all(e["motivos"]["acciones"].values())
    assert set(e["motivos"]["colectivos"]) == set(e["colectivos"]) == {"vivienda"}
    assert e["motivos"]["dinero"] and e["motivos"]["duracion"] and e["motivos"]["efecto"] == "prueba: ayuda"
    ley = etiquetas.leyenda()
    assert set(e["acciones"]) <= set(ley["a"]) and e["dinero"] in ley["d"] and set(e["colectivos"]) <= set(ley["c"])
    assert e["efecto"] in ley["e"] and e["duracion"] in ley["u"]


def test_efecto_desconocido_o_ausente_es_sin_dato():
    n = norma("Orden por la que se regula algo")
    del n["competencias"]
    assert etiquetas.etiquetar(n)["efecto"] == "sin_dato"
    assert etiquetas.etiquetar(norma("Orden por la que se regula algo", a_quien="inventado"))["efecto"] == "sin_dato"


def test_compactas_sin_motivos_y_con_social_solo_si_lo_es():
    e = etiquetas.etiquetar(norma("Real Decreto por el que se regula la concesión directa de ayudas para la vivienda",
                                  a_quien="ayuda"))
    c = etiquetas.compactas(e)
    assert set(c) == {"a", "d", "c", "e", "u", "s"} and c["s"] == 1
    assert "s" not in etiquetas.compactas(etiquetas.etiquetar(norma("Orden por la que se regula algo")))
    assert etiquetas.compactas(None) is None


def test_etiquetar_carpeta_escribe_el_campo(tmp_path):
    (tmp_path / "BOE-A-2026-1.json").write_text(json.dumps(norma("Orden por la que se regula algo")), encoding="utf-8")
    etiquetas.etiquetar_carpeta(tmp_path)
    guardada = json.loads((tmp_path / "BOE-A-2026-1.json").read_text(encoding="utf-8"))
    assert guardada["etiquetas"]["acciones"] == ["crea"] and guardada["etiquetas"]["metodo"] == "reglas"


def test_exportar_lleva_codigos_en_la_semana_y_motivos_en_el_detalle():
    n = norma("Orden por la que se regula algo")
    n.update(fecha_publicacion="2026-11-20", etiquetas=etiquetas.etiquetar(n))
    web = exportar.norma_para_web(n)
    assert web["etiquetas"] == etiquetas.compactas(n["etiquetas"])
    assert "etiquetas_motivos" not in exportar.norma_ligera(web)
    assert exportar.norma_detalle(web)["etiquetas_motivos"] == n["etiquetas"]["motivos"]


# ---------- Afinado de reglas sospechosas ----------
def _e(titulo, rango="Orden", a_quien="general"):
    return etiquetas.etiquetar(norma(titulo, rango=rango, a_quien=a_quien))


def test_cese_de_efectos_o_de_actividad_no_es_nombrar_personas():
    assert "nombra" not in _e("Orden INT/409/2025, por la que se declara el cese de los efectos de la Orden INT/399/2025")["acciones"]
    assert "nombra" not in _e("Orden PJC/51/2024, por la que se desarrollan las normas de protección por cese de actividad")["acciones"]
    assert "nombra" in _e("Real Decreto 1/2025, por el que se dispone el cese de la Directora General de Algo")["acciones"]


def test_cooperativas_de_credito_no_es_presupuesto():
    assert _e("Real Decreto 1/2025, por el que se regula el régimen de las cooperativas de crédito")["dinero"] == "nada"
    assert _e("Ley 1/2025, de créditos presupuestarios para el año 2025")["dinero"] == "presupuesto"


def test_credito_extraordinario_es_presupuesto_no_ayuda():
    for t in ("Real Decreto-ley 1/2025, por el que se concede un crédito extraordinario",
              "Ley 1/2025, de suplemento de crédito en el presupuesto"):
        e = _e(t, a_quien="sector")
        assert "ayudas" not in e["acciones"]
        assert e["dinero"] == "presupuesto"


def test_recauda_no_por_precios_antes_de_impuestos_ni_retributivo_ni_exenciones_tecnicas():
    assert _e("Resolución por la que se publican los nuevos precios de venta, antes de impuestos, de los gases licuados")["dinero"] == "nada"
    assert _e("Real Decreto 775/2023, por el que se actualiza el régimen retributivo de las carreras judicial y fiscal")["dinero"] == "nada"
    assert _e("Orden PJC/802/2024, por la que se modifica, en lo que respecta a exenciones relativas al uso de cadmio")["dinero"] == "nada"
    assert _e("Ley 2/2024, de bonificación del impuesto sobre sucesiones y donaciones")["dinero"] == "recauda"
    assert _e("Resolución por la que se establece el pago telemático de la tasa por reserva del dominio público")["dinero"] == "recauda"


def test_providencia_del_tc_no_modifica_otra_norma():
    t = "Recurso de inconstitucionalidad n.º 1-2025, contra la Ley 17/2023, por la que se modifica la Ley 3/2007"
    assert "modifica" not in _e(t, rango="Providencia")["acciones"]
    assert "modifica" in _e("Ley 5/2025, por la que se modifica la Ley 3/2007", rango="Ley")["acciones"]


# ---------- Revisión: falsos positivos ----------
def test_organismo_emisor_no_da_colectivo_ni_social():
    e = etiquetas.etiquetar(norma("Resolución de 1 de marzo de 2026, de la Universidad de Cádiz, por la que se nombra "
                                  "Catedrático de Universidad", a_quien="ayuda"))
    assert "educacion" not in e["colectivos"] and e["social"] is False
    e = etiquetas.etiquetar(norma("Convenio con la Tesorería General de la Seguridad Social", a_quien="ayuda"))
    assert e["colectivos"] == [] and e["social"] is False
    e = etiquetas.etiquetar(norma("Resolución de 2 de enero de 2026, de la Dirección General de Familia de productos, "
                                  "por la que se aprueba un modelo"))
    assert "familias" not in e["colectivos"]
    assert etiquetas.etiquetar(norma("Orden por la que se regula la ayuda a las familias numerosas",
                                     a_quien="ayuda"))["social"] is True


def test_pension_de_orfandad_no_es_mayores():
    e = etiquetas.etiquetar(norma("Orden por la que se regula la pensión de orfandad"))
    assert "mayores" not in e["colectivos"]


def test_ayuda_sin_palabras_de_dinero_no_concede():
    e = etiquetas.etiquetar(norma("Real Decreto por el que se regula el reconocimiento de derechos de los extranjeros",
                                  a_quien="ayuda"))
    assert e["dinero"] == "nada"


def test_textos_neutros_en_la_leyenda():
    ley = etiquetas.leyenda()
    assert ley["d"]["recauda"] == "Trata de impuestos o tasas"
    assert ley["a"]["emergencia"] == "Menciona una emergencia"
    assert ley["u"]["emergencia"] == "Menciona una emergencia"


def test_prevencion_de_incendios_no_es_emergencia():
    e = etiquetas.etiquetar(norma("Orden por la que se aprueba el plan de prevención de incendios forestales"))
    assert "emergencia" not in e["acciones"] and e["duracion"] == "sin_plazo"


def test_temporal_acotado():
    assert etiquetas.etiquetar(norma("Resolución por la que se publica la Liquidación del ejercicio 2023"))["duracion"] == "sin_plazo"
    for t in ("Orden por la que se aprueban los presupuestos del ejercicio 2026", "Orden vigente hasta el 5 de mayo",
              "Orden por la que se regula algo durante el año 2026"):
        assert etiquetas.etiquetar(norma(t))["duracion"] == "temporal", t


def test_se_aprueban_medidas_no_es_aprobar_un_plan():
    """«se aprueban medidas urgentes» no es «Aprueba un plan, convenio o modelo» (RDL 6/2023)."""
    e = etiquetas.etiquetar(norma("Real Decreto-ley por el que se aprueban medidas urgentes en materia de justicia"))
    assert "aprueba" not in e.get("a", [])
