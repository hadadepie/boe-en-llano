from boe import competencias


def _norma(**campos):
    base = {"rango": "Real Decreto", "titulo": "", "epigrafe": "", "origen_legislativo": "Estatal",
            "ambito": "Estatal", "textos_oficiales": {}}
    base.update(campos)
    return base


def _con_competencia(texto, parrafo=1, **campos):
    return _norma(textos_oficiales={"competencia": {"parrafo": parrafo, "texto": texto}}, **campos)


# ---------- ¿A quién obliga? ----------

def test_a_quien_por_rango_y_titulo():
    casos = [
        (_norma(rango="Ley Orgánica"), "general"),
        (_norma(rango="Decreto-ley", origen_legislativo="Autonómico"), "general"),
        (_norma(rango="Orden"), "general"),
        (_norma(rango="Corrección (errores o erratas)"), "corrige"),
        (_norma(rango="Acuerdo Internacional"), "exterior"),
        (_norma(rango="Nota Diplomática"), "informa"),
        (_norma(rango="Resolución", epigrafe="Tratados internacionales",
                titulo="Entrada en vigor del Acuerdo entre España y Honduras sobre transporte aéreo"), "informa"),
        (_norma(rango="Resolución", titulo="Resolución de 16 de octubre de 2026, del Congreso de los Diputados, por la que "
                                           "se ordena la publicación del Acuerdo de convalidación del Real Decreto-ley 25/2026"),
         "informa"),
        (_norma(rango="Resolución", epigrafe="Tabaco. Precios"), "sector"),
        (_norma(rango="Circular"), "sector"),
        (_norma(titulo="Real Decreto 410/2024, por el que se desarrolla la estructura orgánica básica del Ministerio de "
                       "Economía, Comercio y Empresa."), "administraciones"),
        (_norma(rango="Orden", titulo="Orden DCA/1495/2024, por la que se crea y regula la Comisión Ministerial de "
                                      "Administración Digital"), "administraciones"),
        (_norma(rango="Reglamento", titulo="Reforma del Reglamento del Congreso."), "administraciones"),
        (_norma(rango="Decreto-ley", creditos={"tipo": "suplemento"}), "administraciones"),
        (_norma(epigrafe="Subvenciones", titulo="Real Decreto 849/2025, por el que se regula la concesión directa de "
                                                "una subvención a la Comunidad Autónoma de la Región de Murcia"), "ayuda"),
        (_norma(titulo="Real Decreto 962/2025, por el que se concede el Collar de la Insigne Orden del Toisón de Oro "
                       "a don Miguel Herrero"), "caso_concreto"),
        (_norma(rango="Providencia", tribunal={"decision": "Admite a trámite"}), "tribunal"),
        (_norma(rango="Resolución", titulo="Resolución por la que se fija el poder calorífico"), "sin_dato"),
        (_norma(rango="Instrucción"), "sin_dato"),
    ]
    for norma, esperado in casos:
        assert competencias.a_quien_obliga(norma)["valor"] == esperado, norma


def test_crear_una_condecoracion_no_es_un_caso_concreto():
    norma = _norma(epigrafe="Condecoraciones", titulo="Real Decreto 103/2025, por el que se crea la Orden del Mérito "
                                                      "a la Seguridad del Ministerio del Interior.")
    assert competencias.a_quien_obliga(norma)["valor"] != "caso_concreto"


def test_ambito_de_aplicacion_literal():
    texto = ("Artículo 1. Objeto.\nEste real decreto tiene por objeto regular el uso de drones.\n"
             "Artículo 2. Ámbito de aplicación.\n"
             "1. Este real decreto es aplicable en territorio y espacio aéreo de soberanía española a:\n"
             "a) Los UAS civiles.\nb) Los operadores.\nArtículo 3. Definiciones.")
    ambito = competencias.ambito_de_aplicacion(texto)
    assert ambito["parrafo"] == 4
    assert ambito["texto"].startswith("1. Este real decreto es aplicable") and "b) Los operadores." in ambito["texto"]
    # Un índice («Artículo 2. Ámbito de aplicación.» seguido de otro encabezado) no es la cláusula.
    assert competencias.ambito_de_aplicacion("Artículo 2. Ámbito de aplicación.\nArtículo 3. Definiciones y otras "
                                             "cuestiones de este real decreto.") is None
    assert competencias.ambito_de_aplicacion("Sin cláusula") is None


# ---------- ¿Quién la aplica? ----------

def test_norma_autonomica_la_aplica_la_comunidad():
    norma = _norma(rango="Ley", origen_legislativo="Autonómico", ambito="Cataluña")
    resultado = competencias.quien_la_aplica(norma)
    assert resultado["valor"] == "comunidad" and "Cataluña" in resultado["motivo"]


def test_quien_aplica_por_reglas_del_149():
    exclusiva = _con_competencia("Este real decreto se dicta al amparo del artículo 149.1.2.ª de la Constitución, que "
                                 "atribuye al Estado la competencia exclusiva en materia de extranjería.")
    assert competencias.quien_la_aplica(exclusiva) == {
        "valor": "estado", "reglas": ["149.1.2.ª"],
        "motivo": "según su título competencial: 149.1.2.ª (nacionalidad, inmigración, extranjería y asilo): del Estado"}
    compartida = _con_competencia("Esta orden se dicta al amparo del artículo 149.1.7.ª y 23.ª de la Constitución.")
    assert competencias.quien_la_aplica(compartida)["valor"] == "compartida"


def test_mezclas_y_reglas_con_matices_dependen():
    # Decisión 3: reglas de reparto distinto no se resumen en una casilla; se muestran las dos partes.
    mixta = competencias.quien_la_aplica(_con_competencia(
        "Este real decreto se dicta al amparo de lo dispuesto en el artículo 149.1.2.ª y 7.ª de la Constitución."))
    assert mixta["valor"] == "depende"
    assert "149.1.2.ª" in mixta["motivo"] and "del Estado" in mixta["motivo"] and "compartida" in mixta["motivo"]
    assert competencias.AVISO_DEPENDE in mixta["motivo"]
    # Apartado 4 y decisión 2: una regla marcada como interpretación (aquí la 13.ª) va a «depende», con su matiz.
    sola = competencias.quien_la_aplica(_con_competencia("Se dicta al amparo del artículo 149.1.13.ª de la Constitución."))
    assert sola["valor"] == "depende" and "ayudas que gestiona él mismo" in sola["motivo"]
    assert competencias.AVISO_DEPENDE in sola["motivo"]
    # Dos reglas «depende» (rama de reglas con matiz, no de mezcla) y «depende» con «estado» (mezcla).
    dos = competencias.quien_la_aplica(_con_competencia("Se dicta al amparo del artículo 149.1.13.ª y 16.ª de la Constitución."))
    assert dos["valor"] == "depende" and "reparto distinto" not in dos["motivo"]
    con_estado = competencias.quien_la_aplica(_con_competencia("Se dicta al amparo del artículo 149.1.13.ª y 14.ª."))
    assert con_estado["valor"] == "depende" and "reparto distinto" in con_estado["motivo"]


def test_caracter_basico_en_el_apartado_siguiente():
    texto = ("Disposición final primera. Título competencial.\n"
             "1. Este real decreto se dicta al amparo del artículo 149.1.21.ª de la Constitución.\n"
             "2. Los artículos 3 y 4 tienen carácter básico.\n"
             "Disposición final segunda. Entrada en vigor.\nEste real decreto entrará en vigor mañana.")
    norma = _con_competencia("1. Este real decreto se dicta al amparo del artículo 149.1.21.ª de la Constitución.",
                             parrafo=2)
    assert competencias.quien_la_aplica(norma)["valor"] == "depende"  # sin el texto, solo el primer apartado (21.ª)
    con_texto = competencias.quien_la_aplica(norma, texto)
    assert con_texto["valor"] == "compartida" and con_texto["reglas"] == ["149.1.21.ª"]


def test_no_tiene_caracter_basico_no_cuenta():
    assert not competencias.caracter_basico("Dicha regulación prevista en el artículo 4 no tiene carácter de normativa básica.")
    assert competencias.caracter_basico("Este real decreto constituye legislación básica de ordenación del sector pesquero.")


def test_formas_raras_de_citar_el_149():
    assert competencias.reglas_149("al amparo del artículo 149.1.21.º y 24.º de la Constitución") == ["149.1.21.ª", "149.1.24.ª"]
    assert competencias.reglas_149("lo establecido en el artículo 149, apartado 1, numerales 15.ª y 16.ª de la "
                                   "Constitución") == ["149.1.15.ª", "149.1.16.ª"]


def test_autoorganizacion_y_sin_dato():
    norma = _con_competencia("Este real decreto se dicta al amparo del artículo 97 de la Constitución Española, que "
                             "habilita al Gobierno a dirigir la Administración militar.")
    assert competencias.quien_la_aplica(norma)["valor"] == "estado"
    # Una habilitación legal no dice nada del reparto: sin dato.
    legal = _con_competencia("Este real decreto se dicta al amparo del artículo 26.1 de la Ley 3/2013, de 4 de junio.")
    assert competencias.quien_la_aplica(legal)["valor"] == "sin_dato"
    assert competencias.quien_la_aplica(_norma())["valor"] == "sin_dato"


def test_lo_que_no_se_aplica_por_si_mismo_queda_sin_dato():
    for norma in (_norma(rango="Acuerdo Internacional"), _norma(rango="Corrección (errores o erratas)"),
                  _norma(rango="Providencia", tribunal={"decision": "Admite a trámite"})):
        assert competencias.quien_la_aplica(norma)["valor"] == "sin_dato"


def test_concesion_directa_y_organizacion_las_aplica_el_estado():
    ayuda = _con_competencia("Este real decreto se dicta al amparo del artículo 149.1.13.ª de la Constitución.",
                             titulo="Real Decreto 564/2026, por el que se regula la concesión directa de una subvención "
                                    "al Instituto Universitario")
    assert competencias.quien_la_aplica(ayuda)["valor"] == "estado"
    comite = _con_competencia("Esta orden se dicta al amparo del artículo 149.1.23.ª de la Constitución.",
                              rango="Orden", titulo="Orden APA/150/2026, por la que se crea el Comité de Caza.")
    assert competencias.quien_la_aplica(comite)["valor"] == "estado"


def test_todas_las_reglas_del_149_tienen_reparto():
    assert len(competencias.REGLAS_149) == 33
    assert {reparto for reparto, _, _ in competencias.REGLAS_149.values()} == {"estado", "compartida", "depende"}
    # Solo «depende» lleva matiz, y siempre lo lleva.
    for regla, (reparto, _, matiz) in competencias.REGLAS_149.items():
        assert bool(matiz) == (reparto == "depende"), regla


def test_providencia_con_suspension_del_161_2():
    sin = competencias.a_quien_obliga(_norma(rango="Providencia", tribunal={"decision": "Admite a trámite"}))
    con = competencias.a_quien_obliga(_norma(rango="Providencia", tribunal={"decision": "Admite a trámite",
                                                                             "suspension_161_2": True}))
    assert sin["valor"] == con["valor"] == "tribunal"
    assert "suspendida" not in sin["motivo"] and "161.2" in con["motivo"] and "suspendida" in con["motivo"]


def test_sector_dice_que_es_lectura_del_epigrafe():
    motivo = competencias.a_quien_obliga(_norma(rango="Resolución", epigrafe="Tabaco. Precios"))["motivo"]
    assert "lectura del epígrafe" in motivo


def test_competencias_junta_los_tres_datos():
    texto = "Artículo 2. Ámbito de aplicación.\nEsta orden se aplica a los operadores de comunicaciones electrónicas."
    datos = competencias.competencias(_norma(rango="Orden"), texto)
    assert set(datos) == {"a_quien", "quien_aplica", "ambito_aplicacion"}
    assert set(competencias.competencias(_norma(rango="Orden"))) == {"a_quien", "quien_aplica"}


def test_titulo_competencial_entero_solo_si_anade_algo():
    texto = ("Disposición final primera. Título competencial.\n"
             "1. El artículo 38 se dicta al amparo del artículo 149.1.4.ª de la Constitución.\n"
             "2. El resto se dicta al amparo del artículo 149.1.20.ª de la Constitución.\n"
             "Disposición final segunda. Entrada en vigor.")
    norma = _con_competencia("1. El artículo 38 se dicta al amparo del artículo 149.1.4.ª de la Constitución.", parrafo=2)
    datos = competencias.competencias(norma, texto)
    assert datos["titulo_competencial"]["reglas"] == ["149.1.4.ª", "149.1.20.ª"]
    assert datos["titulo_competencial"]["texto"].endswith("149.1.20.ª de la Constitución.")
    solo_uno = "Disposición final primera. Título competencial.\n" + norma["textos_oficiales"]["competencia"]["texto"]
    assert "titulo_competencial" not in competencias.competencias(norma, solo_uno)


def test_el_bloque_no_sigue_por_el_preambulo():
    texto = ("Este real decreto se dicta al amparo del artículo 149.1.13.ª de la Constitución.\n"
             "En la elaboración de esta norma se han observado los principios de buena regulación.\n"
             "CAPÍTULO I\nArtículo 1. Objeto.")
    norma = _con_competencia("Este real decreto se dicta al amparo del artículo 149.1.13.ª de la Constitución.")
    assert competencias.bloque_competencial(norma, texto) == norma["textos_oficiales"]["competencia"]["texto"]
