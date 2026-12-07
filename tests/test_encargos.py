import json

from boe.encargos import RAIZ, _TRAS_VIGOR, _desde, candidatas_de_texto, clave, sumar_plazo, vencimiento


def _frases(texto, tipo=None):
    return [c for c in candidatas_de_texto(texto) if tipo in (None, c["tipo"])]


_INTRO = "El Gobierno, en el plazo de seis meses, adoptará las siguientes medidas:"


def test_frase_en_dos_puntos_lleva_sus_apartados():
    texto = f"Artículo 1. Medidas.\n{_INTRO}\na) Un plan.\nb) Un registro.\nArtículo 2. Otra cosa.\nc) Ajena."
    (c,) = _frases(texto, "plazo")
    assert c["apartados"] == ["a) Un plan.", "b) Un registro."]
    (sin_lista,) = _frases(f"Artículo 1. Medidas.\n{_INTRO}", "plazo")
    assert c["frase"] == sin_lista["frase"] == _INTRO and "apartados" not in sin_lista
    assert clave("X", c["lugar"], c["frase"]) == clave("X", sin_lista["lugar"], sin_lista["frase"])


def _apartados_de(cuerpo, intro=_INTRO):
    return _frases(f"Artículo 1. Medidas.\n{intro}\n{cuerpo}", "plazo")[0]["apartados"]


def test_apartados_no_se_comen_el_siguiente_apartado_del_articulo():
    assert _apartados_de("a) Un plan.\nb) Un registro.\n3. Otro apartado.", f"2. {_INTRO}") == ["a) Un plan.", "b) Un registro."]
    # Lista numerada dentro de un apartado numerado: el «2.» es ambiguo y no se copia.
    assert _apartados_de("1. Un plan.\n2. Otro apartado.", f"1. {_INTRO}") == ["1. Un plan.", "(sigue en el texto oficial)"]


def test_apartados_con_sublista_y_lista_recortada():
    cuerpo = "a) Un plan.\nb) Estas propuestas:\n– Una.\n– Dos.\nEstas propuestas incluirán más."
    assert _apartados_de(cuerpo) == ["a) Un plan.", "b) Estas propuestas:", "– Una.", "– Dos.",
                                     "Estas propuestas incluirán más."]
    # Párrafo suelto que no remite a la sublista (o que remite a otra cosa): no se copia y se marca el corte.
    for suelto in ("Los derechos serán financiados.", "Estas cuantías se actualizarán."):
        cortada = cuerpo.replace("Estas propuestas incluirán más.", suelto)
        assert _apartados_de(cortada) == ["a) Un plan.", "b) Estas propuestas:", "– Una.", "– Dos.",
                                          "(sigue en el texto oficial)"]
    # Tras rematar la sublista, la lista principal puede seguir; el párrafo general de detrás no entra.
    assert _apartados_de(cuerpo + "\nc) Otro.\nLos derechos serán financiados.")[-2:] == [
        "Estas propuestas incluirán más.", "c) Otro."]
    assert _apartados_de("a) Un plan.\nPárrafo intercalado.\nb) Otro.") == ["a) Un plan.", "(sigue en el texto oficial)"]
    assert _apartados_de(f"a) {'x' * 3000}.\nb) {'y' * 3000}.")[1:] == ["(sigue en el texto oficial)"]


def test_apartados_paran_en_un_encabezado_largo():
    largo = "Disposición final séptima. " + "Modificación de otra norma " * 12
    assert _apartados_de(f"a) Un plan.\nAsimismo, algo más.\n{largo}\nb) Ajena.") == ["a) Un plan."]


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
    assert set(kr) <= set(kc)  # sin revisados huérfanos
    assert set(kc) == set(kr)
    assert all(isinstance(r["revisada"], bool) for r in rev)


def test_preambulo_no_genera_candidatas():
    texto = ("Preámbulo del texto.\nEn el plazo de seis meses, el Gobierno aprobará un plan, según el preámbulo.\n"
             "Artículo 1. Objeto.\nEl Gobierno aprobará en el plazo de un mes el reglamento.")
    c = _frases(texto, "plazo")
    assert len(c) == 1 and c[0]["lugar"] == "Artículo 1"


def test_texto_citado_con_articulo_no_es_preambulo():
    texto = ("Artículo único. Modificación.\nSe modifica la Ley 39/2015, de 1 de octubre, que queda redactada como sigue:\n"
             "“Artículo 5. Plazos.\nEl Gobierno aprobará en el plazo de seis meses el reglamento.”")
    assert len(_frases(texto, "plazo")) == 1


def test_transcurridos_tres_anos_desde_la_aprobacion():
    texto = ("Artículo 1. Objeto.\nDisposición adicional decimosexta. Informe.\n"
             "Transcurridos tres años desde la aprobación del presente real decreto-ley, el Gobierno deberá presentar "
             "un informe en el Congreso de los Diputados.")
    c = _frases(texto, "plazo")
    assert len(c) == 1 and c[0]["plazo_texto"].lower() == "tres años"
    assert c[0]["desde_texto"] == "la aprobación del presente real decreto-ley"


NORMA = {"fecha_publicacion": "2025-12-04", "fecha_disposicion": "2025-12-03", "textos_oficiales": {
    "entrada_en_vigor": {"texto": "La presente ley entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado»."}}}


def _plazo(plazo, desde):
    return {"plazo_texto": plazo, "desde_texto": desde}


def test_vence_dos_meses_desde_entrada_en_vigor_ley_9_2025():
    v = vencimiento(_plazo("dos meses", "la entrada en vigor de la presente ley"), NORMA)
    assert (v["inicio"], v["vence"], v["vence_motivo"]) == ("2025-12-05", "2026-02-05", None)


def test_vence_tres_meses_desde_aprobacion():
    v = vencimiento(_plazo("tres meses", "la aprobación de la presente ley"), NORMA)
    assert (v["inicio"], v["vence"]) == ("2025-12-03", "2026-03-03")


def test_vence_desde_publicacion_y_dia_siguiente():
    assert vencimiento(_plazo("seis meses", "la publicación en el «Boletín Oficial del Estado»"), NORMA)["vence"] == "2026-06-04"
    v = vencimiento(_plazo("un mes", "el día siguiente al de la publicación de este real decreto-ley"), NORMA)
    assert v["inicio"] == "2025-12-05" and v["vence"] == "2026-01-05"


def test_fin_de_mes_y_anos_bisiestos():
    assert sumar_plazo("2026-01-31", "un mes") == ("2026-02-28", None)
    assert sumar_plazo("2024-01-31", "un mes") == ("2024-02-29", None)
    assert sumar_plazo("2024-02-29", "un año") == ("2025-02-28", None)
    assert sumar_plazo("2025-11-15", "tres meses") == ("2026-02-15", None)
    assert sumar_plazo("2025-01-01", "treinta días naturales") == ("2025-01-31", None)
    assert sumar_plazo("2025-01-01", "cuarenta y cinco días naturales") == ("2025-02-15", None)


def test_dias_habiles_sin_desde_u_otro_hecho_no_vencen():
    v = vencimiento(_plazo("cinco días hábiles", "la publicación en el «Boletín Oficial del Estado»"), NORMA)
    assert v["vence"] is None and v["vence_motivo"] == "plazo en días hábiles"
    assert vencimiento(_plazo("seis meses", None), NORMA)["vence_motivo"] == "el plazo no dice desde cuándo cuenta"
    v = vencimiento(_plazo("seis meses", "el fin del periodo elegible"), NORMA)
    assert v["vence"] is None and v["vence_motivo"].startswith("cuenta desde otro hecho")


def test_entrada_en_vigor_con_salvedades_no_se_puede_fechar():
    n = dict(NORMA, textos_oficiales={"entrada_en_vigor": {
        "texto": "1. Entra en vigor el día siguiente al de su publicación.\n2. El libro primero entra el 1 de enero de 2025."}})
    v = vencimiento(_plazo("seis meses", "la entrada en vigor de esta ley"), n)
    assert v["vence"] is None and v["vence_motivo"] == "la entrada en vigor tiene varias fechas"


def test_respaldo_fecha_vigencia_del_boe():
    n = dict(NORMA, fecha_vigencia="2025-12-10", textos_oficiales={"entrada_en_vigor": {
        "texto": "Esta ley entrará en vigor a los seis días de su publicación."}})
    v = vencimiento(_plazo("seis meses", "la entrada en vigor de esta ley"), n)
    assert (v["inicio"], v["inicio_fuente"], v["vence"], v["vence_aprox"]) == ("2025-12-10", "fecha_vigencia_boe", "2026-06-10", True)
    assert v["inicio_regla"] == "entrada en vigor según el BOE (fecha de vigencia)"
    # con «de esta disposición» no se aplica el respaldo
    assert vencimiento(_plazo("seis meses", "la entrada en vigor de esta disposición"), n)["vence"] is None
    assert vencimiento(_plazo("seis meses", "la entrada en vigor de la presente ley"), NORMA)["inicio_fuente"] == "frase"


def test_a_partir_de_guarda_desde_fecha_y_no_vence():
    c = _frases("Artículo 1. X.\nTranscurridos tres años desde la aprobación del presente real decreto-ley, el Gobierno "
                "deberá presentar un informe.", "plazo")[0]
    assert c["sentido"] == "a_partir_de"
    v = vencimiento(c, NORMA)
    assert (v["desde_fecha"], v["vence"], v["vence_motivo"], v["vence_aprox"]) == ("2028-12-03", None, "a partir de", True)
    m = _frases("Artículo 1. X.\nEl Gobierno aprobará en el plazo de seis meses el reglamento.", "plazo")[0]
    assert m["sentido"] == "maximo"


def test_en_texto_modificado_cuenta_desde_la_norma_modificada():
    c = dict(_plazo("un año", "la entrada en vigor de esta ley"), en_texto_modificado=True)
    v = vencimiento(c, NORMA)
    assert v["vence"] is None and v["vence_motivo"] == "cuenta desde la norma modificada"


def test_frase_escalonada_no_usa_respaldo():
    n = dict(NORMA, fecha_vigencia="2025-12-10", textos_oficiales={"entrada_en_vigor": {
        "texto": "La ley entra en vigor el día siguiente al de su publicación, salvo el título II, que lo hará a los seis meses."}})
    v = vencimiento(_plazo("seis meses", "la entrada en vigor de esta ley"), n)
    assert v["vence"] is None and v["vence_motivo"] == "la entrada en vigor tiene varias fechas"


def test_frase_no_entendida_mantiene_respaldo():
    n = dict(NORMA, fecha_vigencia="2025-12-24", textos_oficiales={"entrada_en_vigor": {
        "texto": "Esta ley entrará en vigor a los veinte días de su publicación en el «Boletín Oficial del Estado»."}})
    assert vencimiento(_plazo("seis meses", "la entrada en vigor de esta ley"), n)["inicio_fuente"] == "fecha_vigencia_boe"


def test_semanas_cruce_de_ano_y_cantidad_ilegible():
    assert sumar_plazo("2025-01-01", "dos semanas") == ("2025-01-15", None)
    assert sumar_plazo("2025-11-30", "tres meses") == ("2026-02-28", None)
    assert sumar_plazo("2025-01-01", "ciento veinte días naturales") == ("2025-05-01", None)
    assert sumar_plazo("2025-01-01", "cuatrocientos días naturales")[0] is None


def test_desde_no_arrastra_el_objeto_del_encargo():
    frase = "aprobará en un plazo máximo de un año desde su entrada en vigor el calendario de implantación de esta ley."
    assert _desde(frase, frase.index("un año") + 6) == ("su entrada en vigor", "entrada_en_vigor")


def test_desde_con_fecha_tras_entrada_en_vigor_no_se_recorta():
    frase = "aprobará en un plazo máximo de un año desde su entrada en vigor el 1 de enero de 2026."
    assert not _TRAS_VIGOR.match("su entrada en vigor el 1 de enero de 2026")
    assert _desde(frase, frase.index("un año") + 6) == ("su entrada en vigor el 1 de enero de 2026", "entrada_en_vigor")


def test_lugar_con_titulo_de_mas_de_200_caracteres():
    titulo = "Disposición adicional cuarta. " + "Actualizaciones normativas específicas " * 6
    texto = f"Disposición adicional tercera. Empleo.\nAlgo.\n{titulo.strip()}.\n{_INTRO}"
    assert len(titulo) > 200
    assert _frases(texto, "plazo")[0]["lugar"] == "Disposición adicional cuarta"


def test_lugar_con_ordinal_compuesto_o_sin_ordinal():
    for encabezado in ("Disposición adicional trigésima octava", "Disposición final décima tercera",
                       "Disposición adicional trigésima primera bis", "Disposición transitoria"):
        texto = f"Disposición adicional trigésima. Otra.\nAlgo.\n{encabezado}. Plan.\n{_INTRO}"
        assert _frases(texto, "plazo")[0]["lugar"] == encabezado
