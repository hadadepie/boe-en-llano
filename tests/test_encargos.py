from boe.encargos import candidatas_de_texto


def _frases(texto, tipo=None):
    return [c for c in candidatas_de_texto(texto) if tipo in (None, c["tipo"])]


def test_remitira_a_las_cortes_en_un_ano():
    texto = ("Disposición final tercera. Proyecto de ley.\n"
             "En el plazo de un año desde la entrada en vigor de esta ley, el Gobierno remitirá a las Cortes, "
             "en el plazo de un año, un proyecto de ley de reforma del sistema.")
    c = _frases(texto, "plazo")
    assert len(c) == 1
    assert c[0]["lugar"] == "Disposición final tercera"
    assert c[0]["plazo_texto"].lower() == "un año"


def test_regulara_en_seis_meses_con_desde():
    texto = ("Artículo 12. Proveedores.\n"
             "El Gobierno, a propuesta del Ministerio de Vivienda, regulará en el plazo de seis meses, a partir "
             "de la entrada en vigor de esta ley, la definición y certificación de los proveedores sociales de vivienda.")
    c = _frases(texto, "plazo")
    assert len(c) == 1
    assert c[0]["lugar"] == "Artículo 12"
    assert c[0]["plazo_texto"] == "seis meses"
    assert c[0]["desde_texto"] == "la entrada en vigor de esta ley"


def test_sin_responsable_gobierno_no_sale():
    assert not _frases("Contra la resolución cabrá recurso, que podrán interponer en el plazo de dos días.")
    assert not _frases("Los interesados presentarán en el plazo de un mes una solicitud ante el órgano competente.")


def test_habilitacion_sin_plazo():
    c = _frases("Disposición final cuarta. Desarrollo.\nSe habilita al Gobierno para dictar cuantas disposiciones "
                "sean necesarias para el desarrollo de esta ley.")
    assert len(c) == 1 and c[0]["tipo"] == "habilitacion" and c[0]["plazo_texto"] is None


def test_habilitacion_persona_titular_del_ministerio():
    c = _frases("Se autoriza a la persona titular del Ministerio de Hacienda para dictar las normas precisas.")
    assert [x["tipo"] for x in c] == ["habilitacion"]
