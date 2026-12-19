"""Pruebas de la lectura por capas, capa 1 «Lo esencial» (boe/capa1.py): la regla de las 3 filas con cita, qué normas
se quedan sin bloque y que la cadena de datos la guarda y la exporta sin descargar nada."""

import json

from boe import capa1, descargar, exportar, guardar

RELLENO = "La política de ayudas se ha ido construyendo con los años y conviene recordar su sentido general. " * 16

DECRETO = "\n".join([
    RELLENO,
    "Artículo 1. Objeto.",
    "1. Este real decreto tiene por objeto regular la concesión directa de una subvención a una fundación.",
    "Artículo 2. Beneficiarios.",
    "La entidad beneficiaria de la subvención será la Fundación Ejemplo.",
    "Artículo 3. Cuantía.",
    "El importe máximo asciende a cincuenta y nueve mil trescientos diez euros (59.310,00 €), con cargo al presupuesto.",
    "Artículo 4. Solicitud.",
    "En el plazo máximo de diez días hábiles desde la fecha de entrada en vigor, deberá presentarse la solicitud.",
    "Disposición final única. Entrada en vigor.",
    "Este real decreto entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado».",
])

# Sin encabezado de ámbito ni importes ni plazos: solo Qué y Cuándo (2 filas).
DOS_FILAS = "\n".join([
    RELLENO,
    "Artículo único. Objeto.",
    "Se aprueba el programa de ayudas para la mejora de la accesibilidad de los edificios públicos del Estado.",
    "Disposición final única. Entrada en vigor.",
    "Este real decreto entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado».",
])


def test_con_tres_filas_o_mas_se_guarda_solo_lo_citado():
    c = capa1.capa1({"rango": "Real Decreto"}, DECRETO)
    assert set(c) == {"que", "a_quien", "cuando", "cuanto", "plazo"}
    # Nada de «tipo» ni «clasificado»; solo Cuánto lleva además el «importe».
    assert all(set(f) == {"cita", "parrafo", "truncada"} | ({"importe", "tipo_importe"} if k == "cuanto" else set()) for k, f in c.items())
    assert c["cuanto"]["importe"] == "cincuenta y nueve mil trescientos diez euros"
    assert c["cuanto"]["tipo_importe"] == "maximo"  # «El importe máximo asciende a…»
    assert c["que"]["cita"].startswith("Este real decreto tiene por objeto regular")
    assert c["a_quien"]["cita"] == "La entidad beneficiaria de la subvención será la Fundación Ejemplo."


def test_cada_cita_es_un_trozo_literal_del_parrafo_que_dice():
    lista = DECRETO.splitlines()
    for f in capa1.capa1({}, DECRETO).values():
        assert f["cita"] in lista[f["parrafo"] - 1]
        assert f.get("importe", "") in lista[f["parrafo"] - 1]  # el importe es un trozo literal del párrafo


def test_con_menos_de_tres_filas_no_hay_bloque():
    filas = capa1.extraer(None, DOS_FILAS)
    assert sum(1 for f in filas.values() if f and f.get("cita")) == 2
    assert capa1.capa1({}, DOS_FILAS) is None


def test_a_quien_sin_encabezado_de_ambito_no_cuenta():
    # «será de aplicación» suelto no es A quién: con solo Qué, Cuándo y Cuánto sigue habiendo 3, pero sin A quién.
    sin_beneficiarios = DECRETO.replace("Artículo 2. Beneficiarios.", "Artículo 2. Otras cosas.")
    c = capa1.capa1({}, sin_beneficiarios)
    assert "a_quien" not in c and len(c) == 4


def test_texto_corto_sentencias_y_correcciones_se_quedan_sin_bloque():
    assert capa1.capa1({}, DECRETO[len(RELLENO):]) is None  # menos de MIN_TEXTO
    assert capa1.capa1({"tribunal": {"promotor": {}}}, DECRETO) is None
    assert capa1.capa1({"rango": "Corrección de errores"}, DECRETO) is None
    assert capa1.capa1({"rango": "Corrección de errores del Real Decreto 1/2026"}, DECRETO) is None
    assert capa1.capa1({"rango": "Real Decreto"}, DECRETO) is not None


def test_derivados_de_texto_incluye_capa1_solo_si_se_publica():
    assert guardar.derivados_de_texto({"id": "X", "rango": "Real Decreto"}, DECRETO)["capa1"]["cuanto"]["parrafo"] == 7
    assert "capa1" not in guardar.derivados_de_texto({"id": "X", "rango": "Real Decreto"}, DOS_FILAS)


def _xml(texto):
    parrafos = "".join(f"<p>{p}</p>" for p in texto.splitlines())
    return f"<documento><metadatos><titulo>Real Decreto 1/2026.</titulo></metadatos><texto>{parrafos}</texto></documento>"


def test_completar_capa1_solo_lee_el_crudo_solo_toca_su_campo_y_no_descarga(tmp_path, monkeypatch):
    monkeypatch.setattr(descargar, "descargar_norma_xml", lambda *a, **k: (_ for _ in ()).throw(AssertionError("descarga")))
    for i, texto in (("A", DECRETO), ("B", DOS_FILAS)):
        guardar.escribir_json(tmp_path / "normas" / f"BOE-A-2026-0000{i}.json",
                              {"id": f"BOE-A-2026-0000{i}", "rango": "Real Decreto", "tema": "Dinero"})
        (tmp_path / "crudo" / "normas").mkdir(parents=True, exist_ok=True)
        (tmp_path / "crudo" / "normas" / f"BOE-A-2026-0000{i}.xml").write_text(_xml(texto), encoding="utf-8")
    guardar.escribir_json(tmp_path / "normas" / "BOE-A-2026-0000C.json", {"id": "BOE-A-2026-0000C"})  # sin XML en caché

    assert guardar.completar_capa1(tmp_path) == 1
    a = json.loads((tmp_path / "normas" / "BOE-A-2026-0000A.json").read_text(encoding="utf-8"))
    assert a["tema"] == "Dinero" and len(a["capa1"]) == 5
    assert "capa1" not in json.loads((tmp_path / "normas" / "BOE-A-2026-0000B.json").read_text(encoding="utf-8"))
    assert "capa1" not in json.loads((tmp_path / "normas" / "BOE-A-2026-0000C.json").read_text(encoding="utf-8"))
    assert guardar.completar_capa1(tmp_path) == 0  # nada cambia

    a["capa1"] = {"que": {"cita": "obsoleta", "parrafo": 1, "truncada": False}}
    guardar.escribir_json(tmp_path / "normas" / "BOE-A-2026-0000A.json", a)
    (tmp_path / "crudo" / "normas" / "BOE-A-2026-0000A.xml").write_text(_xml(DOS_FILAS), encoding="utf-8")
    assert guardar.completar_capa1(tmp_path) == 1  # ya no cumple las reglas: se quita
    assert "capa1" not in json.loads((tmp_path / "normas" / "BOE-A-2026-0000A.json").read_text(encoding="utf-8"))


def test_exportar_lleva_capa1_al_detalle_y_no_a_la_semana():
    lectura = {"que": {"cita": "Se aprueba X.", "parrafo": 3, "truncada": False}}
    n = {"id": "BOE-A-2026-1", "fecha_publicacion": "2026-12-01", "titulo": "Real Decreto 1/2026, de 1 de diciembre.",
         "capa1": lectura}
    web = exportar.norma_para_web(n)
    assert "capa1" not in exportar.norma_ligera(web)
    assert exportar.norma_detalle(web)["capa1"] == lectura
    sin = exportar.norma_para_web({k: v for k, v in n.items() if k != "capa1"})
    assert "capa1" not in exportar.norma_detalle(sin)  # sin bloque: el campo no existe (no una lista vacía)


def test_capa1_nunca_guarda_clasificado_de_a_quien():
    norma = {"rango": "Real Decreto", "competencias": {"a_quien": {"valor": "empresas", "texto": "x"}}}
    c = capa1.capa1(norma, DECRETO)
    assert all("clasificado" not in f for f in c.values())
    d = guardar.derivados_de_texto({"id": "X", "rango": "Real Decreto"}, DECRETO)
    assert all("clasificado" not in f for f in d["capa1"].values())


def test_completar_textos_oficiales_quita_capa1_si_ya_no_sale(tmp_path, monkeypatch):
    monkeypatch.setattr(descargar, "descargar_norma_xml", lambda *a, **k: _xml(DOS_FILAS))
    ruta = tmp_path / "normas" / "BOE-A-2026-0000A.json"
    guardar.escribir_json(ruta, {"id": "BOE-A-2026-0000A", "rango": "Real Decreto",
                                 "capa1": {"que": {"cita": "obsoleta", "parrafo": 1, "truncada": False}}})
    guardar.completar_textos_oficiales(tmp_path, rehacer=True)
    assert "capa1" not in json.loads(ruta.read_text(encoding="utf-8"))


def test_completar_capa1_cuenta_las_omitidas_sin_xml(tmp_path, capsys):
    guardar.escribir_json(tmp_path / "normas" / "BOE-A-2026-0000C.json", {"id": "BOE-A-2026-0000C"})
    assert guardar.completar_capa1(tmp_path) == 0
    assert "Omitidas por no tener el XML en crudo (conservan su capa1, si la tenían): 1" in capsys.readouterr().out


def test_el_importe_de_cuanto_es_subcadena_de_su_cita_en_los_datos():
    carpeta = guardar.CARPETA_DATOS / "normas"
    vistas = 0
    for archivo in carpeta.glob("*.json"):
        f = (json.loads(archivo.read_text(encoding="utf-8")).get("capa1") or {}).get("cuanto")
        if f:
            vistas += 1
            assert f.get("importe", "") in f["cita"], archivo.name
    assert vistas > 0


def test_una_celda_de_tabla_con_un_porcentaje_no_es_una_cita():
    # «80 %» no es una enumeración («1. »): antes la cita quedaba en «%» y la fila se publicaba.
    assert capa1.cita_en("80\u202f%", 0) == ("80\u202f%", False)
    texto = DECRETO.replace("El importe máximo asciende a cincuenta y nueve mil trescientos diez euros (59.310,00 €), con cargo al presupuesto.",
                            "80\u202f%")
    assert capa1.extraer(None, texto)["cuanto"]["importe"] == "80\u202f%"
    assert "cuanto" not in capa1.capa1({}, texto)  # cita de 4 caracteres: la fila no se publica


def test_a_quien_que_repite_el_parrafo_de_que_se_descarta():
    # Mismo párrafo en «Qué» y en «A quién» (artículo «Objeto y ámbito de aplicación»): A quién no aporta nada.
    texto = "\n".join([
        RELLENO,
        "Artículo 1. Objeto y ámbito de aplicación.",
        "Este real decreto tiene por objeto regular la concesión directa de una subvención a una fundación.",
        "Artículo 2. Cuantía.",
        "El importe máximo asciende a cincuenta y nueve mil trescientos diez euros (59.310,00 €), con cargo al presupuesto.",
        "Artículo 3. Solicitud.",
        "En el plazo máximo de diez días hábiles desde la fecha de entrada en vigor, deberá presentarse la solicitud.",
        "Disposición final única. Entrada en vigor.",
        "Este real decreto entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado».",
    ])
    sin_arreglo = capa1.fila_a_quien(*(lambda l: (l, capa1.inicio_dispositivo(l)[0]))(capa1.resumir.parrafos(texto)))
    assert sin_arreglo and capa1.extraer(None, texto)["que"]["parrafo"] == sin_arreglo["parrafo"]
    filas = capa1.extraer(None, texto)
    assert not filas["a_quien"]
    c = capa1.capa1({}, texto)
    assert "a_quien" not in c and "que" in c


def test_a_quien_repetido_sin_clasificacion_queda_vacio():
    # Rama de extraer(): «A quién» repite «Qué» y no hay clasificación que conservar -> None (no una fila con cita).
    texto = "\n".join([
        RELLENO,
        "Artículo 1. Objeto y ámbito de aplicación.",
        "Este real decreto tiene por objeto regular la concesión directa de una subvención a una fundación.",
        "Disposición final única. Entrada en vigor.",
        "Este real decreto entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado».",
    ])
    assert capa1.extraer(None, texto)["a_quien"] is None


def test_a_quien_que_no_repite_a_que_se_conserva():
    assert "a_quien" in capa1.capa1({}, DECRETO)


def test_cuando_solo_si_el_sujeto_es_la_propia_norma():
    propias = [
        ("El presente real decreto ", "entrará en vigor"), ("Este real decreto y el esquema que aprueba ", "entrarán en vigor"),
        ("El real decreto ", "entrará en vigor"), ("2) El presente Acuerdo ", "entrará en vigor"),
        ("La presente acta ", "entrará en vigor"), ("Este decreto-ley ", "entra en vigor"),
        ("La presente orden ", "producirá efectos"), ("Esta resolución ", "surtirá efectos"),
        ("El acuerdo ", "entrará en vigor"), ("Lo dispuesto en esta ley ", "entrará en vigor"),
        ("El presente Real Decreto 123/2024 ", "entrará en vigor"), ("El presente Acuerdo Marco ", "entrará en vigor"),
        ("El presente anexo ", "entró en vigor"), ("Este real decreto, así como el anexo, ", "entrarán en vigor"),
        ("7.\u2003El presente Acuerdo y cualquiera de sus modificaciones ", "entrarán en vigor"),
        ("El presente acuerdo se celebra por una duración indefinida y ", "entrará en vigor"),
        ("El presente Acuerdo se aplicará de forma provisional desde la fecha en que las Partes firmen la presente carta, y ", "entrará en vigor"),
        ("La presente reforma del Reglamento del Senado ", "entrará en vigor"), ("La presente modificación de Estatutos ", "entrará en vigor"),
        ("El presente Estatuto del Personal de las Cortes Generales ", "entrará en vigor"),
        ("La presente Acta ", "entró en vigor"), ("El presente compromiso ", "entrará en vigor"),
    ]
    ajenas = [
        ("La resolución ", "surtirá efectos"),  # la de un caso concreto, no la propia norma
        ("En estos casos, los efectos de la resolución por la que se declare el desamparo y la resolución ", "surtirá efectos"),
        ("Lo dispuesto en el artículo 5 de la presente ley ", "producirá efectos"),
        ("El encuadramiento inicial previsto en esta disposición transitoria ", "surtirá efectos"),
        ("La modificación de este artículo ", "entró en vigor"),
        ("Las demás disposiciones de este real decreto ", "entrarán en vigor"),
        ("De acuerdo con lo previsto en el artículo 2, este real decreto ", "entrará en vigor"),
        ("Lo previsto en esta disposición adicional ", "surtirá efectos"),
        ("Las modificaciones del presente acuerdo, que ", "entrarán en vigor"),
        ("Los Reglamentos, así como sus modificaciones, ", "entrarán en vigor"),
        ("Este real decreto, así como lo dispuesto en el anexo de la orden, ", "entrará en vigor"),
        ("Lo dispuesto en el artículo 5 ", "entrará en vigor"),
        ("Esta modificación de la ley 5/2020 ", "entrará en vigor"),
        ("Esta reforma del Estatuto de Autonomía de Aragón ", "entrará en vigor"),
        ("Esta modificación del real decreto 12/2021 ", "entrará en vigor"),
    ]
    assert all(capa1.sujeto_propio(p, v) for p, v in propias)
    assert not any(capa1.sujeto_propio(p, v) for p, v in ajenas)


def test_cuando_descarta_los_efectos_de_una_resolucion_y_sigue_buscando():
    base = [RELLENO, "Artículo único. Objeto.", "Se aprueba el programa de ayudas para la mejora de la accesibilidad."]
    ajena = "La resolución surtirá efectos desde la fecha del hecho causante de la fuerza mayor, y hasta la fecha fijada."
    assert capa1.extraer(None, "\n".join(base + [ajena]))["cuando"] is None
    propia = "Este real decreto entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado»."
    assert capa1.extraer(None, "\n".join(base + [ajena, propia]))["cuando"]["cita"].startswith("Este real decreto entrará")


def test_cuanto_descarta_el_valor_facial_de_monedas_y_billetes():
    assert capa1.importes("Se acuña una serie de monedas de 2 euros conmemorativas.") == []
    assert capa1.importes("Se emiten billetes de cincuenta euros.") == []
    p = "Se emiten piezas de 10 euros; el límite de gasto es de 1.440.000 euros."
    assert [p[a:b] for a, b in capa1.importes(p)] == ["1.440.000 euros"]


def test_cuanto_conserva_un_importe_de_gasto():
    p = "El gasto asciende a 1.440.000 euros."
    assert [p[a:b] for a, b in capa1.importes(p)] == ["1.440.000 euros"]


def test_cuanto_descarta_valor_facial_lejos_de_la_moneda_y_aleaciones():
    for p in ("Monedas destinadas a la circulación de 1 y 2 euros, se acuerda.",
              "Moneda de 1,5 € de valor facial (Cupro-níquel).",
              "Encima figura el valor facial de la pieza, 60 EURO; debajo, la marca.",
              "Aleación: 25 % ± 1 % de Níquel siendo el resto de Cobre."):
        assert capa1.importes(p) == [], p


def test_cuanto_descarta_la_tolerancia_de_cotizacion_de_las_monedas():
    p = ("Si las cotizaciones oficiales de los metales preciosos experimentaran fluctuaciones superiores al cuatro por ciento "
         "de la media aritmética de las cotizaciones diarias del mes anterior, se revisará el precio.")
    assert capa1.importes(p) == []
    assert capa1.importes("Si las cotizaciones oficiales de los metales preciosos fluctúan más del 4 % de la media, se revisa.") == []
    q = "El gasto asciende a 1.440.000 euros y se reduce un 4 %."
    assert [q[a:b] for a, b in capa1.importes(q)] == ["1.440.000 euros", "4 %"]
    r = "Los años de cotización efectiva darán lugar a un porcentaje del 50 por ciento de la base reguladora."
    assert [r[a:b] for a, b in capa1.importes(r)] == ["50 por ciento"]  # cotización de la Seguridad Social: sí cuenta


def _tipo(frase):
    return capa1.tipo_importe(frase, capa1.importes(frase)[0][0])


def test_tipo_importe_maximo_total_ambas_o_ninguna():
    assert _tipo("El importe máximo de la subvención será de 1.600.000 euros.") == "maximo"
    assert _tipo("Se concede un préstamo por un importe máximo de 1.000 euros.") == "maximo"
    assert _tipo("Se concede un crédito por IMPORTE TOTAL de 1.000 euros.") == "total"
    assert _tipo("Con un importe máximo y un total de 1.000 euros.") == "total"  # gana el más cercano  # ambas: máximo
    assert _tipo("Se concede una ayuda de 1.000 euros.") is None
    assert _tipo("Al MAXIMO de 1.000 euros por persona.") == "maximo"  # sin tilde
    assert _tipo("Con un máximo de 1.000 euros por persona.") == "maximo"
    assert _tipo("Tendrá un MÁXIMO DE 1.000 euros.") == "maximo"


def test_tipo_importe_solo_mira_la_frase_del_importe():
    # «importe máximo» en la frase anterior no cuenta; en la del importe, sí.
    assert _tipo("El importe máximo se fija luego. La ayuda será de 1.000 euros.") is None
    assert _tipo("La ayuda será de 1.000 euros. El importe total se fija luego.") is None


def test_tipo_importe_ejemplos_del_boe():
    # BOE-A-2023-24207 (párrafo 48) y BOE-A-2023-25075 (párrafo 10), tal como están en los datos.
    maximo = "El préstamo a CEDIEF A.I.E. se concederá por un importe máximo de\xa01.397.664.000 euros y tiene carácter plurianual."
    total = "Se concede un crédito extraordinario, por importe total de\xa01.000 euros en el presupuesto para\xa02023, para la financiación de las necesidades del Departamento."
    assert _tipo(maximo) == "maximo"
    assert _tipo(total) == "total"


def test_sin_tipo_no_se_guarda_el_campo():
    texto = DECRETO.replace("El importe máximo asciende a", "La cuantía asciende a")
    assert "tipo_importe" not in capa1.capa1({}, texto)["cuanto"]


def test_tipo_importe_sin_falsos_positivos():
    assert _tipo("El plazo máximo de tres meses se cuenta desde la solicitud y la ayuda será de 1.000 euros.") is None
    assert _tipo("El total de beneficiarios es 50 y la ayuda de 1.000 euros.") is None
    assert _tipo("Se admite un máximo de 3 plazas con una ayuda de 1.000 euros.") is None
    assert _tipo("Subtotal de gastos: 1.000 euros.") is None
