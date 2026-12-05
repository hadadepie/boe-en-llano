"""Prueba de concepto de la alerta democrática: lectura del BOE, reglas legales y estados (sin red)."""

from datetime import date

from alerta import decretos, indicadores, organos, reglas


def _resultado(titulo, ref):
    return (f'<li class="resultado-busqueda"><p class="linea-dem">Jefatura del Estado</p><p>{titulo}</p>'
            f'<a href="../buscar/doc.php?id={ref}">x</a></li>')


def test_cuenta_solo_los_titulos_que_son_el_decreto_ley_de_ese_anio():
    html = "".join([
        _resultado("Real Decreto-ley 1/2020, de 14 de enero, por el que…", "BOE-A-2020-1"),
        _resultado("Corrección de errores del Real Decreto-ley 1/2020, de 14 de enero", "BOE-A-2020-2"),
        _resultado("Orden de 3 de febrero de 2020 por la que se desarrolla el Real Decreto-ley 1/2020", "BOE-A-2020-3"),
        _resultado("Real Decreto-ley 3/2020, de 4 de febrero, de medidas…", "BOE-A-2020-4"),
        _resultado("Real Decreto-ley 39/2019, de 30 de diciembre, publicado en enero", "BOE-A-2020-5"),
    ])
    assert decretos.decretos_del_anio(html, 2020) == {1: "BOE-A-2020-1", 3: "BOE-A-2020-4"}
    assert decretos.decretos_del_anio(html, 2019) == {39: "BOE-A-2020-5"}


def test_renovacion_del_cgpj_exige_diez_vocales_de_cada_camara_el_mismo_dia():
    n = [{"fecha": "2013-11-29", "id": "A", "proponente": "Congreso", "vocales": 10},
         {"fecha": "2013-11-29", "id": "B", "proponente": "Senado", "vocales": 10},
         {"fecha": "2016-03-01", "id": "C", "proponente": "Congreso", "vocales": 1},
         {"fecha": "1994-11-04", "id": "D", "proponente": "Congreso", "vocales": None},
         {"fecha": "1994-11-04", "id": "E", "proponente": "Senado", "vocales": None}]
    assert organos.renovaciones_cgpj(n) == [{"fecha": "2013-11-29", "ids": ["A", "B"]}]


def test_renovacion_del_tc_agrupa_por_tercio_e_ignora_vacantes_y_proponente_desconocido():
    n = [{"fecha": "2013-06-12", "id": "G1", "proponente": "Gobierno"},
         {"fecha": "2013-06-12", "id": "C1", "proponente": "CGPJ"},
         {"fecha": "2014-03-17", "id": "S1", "proponente": "Senado"},
         {"fecha": "1992-07-02", "id": "X", "proponente": None},
         {"fecha": "1992-07-02", "id": "Y", "proponente": None}]
    assert organos.renovaciones_tc(n) == [{"tercio": "Gobierno y CGPJ", "fecha": "2013-06-12", "ids": ["G1", "C1"]}]


def test_retraso_del_tc_resta_el_retraso_al_mandato_desde_2010():
    """Senado: 1998, 2010 (tarde) y 2017. Con la LOTC 16.5 el mandato de 2010 acaba en 2016, no en 2019."""
    r = [{"tercio": "Senado", "fecha": "1998-12-16", "ids": ["a"]},
         {"tercio": "Senado", "fecha": "2010-12-29", "ids": ["b"]},
         {"tercio": "Senado", "fecha": "2017-03-10", "ids": ["c"]}]
    filas = organos.retrasos(r, 9, date(2026, 12, 5), clave="tercio", resta_retraso_desde=organos.LOTC_16_5)
    assert [(f["fin_mandato"], f["dias_retraso"]) for f in filas] == [
        ("2007-12-16", 1109), ("2016-12-16", 84), ("2025-12-16", 354)]
    assert filas[-1]["pendiente"] is True


def test_retraso_del_cgpj_cuenta_desde_el_nombramiento():
    r = [{"fecha": "2013-11-29", "ids": ["a"]}, {"fecha": "2024-07-24", "ids": ["b"]}]
    (fila,) = organos.retrasos(r, 5, date(2026, 12, 5))
    assert (fila["fin_mandato"], fila["dias_retraso"]) == ("2018-11-29", 2064)


def test_sentido_del_grupo_es_lo_que_voto_su_mayoria():
    assert reglas.sentido_del_grupo({"Sí": 118, "No vota": 2}) == "a favor"
    assert reglas.sentido_del_grupo({"No": 32, "Abstención": 1}) == "en contra"


def test_umbral_de_decretos_y_estado_general():
    assert indicadores.percentil_90(list(range(1, 11))) == 9.1
    serie = {"por_anio": [{"anio": a, "n": 10, "faltan": []} for a in range(1983, 2016)] +
             [{"anio": 2026, "n": 11, "faltan": []}]}
    i = indicadores.indicador_decretos(serie, date(2026, 12, 5))
    assert i["estado"] == "rojo" and "10,0" in i["umbral"]
    assert indicadores.estado_general([{"estado": "rojo"}, {"estado": "sin alerta"}]) == "vigilancia"
    assert indicadores.estado_general([{"estado": "rojo"}, {"estado": "rojo"}]) == "alerta"


def test_los_datos_de_la_alerta_no_guardan_nombres_de_personas():
    import json
    from pathlib import Path
    texto = Path("datos/alerta/organos.json").read_text(encoding="utf-8")
    assert " don " not in texto.lower() and " doña " not in texto.lower()
    assert all(set(n) == {"fecha", "id", "proponente"} for n in json.loads(texto)["tc"]["nombramientos"])
