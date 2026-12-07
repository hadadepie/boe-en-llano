import json

from boe.encargos import RAIZ, _desde, candidatas_de_texto, clave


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


def test_gobierno_aprobara_plan_con_desde_recortado():
    c = _frases("Disposición final primera. Plan.\nEl Gobierno aprobará en el plazo máximo de dos meses desde la entrada "
                "en vigor de la presente ley un plan de atención urgente a las personas afectadas.", "plazo")
    assert len(c) == 1
    assert c[0]["desde_tipo"] == "entrada_en_vigor"
    assert c[0]["desde_texto"] == "la entrada en vigor de la presente ley"


def test_interesados_con_sede_del_ministerio_no_sale():
    assert not _frases("Los interesados presentarán la solicitud en el plazo de 5 días hábiles desde la publicación, "
                       "a través de la sede electrónica del Ministerio de Industria y Turismo.")


def test_comunidad_autonoma_no_sale():
    assert not _frases("La comunidad autónoma beneficiaria deberá presentar en la Sede Electrónica del Ministerio de "
                       "Transportes, en el plazo de un mes, la justificación de los fondos.")
    assert not _frases("Las comunidades autónomas remitirán al Ministerio de Hacienda en el plazo de un mes la información.")


def test_condicional():
    c = _frases("Si son rechazados, el Gobierno, en el plazo máximo de un mes, remitirá un nuevo acuerdo que se "
                "someterá al mismo procedimiento.", "plazo")
    assert len(c) == 1 and c[0]["condicional"] is True
    assert _frases("El Gobierno remitirá en el plazo de un mes un informe.")[0]["condicional"] is False


def test_pasiva_con_agente_responsable():
    c = _frases("Deberá publicarse en el plazo de un mes la orden de la persona titular del Ministerio de Hacienda.")
    assert len(c) == 1


def test_texto_modificado_con_norma():
    texto = ("Artículo 2. Modificación.\n"
             "Se modifica el artículo 5 de la Ley 39/2015, de 1 de octubre, del Procedimiento Administrativo Común, "
             "que queda redactado como sigue:\n"
             "“Artículo 5. Plazos.\n"
             "El Gobierno aprobará en el plazo de seis meses el reglamento.”\n"
             "El Gobierno aprobará en el plazo de tres meses otro reglamento.")
    c = _frases(texto, "plazo")
    assert [x["en_texto_modificado"] for x in c] == [True, False]
    assert c[0]["norma_modificada"].startswith("Ley 39/2015, de 1 de octubre")
    assert c[1]["norma_modificada"] is None


def test_habilitacion_generica_y_concreta():
    g = _frases("Se habilita al Gobierno para aprobar cuantas disposiciones sean necesarias para el desarrollo, "
                "aplicación y ejecución de lo establecido en este real decreto-ley.")
    assert g[0]["alcance"] == "generica"
    k = _frases("Se habilita al Gobierno para dictar el reglamento de los registros.")
    assert k[0]["alcance"] == "concreta"


def test_clave_estable_y_corta():
    k = clave("BOE-A-2024-1", None, "El  Gobierno aprobará.")
    assert len(k) == 10 and k == clave("BOE-A-2024-1", None, "el gobierno aprobará.") and k != clave("BOE-A-2024-2", None, "x")


def test_pasiva_con_instrumento_estatal():
    c = _frases("En el plazo de 3 meses desde la entrada en vigor de este real decreto-ley se actualizarán, mediante "
                "orden ministerial y previo acuerdo de la Comisión Delegada del Gobierno, las cuantías.", "plazo")
    assert len(c) == 1


def test_acuerdo_consejo_ministros_deberá_adoptarse():
    c = _frases("El acuerdo de Consejo de Ministros a que se refiere este apartado deberá adoptarse en el plazo "
                "máximo de un año desde la entrada en vigor de esta ley.", "plazo")
    assert len(c) == 1


def test_direccion_general_sujeto_y_agencia_no():
    assert len(_frases("La Dirección General de Ordenación Pesquera y Acuicultura publicará en la sede electrónica "
                       "asociada del Ministerio de Agricultura, en el plazo máximo de dos meses, la relación.")) == 1
    assert not _frases("La Agencia Estatal de Seguridad Ferroviaria remitirá a la Dirección General de Transporte "
                       "por Carretera del Ministerio de Transportes, en el plazo de veinte días, la liquidación.")


def test_acuerdo_consejo_ministros_con_nombre_de_ministerio():
    assert len(_frases("En el plazo máximo de un mes desde la entrada en vigor de este real decreto-ley, mediante "
                       "Acuerdo del Consejo de Ministros, a propuesta de la persona titular del Ministerio de "
                       "Economía, Comercio y Empresa, se establecerán las condiciones.")) == 1


def test_clave_distinta_por_lugar():
    f = "El Gobierno aprobará en el plazo de un mes el reglamento."
    assert clave("BOE-A-2024-1", "Artículo 8", f) != clave("BOE-A-2024-1", "Artículo 17", f)
    assert clave("BOE-A-2024-1", "Artículo 8", f) == clave("BOE-A-2024-1", "Artículo 8", f)


def test_gobierno_autonomico_no_es_encargo_estatal():
    assert not _frases("El Gobierno de la Comunidad Autónoma de Aragón aprobará en el plazo de seis meses el plan.")
    assert not _frases("El Consejo de Gobierno aprobará en el plazo de seis meses el plan.")


def test_desde_sin_desde_devuelve_none():
    assert _desde("El Gobierno aprobará en el plazo de seis meses el plan.", 0) == (None, None)


def test_norma_modificada_se_mantiene_en_cita_larga():
    relleno = "\n".join("Texto del apartado." for _ in range(8))
    texto = ("Se modifica el artículo 5 de la Ley 39/2015, de 1 de octubre, del Procedimiento Administrativo Común, "
             "que queda redactado como sigue:\n“Artículo 5. Plazos.\n" + relleno + "\n"
             "El Gobierno aprobará en el plazo de seis meses el reglamento.”")
    c = _frases(texto, "plazo")
    assert c[0]["en_texto_modificado"] and c[0]["norma_modificada"].startswith("Ley 39/2015")


def test_revisados_coinciden_con_candidatos():
    cand = json.loads((RAIZ / "datos" / "encargos_candidatos.json").read_text(encoding="utf-8"))
    rev = json.loads((RAIZ / "datos" / "encargos_revisados.json").read_text(encoding="utf-8"))["revision"]
    kc, kr = [c["clave"] for c in cand], [r["clave"] for r in rev]
    assert len(kc) == len(set(kc)) and len(kr) == len(set(kr))
    assert set(kc) == set(kr)
    assert all(isinstance(r["revisada"], bool) for r in rev)
