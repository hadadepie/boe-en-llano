"""Pruebas de la lectura por capas, capa 1 «Lo esencial» (boe/capa1.py): cuántas filas con cita hacen falta, qué normas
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

# Sin encabezado de ámbito ni importes ni plazos: solo Qué y Cuándo (2 filas), o solo Qué.
DOS_FILAS = "\n".join([
    RELLENO,
    "Artículo único. Objeto.",
    "Se aprueba el programa de ayudas para la mejora de la accesibilidad de los edificios públicos del Estado.",
    "Disposición final única. Entrada en vigor.",
    "Este real decreto entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado».",
])

UNA_FILA = "\n".join(DOS_FILAS.splitlines()[:-2])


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


def test_con_dos_filas_hay_bloque_si_una_es_que():
    assert set(capa1.capa1({}, DOS_FILAS)) == {"que", "cuando"}


def test_con_una_sola_fila_no_hay_bloque_aunque_sea_que():
    filas = capa1.extraer(None, UNA_FILA)
    assert [k for k, f in filas.items() if f and f.get("cita")] == ["que"]
    assert capa1.capa1({}, UNA_FILA) is None


def test_sin_que_hacen_falta_tres_filas():
    fila = {"cita": "Una cita literal cualquiera.", "parrafo": 1, "truncada": False}
    assert not capa1.se_publica({"cuando": fila, "plazo": fila})
    assert capa1.se_publica({"cuando": fila, "plazo": fila, "cuanto": fila})
    assert capa1.se_publica({"que": fila, "plazo": fila})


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
    assert "capa1" not in guardar.derivados_de_texto({"id": "X", "rango": "Real Decreto"}, UNA_FILA)


def _xml(texto):
    parrafos = "".join(f"<p>{p}</p>" for p in texto.splitlines())
    return f"<documento><metadatos><titulo>Real Decreto 1/2026.</titulo></metadatos><texto>{parrafos}</texto></documento>"


def test_completar_capa1_solo_lee_el_crudo_solo_toca_su_campo_y_no_descarga(tmp_path, monkeypatch):
    monkeypatch.setattr(descargar, "descargar_norma_xml", lambda *a, **k: (_ for _ in ()).throw(AssertionError("descarga")))
    for i, texto in (("A", DECRETO), ("B", UNA_FILA)):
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
    (tmp_path / "crudo" / "normas" / "BOE-A-2026-0000A.xml").write_text(_xml(UNA_FILA), encoding="utf-8")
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
    monkeypatch.setattr(descargar, "descargar_norma_xml", lambda *a, **k: _xml(UNA_FILA))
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
    assert capa1.extraer(None, texto)["cuanto"] is None  # un porcentaje suelto no dice qué sube, baja o se paga
    assert "cuanto" not in capa1.capa1({}, texto)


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


# ---------- Qué y Cuánto: lo que decide la norma, no un párrafo secundario ----------

# BOE-A-2026-26373, párrafos 41-48 tal como están en el BOE (el 46, recortado al final).
PENSIONES_TITULO = ("Real Decreto-ley 46/2026, de 15 de diciembre, para la revalorización de las pensiones públicas y otras "
                    "medidas urgentes en materia de Seguridad Social.")
PENSIONES = "\n".join([
    "DISPONGO:",
    "Artículo 1. Límite de la cuantía inicial de las pensiones públicas.",
    "Desde el 1 de enero de 2027 y hasta la aprobación de la correspondiente Ley de Presupuestos Generales del Estado, el "
    "límite máximo para la percepción de las pensiones públicas del sistema de la Seguridad Social y de Clases Pasivas del "
    "Estado causadas en 2027 será de 3.481,00 euros mensuales o 48.734,00 euros anuales.",
    "Artículo 2. Revalorización de las pensiones y de otras prestaciones públicas.",
    "Desde el 1 de enero de 2027 y hasta la aprobación de la correspondiente Ley de Presupuestos Generales del Estado, se "
    "aplicarán las siguientes normas para la revalorización de las pensiones y de otras prestaciones públicas:",
    "1. Las pensiones abonadas por el sistema de la Seguridad Social, en su modalidad contributiva, así como las pensiones "
    "ordinarias y extraordinarias del Régimen de Clases Pasivas del Estado se revalorizarán en 2027 con carácter general el "
    "3,5 por ciento respecto del importe que tuvieran a 31 de diciembre de 2026.",
    "2. El complemento de pensiones contributivas del sistema de la Seguridad Social y de las pensiones de Clases Pasivas del "
    "Estado para la reducción de la brecha de género tendrá para 2027 un importe de 38,20 euros mensuales.",
])


def _filas(titulo, *parrafos):
    return capa1.extraer(None, "\n".join(parrafos), titulo)


def test_pensiones_que_y_cuanto_son_la_revalorizacion_y_no_el_limite():
    f = _filas(PENSIONES_TITULO, PENSIONES)
    assert "se revalorizarán en 2027 con carácter general el 3,5 por ciento" in f["que"]["cita"]
    assert f["cuanto"]["importe"] == "3,5 por ciento" and f["cuanto"]["parrafo"] == f["que"]["parrafo"] == 6
    assert all(capa1.cita_literal(PENSIONES, f[k]) for k in ("que", "cuanto"))


def test_un_credito_accesorio_no_desplaza_a_la_medida_del_titulo():
    # Como BOE-A-2026-24119: «Concesión de…» es un acto, pero el título habla de retribuciones.
    f = _filas("Real Decreto-ley 1/2027, de 1 de enero, por el que se aprueban medidas en materia de retribuciones del personal "
               "al servicio del sector público.",
               "DISPONGO:",
               "Artículo 1. Incremento retributivo del personal al servicio del sector público.",
               "En 2027, las retribuciones del personal al servicio del sector público tendrán un incremento del 4,5 por ciento.",
               "Artículo 2. Concesión de un crédito extraordinario en el Presupuesto del Ministerio de Hacienda.",
               "Para los gastos del personal del sector público se concede un crédito extraordinario de 4.000.000 euros.")
    assert f["que"]["parrafo"] == 3 and f["cuanto"]["importe"] == "4,5 por ciento"


def test_que_no_acaba_en_dos_puntos():
    f = _filas("Ley 1/2027, de 1 de enero, del paisaje.",
               "Artículo 1. Objeto.",
               "La presente ley tiene por objeto:",
               "a) Establecer el régimen jurídico de la protección, la gestión y la ordenación del paisaje.",
               "Artículo 2. Definiciones.",
               "A efectos de esta ley se entiende por paisaje cualquier parte del territorio.")
    assert f["que"]["parrafo"] == 3 and f["que"]["cita"].startswith("Establecer el régimen jurídico")


def test_que_no_es_el_objeto_de_otra_cosa_que_regula_la_norma():
    f = _filas("Ley 1/2027, de 1 de enero, de Cooperativas.",
               "Artículo 1. Objeto.",
               "Esta ley tiene por objeto la regulación de las sociedades cooperativas de la comunidad autónoma.",
               "Artículo 2. Registro.",
               "El Registro de Cooperativas tiene por objeto la inscripción de las cooperativas y de sus actos.")
    assert f["que"]["parrafo"] == 2


def test_que_no_sale_del_texto_entre_comillas_de_la_norma_modificada():
    f = _filas("Real Decreto 1/2027, de 1 de enero, por el que se modifica el Reglamento General de Costas.",
               "Artículo único. Modificación del Reglamento General de Costas, aprobado por el Real Decreto 876/2014.",
               "El artículo 5 queda redactado como sigue:",
               "«Artículo 5. Objeto.",
               "Este reglamento tiene por objeto fijar las distancias mínimas de las edificaciones en la costa.»")
    assert f["que"]["cita"].startswith("Modificación del Reglamento General de Costas")


def test_cuanto_sin_indicio_de_ser_lo_que_decide_la_norma_no_sale():
    # Una multa y un porcentaje de detalle en una ley que no va de dinero.
    articulos = [p for k in range(3, 18) for p in (f"Artículo {k}. Organización {k}.", "El consejo se reunirá cuando lo pida su presidencia.")]
    f = _filas("Ley 1/2027, de 1 de enero, de atención farmacéutica.",
               "Artículo 1. Objeto.", "La presente ley tiene por objeto la regulación de la atención farmacéutica a la ciudadanía.",
               "Artículo 2. Definiciones.", "Es cotitular quien posee un porcentaje no inferior al 25 % de la oficina de farmacia.",
               *articulos, "Artículo 18. Sanciones.", "Las infracciones leves se sancionarán con una multa de 3.000 euros.")
    assert f["cuanto"] is None


AYUDA = "Real Decreto 1/2027, de 1 de enero, por el que se regula la concesión directa de subvenciones a dos fundaciones."
OBJETO = ("Artículo 1. Objeto.", "Este real decreto tiene por objeto regular la concesión directa de subvenciones a dos fundaciones.")


def test_cuanto_no_elige_el_importe_de_una_sola_entidad():
    assert _filas(AYUDA, *OBJETO, "Artículo 2. Cuantía.",
                  "a) La Fundación Uno percibirá una subvención por importe de 180.250 euros.",
                  "b) La Fundación Dos percibirá una subvención por importe de 6.940 euros.")["cuanto"] is None


def test_cuanto_elige_el_total_si_lo_hay():
    f = _filas(AYUDA, *OBJETO, "Artículo 2. Gastos subvencionables.",
               "Los costes indirectos no podrán superar el 15 % de la subvención ni ser superiores a 3.000 euros.",
               "Artículo 3. Cuantía.",
               "a) La Fundación Uno percibirá una subvención por importe de 180.250 euros.",
               "b) La Fundación Dos percibirá una subvención por importe de 6.940 euros.",
               "El importe total de las subvenciones asciende a 187.190 euros.")
    assert f["cuanto"]["importe"] == "187.190 euros"


def test_cuanto_en_presupuestos_es_el_mayor_estado_de_gastos():
    f = _filas("Ley 1/2027, de 1 de enero, de Presupuestos Generales de la Comunidad de Ejemplo para el año 2027.",
               "Artículo 1. De los créditos iniciales.",
               "En el estado de gastos del presupuesto de la Asamblea se aprueban créditos por importe de 40.728.400 euros.",
               "En el estado de gastos del presupuesto de la Administración se aprueban créditos por importe de 32.519.166.558 euros.")
    assert f["cuanto"]["importe"] == "32.519.166.558 euros"



def test_cuanto_no_es_un_tope_que_no_se_puede_superar():
    assert _filas(AYUDA, *OBJETO, "Artículo 2. Cuantía.",
                  "El importe de la ayuda no podrá superar los 20.000 euros por plan y anualidad.")["cuanto"] is None


def test_valor_con_punto_decimal_y_de_miles():
    def valor(p):
        return capa1._valor(p, capa1.importes(p)[0])
    assert valor("Son 1.5 millones de euros.") == valor("Son 1.500.000 euros.") == 1_500_000


def test_que_no_se_queda_en_el_anuncio_de_la_lista():
    f = _filas("Real Decreto 1/2027, de 1 de enero, por el que se modifica el Real Decreto 1008/2022, de 5 de diciembre.",
               "Artículo único. Modificación del Real Decreto 1008/2022, de 5 de diciembre, sobre préstamos.",
               "El Real Decreto 1008/2022, de 5 de diciembre, sobre préstamos, queda modificado del modo siguiente:",
               "Uno. Se suprime el artículo 3.")
    assert f["que"]["cita"].startswith("Modificación del Real Decreto 1008/2022")


def test_importe_por_dia_no_se_corta():
    p = "El salario mínimo queda fijado en 42,87 euros/día o 1.286 euros/mes."
    assert [p[a:b] for a, b in capa1.importes(p)] == ["42,87 euros/día", "1.286 euros/mes"]


def test_en_los_datos_ningun_que_acaba_en_dos_puntos():
    from pathlib import Path
    malas = []
    for archivo in Path("datos/normas").glob("*.json"):
        fila = (json.loads(archivo.read_text(encoding="utf-8")).get("capa1") or {}).get("que")
        if fila and fila["cita"].rstrip().endswith(":"):
            malas.append(archivo.stem)
    assert malas == []


# ---------- Con dos filas se ven más «Qué» y «Cuándo»: que no sean una firma, un título ni la fecha de otra norma ----------

def test_que_no_es_la_firma_aunque_lleve_espacios_duros():
    f = _filas("Resolución de 21 de febrero de 2025, por la que se modifica la de 18 de marzo de 2022.",
               "Esta Dirección General resuelve:",
               "Madrid, 21 de febrero de\xa02025.–La Directora General de Transporte por Carretera y Ferrocarril.")
    assert f["que"] is None


def test_que_no_es_el_titulo_repetido_en_mayusculas():
    for titulo in ("Acta de la IX Reunión de la Comisión Mixta Hispano-Hondureña de Cooperación",
                   "Adenda N.º 3 al Acuerdo Administrativo entre el Gobierno del Reino de España y el PNUD"):
        f = _filas(titulo + ".", titulo.upper(), "Las delegaciones se reunieron en Sevilla.")
        assert f["que"] is None, titulo


def test_que_conserva_el_verbo_al_quitar_como_sigue():
    f = _filas("Reforma del artículo 130 del Reglamento de Les Corts Valencianes.",
               "Artículo único.",
               "El artículo 130 del Reglamento de Les Corts Valencianes queda redactado como sigue:",
               "«Artículo 130. Los debates se ordenan por la Mesa.»")
    assert f["que"]["cita"] == "El artículo 130 del Reglamento de Les Corts Valencianes queda redactado" and f["que"]["truncada"]


def test_que_no_se_corta_antes_de_decir_la_medida():
    # Como las resoluciones de precios del tabaco: «…serán los siguientes:» y la tabla. Sin cita que diga los precios.
    f = _filas("Resolución de 1 de enero de 2027, por la que se publican los precios de venta al público de labores de tabaco.",
               "Primero.",
               "Los precios de venta al público de las labores de tabaco en las expendedurías de la Península serán los siguientes:",
               "A) CIGARRILLOS")
    assert f["que"] is None


def test_que_de_precios_del_tabaco_es_la_frase_que_los_publica():
    preambulo = ("En virtud de la Ley 13/1998, de 4 de mayo, se publican los precios de\xa0venta al público (PVP) de "
                 "determinadas labores de tabaco en expendedurías de tabaco y timbre del área del Monopolio.")
    f = _filas("Resolución de 1 de enero de 2027, por la que se publican los precios de venta al público de labores de tabaco.",
               preambulo, "Primero.",
               "Los precios de venta al público de las labores de tabaco en las expendedurías de la Península serán los siguientes:",
               "A) CIGARRILLOS")
    assert f["que"] == {"cita": preambulo[preambulo.index("se publican"):], "parrafo": 1, "truncada": False}


def test_que_quita_que_seran_los_siguientes_y_no_admite_los_indicados_a_continuacion():
    titulo = "Resolución de 1 de enero de 2027, por la que se aprueban los valores de poder calorífico del carbón."
    f = _filas(titulo, "Esta Dirección General resuelve:",
               "Aprobar los valores de poder calorífico inferior para el carbón para el año 2026, que serán los siguientes:")
    assert f["que"]["cita"] == "Aprobar los valores de poder calorífico inferior para el carbón para el año 2026"
    f = _filas(titulo, "Esta Dirección General resuelve:",
               "Los valores de poder calorífico inferior para el carbón en el año 2026 serán los indicados a continuación:")
    assert f["que"] is None


def test_que_quita_la_cola_que_solo_anuncia_el_reparto():
    f = _filas("Real Decreto 1/2027, de 1 de enero, por el que se amplía la plantilla del Ministerio Fiscal.",
               "Artículo único. Ampliación de la plantilla orgánica del Ministerio Fiscal.",
               "Se crean doscientas plazas en la plantilla orgánica del Ministerio Fiscal, que se distribuirán en la siguiente forma:",
               "Una plaza de fiscal en la Fiscalía Provincial de Cuenca.")
    assert f["que"]["cita"] == "Se crean doscientas plazas en la plantilla orgánica del Ministerio Fiscal" and f["que"]["truncada"]


def test_que_no_es_una_parte_suelta_de_la_lista_de_presupuestos():
    f = _filas("Ley 1/2027, de 1 de enero, de Presupuestos Generales de la Comunidad de Ejemplo para el año 2027.",
               "Artículo 1. Ámbito de los presupuestos generales de la comunidad.",
               "Los presupuestos generales de la comunidad para el año 2027 están integrados por:",
               "a) El presupuesto de la Asamblea de la comunidad de Ejemplo.",
               "b) Los presupuestos de los órganos auxiliares de la comunidad de Ejemplo:",
               "Artículo 2. De los créditos.",
               "En el estado de gastos del presupuesto de la Asamblea se aprueban créditos por importe de 40.728.400 euros.")
    assert f["que"] is None


def test_cuando_no_sale_del_texto_citado_de_la_norma_modificada():
    # Como BOE-A-2025-998: la fecha entre comillas es la del real decreto que se modifica.
    f = _filas("Real Decreto 34/2025, de 21 de enero, por el que se modifica el Real Decreto 1054/2022.",
               "Artículo único. Modificación del Real Decreto 1054/2022, de 27 de diciembre.",
               "La disposición final sexta queda redactada como sigue:",
               "«Disposición final sexta. Entrada en vigor.",
               "El presente real decreto entrará en vigor a partir del 1 de julio de 2023, con las salvedades que se indican.»",
               "Disposición final única. Entrada en vigor.",
               "El presente real decreto entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial del Estado».")
    assert f["cuando"]["parrafo"] == 6 and f["plazo"] is None


def test_cuando_no_acaba_en_dos_puntos():
    base = [RELLENO, "Artículo único. Objeto.", "Se aprueba el programa de ayudas para la mejora de la accesibilidad."]
    cuando = lambda *p: capa1.extraer(None, "\n".join(base + list(p)))["cuando"]
    for frase, queda in [
            ("La presente ley entrará en vigor el 1 de enero de 2026, excepto lo siguiente:", ", excepto"),
            ("Esta ley entrará en vigor el 1 de enero de 2026, salvo en lo que sigue:", ", salvo"),
            ("Este real decreto entrará en vigor el 1 de enero de 2026, sin perjuicio de:", ", sin perjuicio de"),
            ("Esta resolución entrará en vigor el 1 de enero de 2026, con las siguientes excepciones:", ", con las siguientes excepciones"),
            ("La presente orden entrará en vigor el 1 de enero de 2027 y se aplicará por primera vez a las siguientes:", " y se aplicará por primera vez")]:
        f = cuando(frase)
        assert f["cita"] == frase[:frase.index(queda) + len(queda)] and f["truncada"]
    vacia = "Este acuerdo entrará en vigor en la última de las siguientes dos fechas:"
    assert cuando(vacia) is None
    nota = "El presente acuerdo entró en vigor el 30 de julio de 2002, fecha de la última de sus firmas."
    assert cuando(vacia, nota)["cita"] == nota


def test_que_no_es_el_objeto_de_un_programa_que_la_norma_contiene():
    # Como BOE-A-2025-6951: «este Programa de Inversiones» no es la ley del Plan Estadístico.
    objeto = ("El objeto de este Programa de Inversiones es disponer de un resumen homogeneizado con la estimación "
              "de los créditos presupuestarios necesarios.")
    cuerpo = ("Artículo 19. Programa de inversiones.", objeto)
    assert _filas("Ley 1/2025, de 19 de marzo, del Plan Estadístico 2025-2028.", *cuerpo)["que"] is None
    f = _filas("Resolución de 1 de enero de 2027, por la que se publica el Programa de Inversiones.", *cuerpo)
    assert f["que"]["cita"] == objeto


def test_cuanto_no_es_el_porcentaje_de_una_disposicion_si_la_norma_no_va_de_dinero():
    # Como BOE-A-2025-5113: un tipo reducido en una disposición adicional de un decreto-ley de medidas fiscales.
    cuerpo = ("Artículo único. Modificación del texto refundido.", "El texto refundido queda modificado como sigue:",
              "Disposición adicional segunda. Tipo de gravamen reducido en Actos Jurídicos Documentados.",
              "Durante el año 2025 se aplicará el tipo de gravamen del 0,1 % a las escrituras públicas de adquisición de vivienda.")
    assert _filas("Decreto-ley 1/2025, de 23 de enero, de medidas fiscales urgentes en materia tributaria.", *cuerpo)["cuanto"] is None
    assert _filas("Decreto-ley 2/2025, de 23 de enero, de tasas.", *cuerpo)["cuanto"] is not None


def test_cuanto_no_es_la_meta_de_la_agenda_2030():
    # Como BOE-A-2025-6597: el 50 % y el 20 % son lo que se quiere lograr, no una cifra de la ley.
    titulo = "Ley 1/2025, de 1 de abril, de prevención del desperdicio alimentario."
    meta = ("Dar respuesta al objetivo de la Agenda 2030, reduciendo los residuos, de forma que se logre una reducción del 50 % "
            "del desperdicio alimentario en la venta minorista y una reducción del 20 % de las pérdidas de alimentos.")
    assert _filas(titulo, "Artículo 1. Objeto y fines de la ley.", meta)["cuanto"] is None
    medida = "Se aplicará una reducción del 50 % de la tasa a quien done alimentos para evitar el desperdicio alimentario."
    assert _filas(titulo, "Artículo 1. Prevención del desperdicio alimentario.", medida)["cuanto"]["importe"] == "50 %"
    ministerio = "El Ministerio de Derechos Sociales, Consumo y Agenda 2030 aplicará una reducción del 50 % de la tasa."
    assert _filas(titulo, "Artículo 1. Prevención del desperdicio alimentario.", ministerio)["cuanto"]["importe"] == "50 %"
    sigla = "Para contribuir a los ODS se logrará una reducción del 50 % de los residuos."
    assert _filas(titulo, "Artículo 1. Objeto.", sigla)["cuanto"] is None
