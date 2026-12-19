"""Pruebas del paso 5 (boe/exportar.py)."""

import json

from boe import exportar


def test_agrupar_recuento_suma_la_seccion_v_y_rellena_ceros():
    agrupado = exportar.agrupar_recuento({"1": 27, "2A": 12, "3": 72, "5A": 73, "5B": 62, "5C": 1})
    assert agrupado == {"I": 27, "II.A": 12, "II.B": 0, "III": 72, "IV": 0, "V": 136, "TC": 0}


def test_agrupar_recuento_incluye_las_sentencias_del_constitucional(capsys):
    assert exportar.agrupar_recuento({"1": 3, "T": 10})["TC"] == 10
    assert "desconocida" not in capsys.readouterr().out


def test_formato_espanol():
    assert exportar.miles(1516) == "1.516"
    assert exportar.porcentaje(52, 1516) == "3,4 %"
    assert exportar.porcentaje(1, 0) == "0 %"
    assert exportar.fecha_larga("2026-11-20") == "20 de noviembre de 2026"


def _dia(fecha, i, total_resto):
    return {"fecha": fecha, "recuento": {"I": i, "II.A": 0, "II.B": 0, "III": total_resto, "IV": 0, "V": 0}}


def test_frase_resumen_rango_del_mismo_mes():
    dias = [_dia("2026-11-16", 4, 269), _dia("2026-11-21", 5, 280)]
    normas = [{"impacto": "Directo"}, {"impacto": "Técnico"}, {"impacto": "Directo"}]
    assert exportar.frase_resumen(dias, normas) == (
        "Entre el 16 y el 21 de noviembre de 2026, el BOE publicó 558 textos. "
        "Solo 9 (1,6 %) son normas generales y 2 cambian algo para mucha gente.")


def test_frase_resumen_un_dia_y_singular():
    frase = exportar.frase_resumen([_dia("2026-11-20", 27, 255)], [{"impacto": "Directo"}])
    assert frase.startswith("El 20 de noviembre de 2026, el BOE publicó 282 textos.")
    assert frase.endswith("y 1 cambia algo para mucha gente.")


def test_frase_resumen_una_sola_norma_general():
    frase = exportar.frase_resumen([_dia("2023-08-19", 1, 241)], [{"impacto": "Técnico"}])
    assert frase.endswith("Solo 1 (0,4 %) es una norma general y no cambia algo para mucha gente de forma directa.")


def test_frase_resumen_entre_meses_y_sin_datos():
    dias = [_dia("2026-10-30", 1, 9), _dia("2026-11-02", 1, 9)]
    assert exportar.frase_resumen(dias, []).startswith("Entre el 30 de octubre y el 2 de noviembre de 2026")
    assert exportar.frase_resumen([], []) == "Todavía no hay días descargados."


def test_construir_junta_recuentos_y_normas(tmp_path):
    (tmp_path / "normas").mkdir()
    (tmp_path / "recuentos.json").write_text(json.dumps({"2026-11-20": {"1": 2, "5A": 3}}), encoding="utf-8")
    for i, impacto in enumerate(["Directo", "Técnico"]):
        norma = {"id": f"BOE-A-2026-0000{i}", "fecha_publicacion": "2026-11-20", "titulo": "T",
                 "impacto": impacto, "tema": "Trabajo y empleo", "ambito": "Estatal",
                 "ficha": {"estado": "ok" if i == 0 else "pendiente"}}
        (tmp_path / "normas" / f"{norma['id']}.json").write_text(json.dumps(norma), encoding="utf-8")

    datos = exportar.construir(tmp_path)
    assert datos["dias"] == [{"fecha": "2026-11-20", "recuento": {"I": 2, "II.A": 0, "II.B": 0, "III": 0, "IV": 0, "V": 3, "TC": 0}}]
    assert datos["resumen"]["total_publicaciones"] == 5
    assert datos["resumen"]["porcentaje_normas"] == "40,0 %"
    assert datos["resumen"]["impacto_directo"] == 1
    assert datos["resumen"]["fichas_verificadas"] == 1
    assert [s["codigo"] for s in datos["secciones"]] == ["I", "II.A", "II.B", "III", "IV", "V", "TC"]


# ---------- Edición semanal ----------

from datetime import date as _date


def _norma(**c):
    base = {"id": "BOE-A-2026-00001", "fecha": "2026-11-20", "titulo": "T", "rango": "Real Decreto",
            "impacto": "Directo", "ambito": "Estatal", "tema": "Trabajo y empleo",
            "ficha": {"estado": "pendiente", "titulo_llano": "Se fija el salario mínimo para 2027."}}
    return base | c


def test_semana_de_y_etiqueta():
    assert exportar.semana_de("2026-11-16") == exportar.semana_de("2026-11-21") == "2026-S47"
    assert exportar.semana_de("2026-11-23") == "2026-S48"
    assert exportar.etiqueta_semana(["2026-11-16", "2026-11-21"]) == "Semana del 16 al 21 de noviembre de 2026"
    assert exportar.etiqueta_semana(["2026-11-30", "2026-12-05"]) == "Semana del 30 de noviembre al 5 de diciembre de 2026"
    assert exportar.etiqueta_semana(["2026-11-20"]) == "Edición del 20 de noviembre de 2026"


def test_relevancia_prioriza_impacto_estatal_y_titular_claro():
    smi = _norma()
    ley_ccaa = _norma(rango="Ley", ambito="Cataluña", ficha={"titulo_llano": "Presupuestos de la Generalitat para 2026."})
    rdl_oscuro = _norma(rango="Real Decreto-ley", ficha={"titulo_llano": "Se modifica la Ley 1/2005, de 9 de marzo."})
    tramite = _norma(impacto="Técnico", rango="Ley")
    orden = sorted([tramite, ley_ccaa, rdl_oscuro, smi], key=exportar.relevancia, reverse=True)
    assert orden[0] is smi and orden[-1] is tramite


def test_titular_claro():
    assert exportar.titular_claro("Se fija el salario mínimo para 2027.")
    assert not exportar.titular_claro("Se modifica la Ley 1/2005, de 9 de marzo.")
    assert not exportar.titular_claro("Corrección de errores: Decreto-ley 4/2026.")
    assert not exportar.titular_claro("x" * 120)


def test_piezas_semana_cuentan_por_tipo_ambito_y_titulo():
    normas = [
        _norma(id="a", rango="Real Decreto-ley"),
        _norma(id="b", rango="Real Decreto-ley"),
        _norma(id="c", rango="Ley", ambito="Cataluña"),
        _norma(id="d", rango="Resolución", titulo="Resolución por la que se ordena la publicación del Acuerdo de convalidación del Real Decreto-ley 30/2026."),
        _norma(id="e", rango="Resolución", titulo="Resolución por la que se ordena la publicación del Acuerdo de derogación del Real Decreto-ley 31/2026."),
        _norma(id="f", titulo="Real Decreto por el que se regula la concesión directa de una subvención."),
    ]
    piezas = {p["texto"]: (p["cifra"], p["ids"]) for p in exportar.piezas_semana(normas)}
    assert piezas["reales decretos-ley aprobados por el Gobierno"] == (2, ["a", "b"])
    assert piezas["ley autonómica: Cataluña (1)"] == (1, ["c"])
    assert piezas["real decreto-ley convalidado por el Congreso"] == (1, ["d"])
    assert piezas["real decreto-ley rechazado (derogado) por el Congreso"] == (1, ["e"])
    assert piezas["subvención o préstamo directo a entidades concretas"] == (1, ["f"])
    assert not any("leyes aprobadas por las Cortes" in t or "ley aprobada" in t for t in piezas)


def test_ediciones_por_semana_y_en_curso():
    dias = [{"fecha": f, "recuento": {"I": 1, "II.A": 0, "II.B": 0, "III": 0, "IV": 0, "V": 0}}
            for f in ["2026-11-20", "2026-11-21", "2026-11-23"]]
    normas = [_norma(semana="2026-S47"), _norma(id="x", fecha="2026-11-23", semana="2026-S48")]
    ed = exportar.ediciones(dias, normas, hoy=_date(2026, 11, 24))  # martes de la S48
    assert [e["id"] for e in ed] == ["2026-S48", "2026-S47"]
    assert ed[0]["en_curso"] is True and ed[1]["en_curso"] is False
    assert ed[1]["resumen"]["normas_generales"] == 2
    domingo = exportar.ediciones(dias, normas, hoy=_date(2026, 11, 29))
    assert domingo[0]["en_curso"] is False  # el domingo no hay BOE: la semana está completa


# ---------- Votaciones del Congreso ----------

REGISTRO = {
    "id": "BOE-A-2026-18429", "rdl": "22/2026", "titulo": "Real Decreto-ley 22/2026, de 1 de septiembre…",
    "publicado": "2026-09-02", "estado": "convalidado",
    "convalidacion": {
        "fecha": "2026-09-16", "resultado": "convalidado", "fuente_pdf": "https://x/VOT.pdf", "fuente": "https://x/VOT.json",
        "totales": {"afavor": 304, "enContra": 33, "abstenciones": 7, "noVotan": 6}, "telematicos": 13,
        "por_grupo": {"GS": {"Sí": 120, "No vota": 1}, "GMx": {"Sí": 8, "No": 1}},
        "por_lista": {"GS": {"PSOE": {"Sí": 100, "No vota": 1}, "PSC": {"Sí": 20}},
                      "GMx": {"BNG": {"Sí": 1}, "VOX": {"No": 1}, "SUMAR": {"Sí": 7}}},
        "nombres_grupo": {"GS": "Grupo Parlamentario Socialista", "GMx": "Grupo Parlamentario Mixto"},
    },
    "tramitacion": {"fecha": "2026-09-16", "resultado": "se tramita como proyecto de ley",
                    "totales": {"afavor": 345, "enContra": 0}},
}


def test_listas_divididas_solo_cuando_votan_distinto():
    assert not exportar.listas_divididas({"PSOE": {"Sí": 100, "No vota": 1}, "PSC": {"Sí": 20}})
    assert exportar.listas_divididas({"BNG": {"Sí": 1}, "VOX": {"No": 1}})
    assert not exportar.listas_divididas({"SUMAR": {"Sí": 23}})


def test_votacion_para_web_es_agregada_y_con_nombres_cortos():
    web = exportar.votacion_para_web(REGISTRO)
    grupos = {g["codigo"]: g for g in web["convalidacion"]["grupos"]}
    assert grupos["GS"]["nombre"] == "PSOE" and grupos["GS"]["por_lista"] is None
    assert grupos["GMx"]["nombre"] == "Mixto" and grupos["GMx"]["por_lista"]["VOX"] == {"No": 1}
    assert web["tramitacion"]["resultado"] == "se tramita como proyecto de ley"


def test_enlazar_votaciones_al_rdl_y_a_su_resolucion_de_convalidacion():
    normas = [
        {"id": "BOE-A-2026-18429", "rango": "Real Decreto-ley", "numero_oficial": "22/2026", "titulo": "Real Decreto-ley 22/2026…"},
        {"id": "BOE-A-2026-19420", "rango": "Resolución",
         "titulo": "Resolución por la que se ordena la publicación del Acuerdo de convalidación del Real Decreto-ley 22/2026, de 1 de septiembre."},
        {"id": "otra", "rango": "Orden", "titulo": "Orden cualquiera"},
    ]
    exportar.enlazar_votaciones(normas, {"BOE-A-2026-18429": REGISTRO})
    assert normas[0]["congreso"]["rdl"] == "22/2026" and normas[1]["congreso"]["rdl"] == "22/2026"
    assert "congreso" not in normas[2]


def test_diputacion_permanente_sale_de_la_legislatura_sin_cifras():
    normas = [{"id": "BOE-A-2026-23000", "rango": "Real Decreto-ley", "numero_oficial": "30/2026", "titulo": "Real Decreto-ley 30/2026…",
               "ambito": "Estatal"},
              {"id": "BOE-A-2026-23001", "rango": "Real Decreto-ley", "numero_oficial": "37/2026", "titulo": "Real Decreto-ley 37/2026…",
               "ambito": "Estatal"}]
    sin_datos = {"x": {"rdl": "30/2026", "estado": "sin datos"}, "y": {"rdl": "37/2026", "estado": "pendiente de votación"}}
    legislatura = {"decretos_ley": [
        {"rdl": "30/2026", "organo": "Diputación Permanente", "resultado": "convalidado", "publicado_boe": "2026-11-20"},
        {"rdl": "37/2026", "resultado": "sin votación publicada"}]}
    exportar.enlazar_votaciones(normas, sin_datos, legislatura)
    c = normas[0]["congreso"]
    assert c["estado"] == "convalidado" and c["organo"] == "Diputación Permanente" and "convalidacion" not in c
    assert "20 de noviembre de 2026" in c["nota"]
    assert normas[1]["congreso"]["estado"] == "pendiente de votación"
    exportar.asignar_decision(normas)
    assert [n["decision"] for n in normas] == ["votada", "pendiente"]


def test_votaciones_y_pieza_de_la_semana():
    normas = [{"id": "BOE-A-2026-19420", "congreso": {"rdl": "22/2026"}}]
    votaciones = exportar.votaciones_semana({"x": REGISTRO}, normas, "2026-09-14", "2026-09-19")
    assert [v["rdl"] for v in votaciones] == ["22/2026"] and votaciones[0]["ids"] == ["BOE-A-2026-19420"]
    assert exportar.votaciones_semana({"x": REGISTRO}, normas, "2026-09-21", "2026-09-26") == []
    pieza = exportar.pieza_votaciones(votaciones, normas)
    assert pieza["cifra"] == 1 and pieza["texto"].startswith("real decreto-ley votado en el Pleno del Congreso (1 convalidado)")
    assert pieza["otras"] == []  # publicado esta misma semana: va en «ids»
    # Votado esta semana pero publicado antes: enlace a su ficha.
    otra = exportar.pieza_votaciones(votaciones, [])
    assert otra["ids"] == [] and otra["otras"][0]["id"] == "BOE-A-2026-19420" and otra["otras"][0]["rdl"] == "22/2026"


# ---------- Archivos partidos para la web ----------

def _datos_partir():
    normas = [
        {"id": "A", "semana": "2026-S47", "fecha": "2026-11-20", "titular": "a", "titulo": "A", "preambulo": {"parrafos": ["uno", "dos", "tres"], "recortado": False},
         "cambios": [{"norma": "B", "bloques": [{"titulo": "Art. 1"}, {"titulo": "Art. 2"}]}, {"norma": "C", "bloques": []}],
         "cambios_recibidos": []},
        {"id": "B", "semana": "2026-S46", "fecha": "2026-11-13", "titular": "b", "titulo": "B", "preambulo": None, "cambios": None,
         "cambios_recibidos": [{"por": "A", "bloques": [{"titulo": "Art. 1"}]}]},
    ]
    ediciones = [{"id": "2026-S47", "etiqueta": "x", "desde": "2026-11-16", "hasta": "2026-11-21", "en_curso": False,
                  "resumen": {"frase": "f47"}, "piezas": [], "seguimiento": []},
                 {"id": "2026-S46", "etiqueta": "y", "desde": "2026-11-09", "hasta": "2026-11-14", "en_curso": False,
                  "resumen": {"frase": "f46"}, "piezas": [], "seguimiento": []}]
    dias = [{"fecha": "2026-11-13", "recuento": {"I": 1}}, {"fecha": "2026-11-20", "recuento": {"I": 2}},
            {"fecha": "2026-11-21", "recuento": {"I": 0}}]
    return {"generado": "g", "temas": [], "dias": dias, "ediciones": ediciones, "normas": normas}


def test_partir_separa_indice_semanas_y_detalle():
    archivos = exportar.partir(_datos_partir())
    assert set(archivos) == {"indice.json", "buscar.json", "etiquetas.json", "semanas/2026-S47.json", "semanas/2026-S46.json",
                             "normas/A.json", "normas/B.json", "feed.xml"}
    indice = archivos["indice.json"]
    assert "normas" not in indice and indice["num_normas"] == 2
    # El índice no crece con el detalle de cada semana: ni recuentos por día ni mapa norma → semana.
    assert "dias" not in indice and "semana_de_norma" not in indice
    assert indice["ediciones"][0] == {"id": "2026-S47", "etiqueta": "x", "desde": "2026-11-16", "hasta": "2026-11-21",
                                      "en_curso": False, "archivo": "semanas/2026-S47.json", "num_normas": 1, "dias_con_datos": 2}
    semana = archivos["semanas/2026-S47.json"]
    assert semana["edicion"] == {"resumen": {"frase": "f47"}, "piezas": [], "seguimiento": []}
    assert [d["fecha"] for d in semana["dias"]] == ["2026-11-20", "2026-11-21"]


def test_semana_sin_antes_y_despues_y_con_el_primer_parrafo():
    a = exportar.partir(_datos_partir())["semanas/2026-S47.json"]["normas"][0]
    assert "cambios" not in a and "cambios_recibidos" not in a
    assert a["preambulo"]["parrafos"] == ["uno"] and a["preambulo"]["total_parrafos"] == 3
    assert a["resumen_cambios"] == {"normas": 1, "articulos": 2, "recibidos": 0}


def test_detalle_lleva_preambulo_completo_y_cambios():
    archivos = exportar.partir(_datos_partir())
    assert archivos["normas/A.json"]["preambulo"]["parrafos"] == ["uno", "dos", "tres"]
    assert archivos["normas/B.json"] == {"id": "B", "preambulo": None, "cambios": [],
                                         "cambios_recibidos": [{"por": "A", "bloques": [{"titulo": "Art. 1"}]}],
                                         "textos_oficiales": {}, "creditos": [], "competencias": None}


def test_textos_oficiales_van_en_el_detalle_no_en_la_semana():
    datos = _datos_partir()
    competencia = {"parrafo": 9, "texto": "Este real decreto se dicta al amparo del artículo 149.1.13.ª", "articulos": ["149.1.13.ª"]}
    datos["normas"][0]["textos_oficiales"] = {"competencia": competencia}
    archivos = exportar.partir(datos)
    assert archivos["normas/A.json"]["textos_oficiales"] == {"competencia": competencia}
    semana = next(v for k, v in archivos.items() if k.startswith("semanas/"))
    assert all("textos_oficiales" not in n for n in semana["normas"])


def test_creditos_van_en_el_detalle_no_en_la_semana():
    datos = _datos_partir()
    credito = {"tipo": "Crédito extraordinario", "parrafo": 12,
               "texto": "Se concede un crédito extraordinario en el presupuesto de la sección 17 por importe de 1.000 euros."}
    datos["normas"][0]["creditos"] = [credito]
    archivos = exportar.partir(datos)
    assert archivos["normas/A.json"]["creditos"] == [credito]
    assert archivos["normas/B.json"]["creditos"] == []
    semana = next(v for k, v in archivos.items() if k.startswith("semanas/"))
    assert all("creditos" not in n for n in semana["normas"])


def test_norma_para_web_lleva_creditos():
    n = {"id": "A", "fecha_publicacion": "2026-04-01", "titulo": "Real Decreto-ley 9/2026",
         "creditos": [{"tipo": "Suplemento de crédito", "parrafo": 3, "texto": "Se conceden suplementos de crédito."}]}
    assert exportar.norma_para_web(n)["creditos"] == n["creditos"]
    assert exportar.norma_para_web({**n, "creditos": None})["creditos"] == []


def test_escribir_borra_lo_que_ya_no_existe(tmp_path):
    carpeta = tmp_path / "datos"
    (carpeta / "semanas").mkdir(parents=True)
    (carpeta / "semanas" / "vieja.json").write_text("{}", encoding="utf-8")
    exportar.escribir({"indice.json": {"a": "ñ"}}, carpeta)
    assert not (carpeta / "semanas" / "vieja.json").exists()
    assert json.loads((carpeta / "indice.json").read_text(encoding="utf-8")) == {"a": "ñ"}


def test_norma_para_web_lleva_titular_corto_y_conserva_el_largo_en_la_ficha():
    largo = ("Se modifica la Orden DEF/1363/2016, de 28 de julio, por la que se regulan la jornada y el "
             "régimen de horario habitual en el lugar de destino de los miembros de las Fuerzas Armadas.")
    n = exportar.norma_para_web({"id": "BOE-A-2026-00001", "fecha_publicacion": "2026-11-20", "titulo": "T",
                                 "ficha": {"estado": "pendiente", "titulo_llano": largo}})
    assert n["titular"].startswith("Se modifica la Orden por la que se regulan la jornada")
    assert n["ficha"]["titulo_llano"] == largo


# ---------- Seguimiento: qué pasa después con normas ya publicadas ----------

def _legislatura(*decretos):
    return {"decretos_ley": list(decretos)}


def test_seguimiento_recoge_votaciones_posteriores_aunque_sean_de_la_misma_semana():
    rdl = {"rdl": "26/2026", "organo": "Pleno", "resultado": "derogado", "fecha": "2026-10-02", "afavor": 172,
           "enContra": 178, "empate": False, "fecha_publicacion": "2026-09-30", "id_boe": "BOE-A-2026-20384",
           "titular": "Medidas para la vivienda."}
    s = exportar.seguimiento_semanas([], _legislatura(rdl))
    [h] = s["2026-S40"]
    assert h["etiqueta"] == "Derogado" and h["publicada"] == "2026-09-30" and not h["en_web"]
    assert h["texto"] == "El Congreso derogó el Real Decreto-ley 26/2026: 172 sí, 178 no."


def test_seguimiento_no_cuenta_lo_votado_el_mismo_dia_ni_lo_que_no_tiene_fecha():
    mismo_dia = {"rdl": "1/2026", "organo": "Pleno", "resultado": "convalidado", "fecha": "2026-09-30", "afavor": 1,
                 "enContra": 0, "fecha_publicacion": "2026-09-30", "id_boe": "X"}
    pendiente = {"rdl": "2/2026", "resultado": "sin votación publicada"}
    assert exportar.seguimiento_semanas([], _legislatura(mismo_dia, pendiente)) == {}


def test_seguimiento_de_la_diputacion_permanente_usa_la_fecha_del_acuerdo_en_el_boe():
    rdl = {"rdl": "30/2026", "organo": "Diputación Permanente", "resultado": "convalidado", "publicado_boe": "2026-11-20",
           "fecha_publicacion": "2026-10-14", "id_boe": "BOE-A-2026-21318", "titular": "Apoyo financiero."}
    [h] = exportar.seguimiento_semanas([], _legislatura(rdl))["2026-S47"]
    assert h["texto"].startswith("La Diputación Permanente del Congreso convalidó")


def test_seguimiento_con_la_vida_de_la_norma_sin_repetir_lo_que_ya_cuenta_la_votacion():
    rdl_votado = {"rdl": "21/2026", "organo": "Pleno", "resultado": "derogado", "fecha": "2026-09-16", "afavor": 155,
                  "enContra": 179, "fecha_publicacion": "2026-08-26", "id_boe": "BOE-A-2026-18148", "titular": "Grupos de interés."}
    norma_rdl = {"id": "BOE-A-2026-18148", "fecha": "2026-08-26", "rango": "Real Decreto-ley", "numero_oficial": "21/2026",
                 "titulo": "T", "titular": "Grupos de interés.", "vida": {"despues": [
                     {"relacion": "Se deroga", "texto": "por Resolución de 16 de septiembre de 2026", "fecha": "2026-09-18"},
                     {"relacion": "Se deja sin efecto", "texto": "la relación con la disposición final", "fecha": "2026-09-18"}]}}
    otra = {"id": "BOE-A-2026-18000", "fecha": "2026-08-26", "rango": "Real Decreto", "titulo": "T2", "titular": "Ceuta.",
            "vida": {"despues": [
                {"relacion": "Se modifica", "texto": "el anexo I, por Real Decreto 761/2026", "fecha": "2026-09-30", "id": "BOE-A-2026-20500"},
                {"relacion": "Corrección de errores", "texto": "en BOE núm. 250", "fecha": "2026-09-30"}]}}
    s = exportar.seguimiento_semanas([norma_rdl, otra], _legislatura(rdl_votado))
    assert [h["etiqueta"] for h in s["2026-S38"]] == ["Derogado"]  # la resolución y lo «sin efecto» no se repiten
    [h] = s["2026-S40"]  # la corrección de errores no cuenta
    assert h["etiqueta"] == "Modificada" and h["en_web"] and h["por"] == "BOE-A-2026-20500"


def test_seguimiento_decide_por_el_codigo_del_boe_y_recoge_las_nulidades():
    def hecho(relacion, texto="por otra", fecha="2026-09-30", id="BOE-A-2026-1", **mas):
        return {"relacion": relacion, "texto": texto, "fecha": fecha, "id": id, **mas}

    def seguimiento(*hechos):
        norma = {"id": "BOE-A-2025-1", "fecha": "2025-01-02", "rango": "Real Decreto", "titulo": "T",
                 "vida": {"despues": list(hechos)}}
        return [h["etiqueta"] for h in exportar.seguimiento_semanas([norma], None).get("2026-S40", [])]

    assert seguimiento(hecho("Se deroga")) == ["Derogada"]
    assert seguimiento(hecho("Se deroga parcialmente")) == ["Derogación (total o parcial)"]
    assert seguimiento(hecho("Se anula")) == ["Anulación (total o parcial)"]
    assert seguimiento(hecho("Se suspende")) == ["Suspensión (total o parcial)"]
    assert seguimiento(hecho("Texto que cambie el BOE", codigo="270")) == ["Modificada"]
    assert seguimiento(hecho("Se declara", "la nulidad del art. 1", codigo="470")) == ["Nulidad (total o parcial)"]
    assert seguimiento(hecho("Se declara", "en el Recurso 1/2025, la inconstitucionalidad del art. 1 y la "
                                           "inconstitucionalidad y nulidad del art. 2")) == ["Nulidad (total o parcial)"]
    assert seguimiento(hecho("Se declara", "en la Cuestión 2/2025, la inconstitucionalidad del art. 1")) == ["Inconstitucionalidad"]
    # Ni la desestimación o la suspensión, ni lo que no tiene fecha, ni «la vigencia» (480).
    assert seguimiento(hecho("Se declara", "en el Recurso 1/2025, su desestimación"),
                       hecho("Se declara", "la suspensión cautelar del art. 1"),
                       hecho("Se declara", "la nulidad del art. 1", fecha=None),
                       hecho("Se declara la vigencia", "la nulidad")) == []
    # La misma sentencia anotada dos veces cuenta una.
    assert seguimiento(hecho("Se declara", "la nulidad del art. 1"), hecho("Se declara", "la nulidad del art. 2")) == [
        "Nulidad (total o parcial)"]


def test_indice_de_busqueda_es_ligero_y_va_de_reciente_a_antiguo():
    datos = {"generado": "g", "temas": ["Vivienda", "Salud"], "normas": [
        {"id": "A", "fecha": "2026-11-17", "titular": "Alquiler de vivienda", "titulo": "largo", "tema": "Salud", "impacto": "Directo", "numero_oficial": "33/2020"},
        {"id": "B", "fecha": "2026-11-20", "titular": None, "titulo": "Solo título", "tema": "Otro", "impacto": "Técnico"},
    ]}
    b = exportar.indice_busqueda(datos)
    assert b["normas"] == [["B", "2026-11-20", "Solo título", -1, "Técnico", None],
                           ["A", "2026-11-17", "Alquiler de vivienda", 1, "Directo", "33/2020"]]


def test_decision_separa_lo_que_se_vota_de_lo_que_decide_el_gobierno():
    d = exportar.decision_de
    assert d({"rango": "Real Decreto-ley", "ambito": "Estatal", "congreso": {"estado": "convalidado"}}) == "votada"
    assert d({"rango": "Real Decreto-ley", "ambito": "Estatal", "congreso": {"estado": "derogado"}}) == "votada"
    assert d({"rango": "Real Decreto-ley", "ambito": "Estatal", "congreso": {"estado": "pendiente de votación"}}) == "pendiente"
    assert d({"rango": "Real Decreto-ley", "ambito": "Estatal", "congreso": {"estado": "sin datos"}}) == "pendiente"
    assert d({"rango": "Real Decreto-ley", "ambito": "Estatal"}) == "pendiente"
    assert d({"rango": "Resolución", "ambito": "Estatal", "congreso": {"convalidacion": {"resultado": "convalidado"}}}) == "votada"
    assert d({"rango": "Ley", "ambito": "Estatal"}) == "votada"
    assert d({"rango": "Ley Orgánica", "ambito": "Estatal"}) == "votada"
    for rango in ("Real Decreto", "Orden", "Resolución", "Circular"):
        assert d({"rango": rango, "ambito": "Estatal"}) == "gobierno"
    assert d({"rango": "Ley", "ambito": "Cataluña"}) == "autonomica"
    assert d({"rango": "Decreto", "ambito": "Extremadura"}) == "autonomica"
    assert d({"rango": "Sentencia", "ambito": "Estatal"}) == "tribunal"
    assert d({"rango": "Acuerdo Internacional", "ambito": "Estatal"}) == "otra"
    assert d({"rango": "Corrección (errores o erratas)", "ambito": "Estatal"}) == "otra"
    assert d({"rango": None, "ambito": None}) == "otra"
    assert set(map(exportar.decision_de, [{"rango": "Ley", "ambito": "Estatal"}])) <= set(exportar.DECISIONES)


def test_canal_rss_valido_con_las_ultimas_normas_y_texto_oficial():
    import xml.etree.ElementTree as ET
    normas = [
        {"id": "BOE-A-2026-00002", "fecha": "2026-11-23", "titular": "Se fija el salario <mínimo> & más", "titulo": "Real Decreto 1/2026…",
         "tema": "Trabajo y empleo", "textos_oficiales": {"objeto": {"parrafo": 5, "texto": "Este real decreto tiene por objeto fijar el salario."}}},
        {"id": "BOE-A-2026-00001", "fecha": "2026-11-20", "titular": "Otra norma", "titulo": "Orden X", "tema": None},
    ]
    canal = ET.fromstring(exportar.canal_rss({"normas": normas}, maximo=5))
    items = canal.findall(".//item")
    assert [i.findtext("guid") for i in items] == ["BOE-A-2026-00002", "BOE-A-2026-00001"]
    assert items[0].findtext("title") == "Se fija el salario <mínimo> & más"  # escapado y leído bien
    assert items[0].findtext("link") == exportar.URL_WEB + "#BOE-A-2026-00002"
    assert "«Este real decreto tiene por objeto fijar el salario.»" in items[0].findtext("description")
    assert items[1].findtext("description").startswith("Título oficial: Orden X")
    assert items[0].findtext("pubDate") == "Mon, 23 Nov 2026 00:00:00 +0000"
    assert len(ET.fromstring(exportar.canal_rss({"normas": normas}, maximo=1)).findall(".//item")) == 1


def test_discrepancia_de_la_legislatura_corrige_la_votacion_por_grupos():
    convalidaciones = {"x": {"rdl": "8/2023", "estado": "derogado", "convalidacion": {"resultado": "derogado"}}}
    legislatura = {"decretos_ley": [{"rdl": "8/2023", "resultado": "convalidado", "discrepancia": "Los datos abiertos…"}]}
    r = exportar.corregir_con_legislatura(convalidaciones, legislatura)["x"]
    assert r["estado"] == r["convalidacion"]["resultado"] == "convalidado" and r["discrepancia"].startswith("Los datos")


def test_renovaciones_del_tc_van_en_su_archivo_sin_fichas_ni_nombres(tmp_path):
    assert exportar.leer_tc_renovaciones(tmp_path) is None
    fila = {"fecha": "2013-06-12", "tipo": "renovacion", "reelegidos_mismo_dia": 0, "entran_nuevos": 4,
            "entran": {"n": 4, "por_organo": {"CGPJ": 2, "Gobierno": 2}, "fichas": [1, 2, 3, 4]},
            "salen": {"n": 4, "por_organo": {"Senado": 4}, "fichas": [5, 6, 7, 8], "decretos": ["BOE-A-2013-1"]}}
    (tmp_path / "tc_renovaciones.json").write_text(json.dumps({"nota": "x", "renovaciones": [fila], "fichas_magistrado": {"1": {}}}), encoding="utf-8")
    r = exportar.leer_tc_renovaciones(tmp_path)
    assert r == {"renovaciones": [{"fecha": "2013-06-12", "tipo": "renovacion",
                                   "entran": {"n": 4, "por_organo": {"CGPJ": 2, "Gobierno": 2}}, "salen": {"n": 4}}]}
    archivos = exportar.partir({**_datos_partir(), "tc_renovaciones": r})
    assert archivos["tc_renovaciones.json"] == r and "tc_renovaciones" not in archivos["indice.json"]
    assert "tc_renovaciones.json" not in exportar.partir(_datos_partir())


def test_renovaciones_de_instituciones_van_en_su_archivo(tmp_path):
    assert exportar.leer_renovaciones_instituciones(tmp_path) is None
    d = {"desde": "2012-01-01", "instituciones": [{"clave": "x", "eventos": []}]}
    (tmp_path / "renovaciones_instituciones.json").write_text(json.dumps(d), encoding="utf-8")
    r = exportar.leer_renovaciones_instituciones(tmp_path)
    assert r == d
    archivos = exportar.partir({**_datos_partir(), "renovaciones_instituciones": r})
    assert archivos["renovaciones_instituciones.json"] == r and "renovaciones_instituciones" not in archivos["indice.json"]
    assert "renovaciones_instituciones.json" not in exportar.partir(_datos_partir())


def test_presupuestos_van_en_su_archivo_y_no_en_el_indice(tmp_path):
    datos = {**_datos_partir(), "presupuestos": {"edicion": "2025-P", "unidad": "millones de euros"}}
    archivos = exportar.partir(datos)
    assert archivos["presupuestos.json"]["edicion"] == "2025-P" and "presupuestos" not in archivos["indice.json"]
    assert "presupuestos.json" not in exportar.partir(_datos_partir())
    assert exportar.leer_presupuestos(tmp_path) is None
    (tmp_path / "hacienda").mkdir()
    (tmp_path / "hacienda" / "presupuestos.json").write_text(
        '{"edicion": "2025-P", "fuente": {"organismo": "SEPG", "pagina": "https://www.sepg.pap.hacienda.gob.es/"}}', encoding="utf-8")
    assert exportar.leer_presupuestos(tmp_path) == {"edicion": "2025-P", "fuente": {"organismo": "SEPG"}}


def test_cifras_portada_resume_el_informe_sin_cargarlo_entero():
    inf = {"desde": "2023-08-17", "hasta": "2026-11-28",
           "categorias": [{"clave": "cortes", "n": 36}, {"clave": "rdl", "n": 76}, {"clave": "rd", "n": 1071}],
           "sin_presupuestos": {"leyes": [], "rdl": 76},
           "tramitados_como_ley": {"n": 43, "resultados": {"Caducado": 43}},
           "sentencias_tc": {"sentencias": 124, "resultados": {"nulidad": 68, "desestima": 65}}}
    c = exportar.cifras_portada(inf)
    assert c == {"desde": "2023-08-17", "hasta": "2026-11-28", "leyes": 36, "rdl": 76, "rd": 1071,
                 "leyes_presupuestos": 0, "tramitados": {"n": 43, "caducados": 43},
                 "sentencias_tc": {"sentencias": 124, "nulidad": 68}}
    # Sin bloque de Presupuestos no se afirma «ninguna ley de Presupuestos».
    assert exportar.cifras_portada({})["leyes_presupuestos"] is None


def test_enlazar_correcciones_une_correccion_y_norma_corregida():
    original = {"id": "BOE-A-2023-1", "fecha": "2023-09-18", "titular": "Acuerdo"}
    correccion = {"id": "BOE-A-2023-2", "fecha": "2023-10-10",
                  "corrige": [{"id": "BOE-A-2023-1", "relacion": "Corrección de errores", "texto": "del Acuerdo"}]}
    fuera = {"id": "BOE-A-2023-3", "fecha": "2023-10-11",
             "corrige": [{"id": "BOE-A-2019-9", "relacion": "Corrección de erratas", "texto": "de la Ley 1/2019"}]}
    exportar.enlazar_correcciones([original, correccion, fuera])
    assert correccion["corrige"][0]["fecha"] == "2023-09-18" and correccion["corrige"][0]["titular"] == "Acuerdo"
    assert original["corregida_por"] == [{"id": "BOE-A-2023-2", "fecha": "2023-10-10", "relacion": "Corrección de errores"}]
    # La corregida de fuera de nuestros datos solo lleva lo que dice el BOE.
    assert "fecha" not in fuera["corrige"][0]


def test_vigencia_desde_frase_solo_en_los_casos_sin_interpretacion():
    boe = "de su publicación en el «Boletín Oficial del Estado»."
    assert exportar.vigencia_desde_frase(f"Este real decreto entrará en vigor el día siguiente al {boe}", "2026-11-28")["fecha"] == "2026-11-29"
    assert exportar.vigencia_desde_frase(f"La presente resolución entrará en vigor el mismo día {boe}", "2026-11-28")["fecha"] == "2026-11-28"
    # Fecha escrita, con los espacios de no separación del BOE.
    escrita = exportar.vigencia_desde_frase("La presente orden entrará en vigor el\xa01 de enero de\xa02025 y mantendrá su vigencia", "2024-12-20")
    assert escrita == {"fecha": "2025-01-01", "regla": "fecha_escrita",
                       "frase": "La presente orden entrará en vigor el 1 de enero de 2025 y mantendrá su vigencia"}
    # No se calcula: excepciones, apartados, plazos, «efectos» o un diario autonómico.
    for frase in (f"Entrará en vigor el día siguiente al {boe[:-1]}, salvo el artículo 3, que entrará en vigor el 1 de enero de 2027.",
                  f"1. El presente decreto-ley entrará en vigor el día siguiente al {boe}",
                  f"Esta resolución entrará en vigor a los ocho días hábiles contados a partir {boe}",
                  "El real decreto entrará en vigor el 1 de enero de 2023, si bien surtirá efectos a partir de otra fecha.",
                  "La presente ley entrará en vigor el día siguiente al de su publicación en el «Boletín Oficial de Aragón»."):
        assert exportar.vigencia_desde_frase(frase, "2026-01-10") is None, frase


def test_vigencia_desde_frase_primer_dia_del_mes_siguiente():
    boe = "al de su publicación en el «Boletín Oficial del Estado»"
    orden = f"La presente orden entrará en vigor el día primero del mes siguiente {boe}."
    assert exportar.vigencia_desde_frase(orden, "2025-05-07") == {"fecha": "2025-06-01", "regla": "mes_siguiente", "frase": orden}
    primer = f"La presente orden entrará en vigor el primer día del mes siguiente {boe}."
    assert exportar.vigencia_desde_frase(primer, "2023-12-28")["fecha"] == "2024-01-01"  # diciembre pasa de año
    assert exportar.vigencia_desde_frase(primer, "2024-11-30")["fecha"] == "2024-12-01"
    # No se calcula: salvedades, varias fechas u otro boletín.
    for frase in (f"{orden} No obstante lo anterior, el artículo 2 entrará en vigor el 1 de enero de 2027.",
                  f"{orden} Los artículos 2 y 3 entrarán en vigor a los veinte días.",
                  f"{orden} El artículo 2 será aplicable desde el 1 de enero de 2027.",
                  f"{orden} El artículo 2 será aplicable desde el 1.º de enero.",
                  f"{orden} El artículo 2 será aplicable desde el uno de enero.",
                  f"{orden} El artículo 2 será aplicable desde el primero de enero.",
                  f"{orden} El artículo 2 lo hará a los seis meses.",
                  f"{orden[:-1]}, y el artículo 2 lo hará a los seis meses.",
                  f"El artículo 2 lo hará a los seis meses y el resto entrará en vigor el primer día del mes siguiente {boe}.",
                  "Lo dispuesto en esta ley entrará en vigor el primer día del mes siguiente al de su publicación en el "
                  "«Boletín Oficial de la Comunidad de Madrid».",
                  "El presente decreto-ley entrará en vigor el mismo día de su publicación en el «Boletín Oficial de Canarias», "
                  "con efectos desde el día 1 de octubre de 2024."):
        assert exportar.vigencia_desde_frase(frase, "2025-05-07") is None, frase


def test_competencias_van_en_el_detalle_y_no_en_la_semana():
    competencias = {"a_quien": {"valor": "general", "texto": "A quien esté en la situación que regula", "motivo": "m"},
                    "quien_aplica": {"valor": "estado", "texto": "El Estado", "motivo": "m"}}
    n = {"id": "A", "competencias": competencias, "preambulo": None}
    assert "competencias" not in exportar.norma_ligera(n)
    assert exportar.norma_detalle(n)["competencias"] == competencias


# ---------- Lo que la norma encarga ----------

def _escribir_encargos(carpeta, candidatas, revision):
    (carpeta / "encargos_candidatos.json").write_text(json.dumps(candidatas), encoding="utf-8")
    (carpeta / "encargos_revisados.json").write_text(json.dumps({"revision": revision}), encoding="utf-8")


def _candidata(clave, id_norma="L"):
    return {"clave": clave, "id_norma": id_norma, "tipo": "plazo", "lugar": "Disposición final primera", "frase": clave}


def test_leer_encargos_une_por_clave_solo_los_aceptados(tmp_path, capsys):
    _escribir_encargos(tmp_path, [_candidata("a"), _candidata("b"), _candidata("c", "M")],
                       [{"clave": "a", "decision": "si"}, {"clave": "b", "decision": "no"},
                        {"clave": "c", "decision": "si", "revisada": False}, {"clave": "perdida", "decision": "si"}])
    encargos = exportar.leer_encargos(tmp_path)
    assert [e["frase"] for e in encargos["L"]] == ["a"] and [e["frase"] for e in encargos["M"]] == ["c"]
    assert encargos["L"][0]["lugar"] == "Disposición final primera" and "clave" not in encargos["L"][0]
    salida = capsys.readouterr().out
    assert "clave perdida" in salida and salida.count("Aviso") == 1


def test_leer_encargos_pasa_los_apartados_solo_si_los_hay(tmp_path):
    _escribir_encargos(tmp_path, [{**_candidata("a"), "apartados": ["a) Un plan."]}, _candidata("b")],
                       [{"clave": "a", "decision": "si"}, {"clave": "b", "decision": "si"}])
    con, sin = exportar.leer_encargos(tmp_path)["L"]
    assert con["apartados"] == ["a) Un plan."] and "apartados" not in sin


def test_leer_encargos_sin_archivos_no_falla_ni_escribe(tmp_path):
    assert exportar.leer_encargos(tmp_path) == {}
    (tmp_path / "encargos_candidatos.json").write_text("[]", encoding="utf-8")
    assert exportar.leer_encargos(tmp_path) == {}  # falta la revisión
    n = {"id": "L", "fecha": "2024-01-01", "titulo": "Ley 1/2024, de 1 de enero, de algo."}
    exportar.enlazar_encargos([n], {})
    assert set(n) == {"id", "fecha", "titulo"}


def _cita(titulo_ley, texto, otros=()):
    return bool(exportar.re.search(exportar.patron_cita(titulo_ley, otros), texto, exportar.re.IGNORECASE))


def test_la_cita_no_confunde_rango_numero_ni_fecha():
    ley = "Ley 1/2026, de 3 de febrero, de algo."
    assert _cita(ley, "conforme a la Ley 1/2026, de 3 de febrero, de algo")
    assert not _cita(ley, "el Real Decreto-ley 1/2026, de 3 de febrero")
    assert not _cita(ley, "el Real Decreto ley 1/2026, de 3 de febrero")
    assert not _cita(ley, "el Decreto ley 1/2026, de 3 de febrero")  # autonómico, sin guion
    assert not _cita(ley, "la Ley Orgánica 1/2026, de 3 de febrero")
    assert not _cita(ley, "la Ley 11/2026, de 3 de febrero")
    assert not _cita(ley, "la Ley 1/2026, de 13 de febrero")
    assert not _cita(ley, "la Ley 1/2026, de 3 de marzo")
    assert _cita("Real Decreto-ley 1/2026, de 3 de febrero, de algo.", "el real decreto-ley 1/2026, de 3 de febrero")
    assert _cita("Ley Orgánica 1/2026, de\xa03 de febrero, de algo.", "la Ley Orgánica 1/2026, de 3 de febrero")
    assert exportar.patron_cita("Real Decreto 5/2026, de 3 de febrero, por el que algo.") is None


_LEY_7_2024 = ("Ley 7/2024, de 20 de diciembre, por la que se establecen un Impuesto Complementario para garantizar "
               "un nivel mínimo global de imposición, y se modifican otras normas tributarias.")
_ASTURIAS_7_2024 = "Ley 7/2024, de 20 de diciembre, de Proyectos de Interés Estratégico."


def test_la_cita_distingue_leyes_con_el_mismo_numero_y_fecha():
    otros = [_ASTURIAS_7_2024]
    for verbo in ("establecen", "establece"):
        assert _cita(_LEY_7_2024, f"la Ley 7/2024, de 20 de diciembre, por la que se {verbo} un Impuesto Complementario", otros)
    assert not _cita(_LEY_7_2024, "la Ley 7/2024, de 20 de diciembre, de Proyectos de Interés Estratégico", otros)
    assert not _cita(_LEY_7_2024, "la Ley 7/2024, de 20 de diciembre, de Adaptación Normativa de la Comunidad", otros)
    # Sin otra ley homónima en los datos basta con el número y la fecha.
    assert _cita(_LEY_7_2024, "la Ley 7/2024, de 20 de diciembre.")


def _con_titulo(id_norma, fecha, titulo, preambulo=None, **otros):
    return {"id": id_norma, "fecha": fecha, "titulo": titulo,
            "preambulo": {"parrafos": [preambulo], "recortado": False} if preambulo else None, **otros}


def test_enlazar_encargos_separa_desarrollo_y_cita_en_el_preambulo():
    cita = "Ley 7/2024, de 20 de diciembre"
    ley = _con_titulo("L", "2024-12-21", _LEY_7_2024)
    normas = [
        ley,
        _con_titulo("antes", "2024-01-01", f"Orden por la que se desarrolla la {cita}."),
        _con_titulo("mismo-dia", "2024-12-21", f"Orden por la que se desarrolla la {cita}."),
        _con_titulo("orden", "2025-03-14", "Orden HAC/242/2025, de 13 de marzo, por la que se aprueban los modelos y se desarrolla la "
               "disposición final décima sexta de la Ley 7/2024, de\xa020 de diciembre, por la que se establecen un Impuesto "
               "Complementario.", preambulo=f"La {cita}, por la que se establecen un Impuesto Complementario."),
        _con_titulo("preambulo", "2025-04-11", "Decreto Foral por el que algo.", titular="Algo foral",
               preambulo="La Ley 7/2024, de 20 de diciembre, por la que se establece un Impuesto Complementario, dispone."),
        _con_titulo("homonima", "2025-02-01", _ASTURIAS_7_2024),
        _con_titulo("de-la-homonima", "2025-05-01", "Providencia sobre un recurso.",
               preambulo="contra la Ley 7/2024, de 20 de diciembre, de Proyectos de Interés Estratégico"),
        _con_titulo("su-correccion", "2025-01-15", "Corrección de errores de la Ley 7/2024, de 20 de diciembre, por la que se "
               "establecen un Impuesto Complementario.", preambulo=f"En la {cita}, por la que se establecen un Impuesto Complementario."),
        _con_titulo("corrige", "2025-01-16", "Corrección.", corrige=[{"id": "L"}],
               preambulo=f"La {cita}, por la que se establecen un Impuesto Complementario."),
    ]
    exportar.enlazar_encargos(normas, {"L": [{"tipo": "plazo"}]})
    assert ley["encargos"] == [{"tipo": "plazo"}] and ley["encargos_corte"] == "2025-05-01"
    assert [d["id"] for d in ley["desarrollos"]] == ["orden"]
    assert ley["citas_preambulo"] == [{"id": "preambulo", "fecha": "2025-04-11", "titular": "Algo foral"}]
    assert all("desarrollos" not in n for n in normas if n is not ley)


def test_desarrollo_de_otra_cosa_no_cuenta_como_desarrollar_la_ley():
    ley = _con_titulo("L", "2024-11-06", "Real Decreto-ley 6/2024, de 5 de noviembre, por el que se adoptan medidas urgentes.")
    subvenciones = _con_titulo("S", "2026-07-16", "Real Decreto 590/2026, de 15 de julio, por el que se regula la concesión directa de "
                          "subvenciones para el desarrollo de las actuaciones de adaptación al riesgo de inundación en los "
                          "municipios incluidos en el anexo del Real Decreto-ley 6/2024, de 5 de noviembre.")
    otra = _con_titulo("O", "2025-01-01", "Real Decreto por el que se desarrolla el Reglamento previsto en el Real Decreto-ley 6/2024, de 5 de noviembre.")
    parcial = _con_titulo("P", "2025-02-01", "Orden de desarrollo parcial del artículo 5 del Real Decreto-ley 6/2024, de 5 de noviembre.")
    exportar.enlazar_encargos([ley, subvenciones, otra, parcial], {"L": [{"tipo": "habilitacion"}]})
    assert [d["id"] for d in ley["desarrollos"]] == ["P"] and ley["citas_preambulo"] == []


def test_encargos_van_en_el_detalle_y_solo_si_los_hay():
    n = {"id": "L", "preambulo": None, "encargos": [{"tipo": "plazo"}], "encargos_corte": "2026-12-07",
         "desarrollos": [], "citas_preambulo": []}
    assert not set(exportar.CAMPOS_ENCARGOS) & set(exportar.norma_ligera(n))
    detalle = exportar.norma_detalle(n)
    assert detalle["encargos"] == [{"tipo": "plazo"}] and detalle["desarrollos"] == []
    assert not set(exportar.CAMPOS_ENCARGOS) & set(exportar.norma_detalle({"id": "M"}))


def test_la_ficha_de_un_decreto_ley_recibe_su_estado_en_el_congreso_y_sus_encargos():
    # preguntaEncargos (app.js) junta la norma de la semana con su detalle para saber si se derogó.
    n = {"id": "R", "rango": "Real Decreto-ley", "preambulo": None, "congreso": {"estado": "derogado"}, "encargos": [{"tipo": "plazo"}]}
    ficha = {**exportar.norma_ligera(n), **exportar.norma_detalle(n)}
    assert ficha["rango"] == "Real Decreto-ley" and ficha["congreso"]["estado"] == "derogado" and ficha["encargos"] == [{"tipo": "plazo"}]


def test_resumen_encargos_sigue_las_reglas_de_la_ficha(tmp_path):
    def plazo(vence, sentido="maximo", **otros):
        return {"tipo": "plazo", "sentido": sentido, "vence": vence, **otros}

    def norma(id_norma, fecha, encargos, rango="Ley", **otros):
        return {"id": id_norma, "fecha": fecha, "rango": rango, "titulo": f"{rango} 1/2025, de algo.",
                "encargos": encargos, "encargos_corte": "2026-01-01", **otros}

    normas = [
        norma("B", "2025-02-01", [plazo("2025-06-01"), plazo("2027-01-01"), plazo(None), plazo(None, "a_partir_de"),
                                  plazo("2025-01-01", en_texto_modificado=True), {"tipo": "habilitacion"}],
              desarrollos=[{"id": "x"}]),
        norma("A", "2025-01-01", [{"tipo": "habilitacion"}, {"tipo": "habilitacion", "en_texto_modificado": True}]),
        norma("D", "2025-03-01", [plazo("2025-04-01")], "Real Decreto-ley", congreso={"estado": "derogado"}),
        norma("M", "2025-04-01", [plazo("2025-05-01", en_texto_modificado=True)]),
        {"id": "x", "fecha": "2026-01-01"},
    ]
    revisados = tmp_path / "encargos_revisados.json"
    assert exportar.resumen_encargos(normas, tmp_path) is None  # sin archivo
    revisados.write_text(json.dumps({"revision": []}), encoding="utf-8")
    assert exportar.resumen_encargos(normas, tmp_path) is None  # falta «analizadas»
    revisados.write_text(json.dumps({"analizadas": {"normas": 9, "hasta": "2025-12-01"}}), encoding="utf-8")
    assert exportar.resumen_encargos([], tmp_path) is None
    assert exportar.resumen_encargos(normas, tmp_path) == {
        "analizadas": 9, "hasta": "2025-12-01", "corte": "2026-01-01", "normas_con_plazo": 1, "plazos": 4,
        "maximos": 3, "con_fecha": 2, "pasadas": 1, "normas_pasadas": 1, "habilitaciones": 2,
        "habilitaciones_sin_revisar": 2, "normas_con_encargos": 2, "normas_con_desarrollos": 1,
        "filas": [{"id": "B", "nombre": "Ley 1/2025", "fecha": "2025-02-01", "plazos": 4, "con_fecha": 2, "pasadas": 1}]}


def test_resumen_encargos_avisa_si_analizadas_se_queda_atras_y_sin_plazos_no_sale(tmp_path, capsys):
    def norma(fecha, tipo):
        return {"id": "L", "fecha": fecha, "rango": "Ley", "titulo": "Ley 1/2025, de algo.",
                "encargos": [{"tipo": tipo}], "encargos_corte": "2026-01-01"}

    (tmp_path / "encargos_revisados.json").write_text(
        json.dumps({"analizadas": {"normas": 1, "hasta": "2025-06-01"}}), encoding="utf-8")
    assert exportar.resumen_encargos([norma("2025-06-01", "plazo")], tmp_path)
    assert capsys.readouterr().out == ""
    assert exportar.resumen_encargos([norma("2025-06-02", "plazo")], tmp_path)
    assert "actualiza «analizadas» en datos/encargos_revisados.json" in capsys.readouterr().out
    assert exportar.resumen_encargos([norma("2025-01-01", "habilitacion")], tmp_path) is None  # sin filas


def test_resumen_encargos_no_cuenta_lo_publicado_al_constituirse_las_nuevas_cortes(tmp_path):
    def norma(fecha):
        return {"id": fecha, "fecha": fecha, "rango": "Ley", "titulo": "Ley 1/2026, de algo.",
                "encargos": [{"tipo": "plazo", "sentido": "maximo"}], "encargos_corte": "2026-12-31"}

    (tmp_path / "encargos_revisados.json").write_text(
        json.dumps({"analizadas": {"normas": 1, "hasta": "2026-12-31"}}), encoding="utf-8")
    r = exportar.resumen_encargos([norma("2026-12-22"), norma("2026-12-23")], tmp_path)
    assert [f["id"] for f in r["filas"]] == ["2026-12-22"]
    for dia, cuantas in (("22", 1), ("23", 0)):  # y los desarrollos, igual
        ley = {**norma("2026-01-01"), "desarrollos": [{"id": "d", "fecha": f"2026-12-{dia}"}]}
        assert exportar.resumen_encargos([ley], tmp_path)["normas_con_desarrollos"] == cuantas


def test_partir_lleva_los_encargos_al_indice():
    resumen = {"plazos": 1, "filas": []}
    assert exportar.partir({**_datos_partir(), "encargos": resumen})["indice.json"]["encargos"] == resumen
    assert "encargos" not in exportar.partir(_datos_partir())["indice.json"]


def test_dinero_por_tema_suma_lo_mismo_que_las_etiquetas():
    temas = ["A", "B"]
    normas = [
        {"tema": "A", "etiquetas": {"d": "concede"}},
        {"tema": "A", "etiquetas": {"d": "nada"}},
        {"tema": "A", "etiquetas": None},
        {"tema": "B", "etiquetas": {"d": "recauda"}},
        {"tema": "B", "etiquetas": {"d": "recauda"}},
        {"tema": "otro", "etiquetas": {"d": "pagos"}},
    ]
    r = exportar.dinero_por_tema({"temas": temas, "normas": normas})
    assert r["columnas"] == ["concede", "recauda", "presupuesto", "pagos"]
    assert r["normas"] == 5
    por_tema = {f["tema"]: f for f in r["filas"]}
    assert por_tema["A"]["total"] == 3 and por_tema["A"]["celdas"]["concede"] == 1
    assert por_tema["B"]["celdas"]["recauda"] == 2
    con_dinero = sum(1 for n in normas[:5] if (n["etiquetas"] or {}).get("d") not in (None, "nada"))
    assert sum(sum(f["celdas"].values()) for f in r["filas"]) == con_dinero
