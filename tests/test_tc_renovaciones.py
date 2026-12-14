"""Pruebas de boe.tc_renovaciones con fichas y Reales Decretos recortados (sin nombres reales, sin red)."""

import json
from pathlib import Path

import pytest

from boe import tc_renovaciones as tc
from tests.test_lector_decretos import P1_CESE, P1_NOMBRA, _sumario, _xml

LI = '<li><a target="_blank" href="{href}">{texto}</a><a class="readSpeakerPdf" href="x"><IMG/></a></li>'


def _ficha(items=(), cargo="Magistrado (2014-2017 y 2017)", organo="Senado", cabecera=True):
    cab = ""
    if cabecera:
        cab = ('<div class="cabeceraMagistrado" ><h3>NOMBRE APELLIDO</h3>'
               + (f'<h4 class="cargo2">{cargo}</h4>' if cargo else "")
               + (f'<p class="propuesta cursiva">A propuesta del {organo}</p>' if organo else "") + "</div>")
    lis = "".join(LI.format(href=h, texto=t) for h, t in items)
    return (f'<html>{cab}<div class="tab-content"><div role="tabpanel" class="tab-pane active" id="tab_nombramientos">'
            f"<h3>Nombramientos</h3><ul>{lis}</ul></div><div role=\"tabpanel\" id=\"tab_funciones\"><ul>"
            f'<li><a target="_blank" href="/otra.pdf">Real Decreto 1/2000, de 1 de enero, por el que se nombra Magistrado</a></li></ul></div></html>')


def _rd(n, dia, cuerpo):
    return f"Real Decreto {n}, de {dia}, por el que {cuerpo} a don NOMBRE APELLIDO."


NOMBRA = "se nombra Magistrado del Tribunal Constitucional"
CESE = "se declara el cese de don NOMBRE APELLIDO como Magistrado del Tribunal Constitucional."


def test_clasifica_las_lineas_de_la_ficha_incluidas_las_erratas_del_tribunal():
    c = tc.clasificar_item
    assert c(_rd("175/2014", "17 de marzo", NOMBRA)) == {"tipo": "nombramiento", "cargo": "magistrado", "numero": "175/2014", "fecha": "2014-03-17"}
    assert c("Real Decreto 259/2017, de 10 de marzo, por el que se declara el cese de don X como Vicepresidente del Tribunal Constitucional.")["cargo"] == "vicepresidente"
    # erratas reales: «defebrero», «de de diciembre», sin «de» ante el mes, «senombra», «se nombre», «Real decreto»
    assert c("Real Decreto 174/1989, de 21 defebrero, por el que se declara el cese de don X como Magistrado")["fecha"] == "1989-02-21"
    assert c("Real Decreto 2708/1998, de 16 de de diciembre, por el que se declara el cese de don X como Magistrado")["fecha"] == "1998-12-16"
    assert c("Real Decreto 812/1992, de 2 julio, por el que se declara el cese de don X como Magistrado")["fecha"] == "1992-07-02"
    assert c("Real Decreto 177/1989, de 21 de febrero, por el que senombra Magistrado del Tribunal Constitucional a don X")["tipo"] == "nombramiento"
    assert c("Real decreto 816/1992, de 2 de julio, por el que se nombre Magistrado del Tribunal Constitucional a don X")["tipo"] == "nombramiento"
    assert c("Real Decreto 355/1986, de 21 de febrero, por el que se cesa a don X como Magistrado del Tribunal Constitucional.")["tipo"] == "cese"
    # sin Real Decreto: la fecha solo si el texto la da
    assert c("El 15 de abril de 2015 falleció el Excmo. Sr. don X, Magistrado del Tribunal Constitucional.")["fecha"] == "2015-04-15"
    assert c("Renuncia como Magistrado.") == {"tipo": "renuncia", "cargo": "magistrado", "numero": None, "fecha": None}
    assert c("Corrección de errores del Real Decreto 263/2017, de 10 de marzo, por el que se nombra Magistrada")["tipo"] == "correccion_errores"
    assert c("Resolución de 8 de julio de 2024, de la Presidencia del Tribunal Constitucional, por la que se nombra")["tipo"] == "personal"
    assert c("Real Decreto 1390/2009, de 28 de agosto, por el que se nombra Fiscal Jefe de la Fiscalía ante el Tribunal")["cargo"] == "fiscal"


def test_parsea_ficha_solo_la_pestana_de_nombramientos():
    f = tc.parsear_ficha(74, _ficha([("/es/tribunal/nombramientos/BOE-A-2014-2873-Nombramiento Magistrado X.pdf", _rd("175/2014", "17 de marzo", NOMBRA)),
                                     ("/es/tribunal/nombramientos/CESE.pdf", _rd("259/2017", "10 de marzo", CESE))]))
    assert f["cargo_magistrado"] == "Magistrado (2014-2017 y 2017)" and f["organo_cabecera"] == "Senado"
    assert [i["numero"] for i in f["items"]] == ["175/2014", "259/2017"]  # no cuenta el enlace de otra pestaña
    assert f["items"][0]["boe_id_enlace"] == "BOE-A-2014-2873" and f["items"][1]["boe_id_enlace"] is None
    assert f["items"][0]["url_tc"].startswith("https://www.tribunalconstitucional.es/es/tribunal/nombramientos/BOE-A-2014-2873-Nombramiento%20Magistrado")
    assert f["url"].endswith("magistrados-detalle.aspx?ListItemId=74")


def test_las_fichas_que_no_son_de_magistrado_se_explican():
    m = lambda html: tc.motivo_no_parseada(tc.parsear_ficha(1, html))
    assert tc.motivo_no_parseada(tc.parsear_ficha(1, _ficha([("/a.pdf", _rd("175/2014", "17 de marzo", NOMBRA))]))) is None
    assert m(_ficha([("/a.pdf", "Real Decreto 1390/2009, de 28 de agosto, por el que se nombra Fiscal Jefe de la Fiscalía ante el Tribunal Constitucional a doña X.")], cargo=None, organo=None))[0] == "fiscal"
    assert m(_ficha([("/a.pdf", "Resolución de 8 de julio de 2024, de la Presidencia del Tribunal Constitucional, por la que se nombra")], cargo=None, organo=None))[0] == "personal_tribunal"
    assert m(_ficha([], cargo=None, organo=None))[0] == "sin_datos"          # hay cabecera pero nada más
    assert m(_ficha([], cargo=None, organo=None, cabecera=False))[0] == "inexistente"


def test_ficha_sin_cabecera_pero_con_decretos_se_parsea_desde_ellos():
    # como la ficha 67: sin cabecera; el cargo y el órgano salen de los Reales Decretos
    f = tc.parsear_ficha(67, _ficha([("/a.pdf", _rd("1117/2012", "20 de julio", NOMBRA))], cargo=None, organo=None, cabecera=False))
    assert tc.motivo_no_parseada(f) is None and f["cabecera"] is False and f["organo_cabecera"] is None


@pytest.fixture(autouse=True)
def _sin_sumarios_compartidos(tmp_path_factory, monkeypatch):
    monkeypatch.setattr(tc, "SUMARIOS_COMPARTIDOS", tmp_path_factory.mktemp("compartidos"))  # que no cuente lo que haya en datos/crudo


@pytest.fixture
def cache(tmp_path):
    """Tres fichas (como las de quien es reelegido el mismo día, quien renuncia y quien entra solo) y sus Reales Decretos."""
    dec, sumarios = tmp_path / "decretos", tmp_path / "sumarios"
    dec.mkdir()
    sumarios.mkdir()
    titulo = lambda n, d, c: _rd(n, d, c)
    xmls = {
        "BOE-A-2014-2873": _xml("BOE-A-2014-2873", "175/2014", "20140317", "20140318", titulo("175/2014", "17 de marzo", NOMBRA)),
        "BOE-A-2017-2631": _xml("BOE-A-2017-2631", "259/2017", "20170310", "20170311", "Real Decreto 259/2017, de 10 de marzo, por el que " + CESE, P1_CESE,
                                "Vengo en declarar el cese de don NOMBRE APELLIDO como Magistrado nombrado a propuesta del Senado, agradeciéndole."),
        "BOE-A-2017-2632": _xml("BOE-A-2017-2632", "260/2017", "20170310", "20170311", titulo("260/2017", "10 de marzo", NOMBRA)),
        "BOE-A-2017-2633": _xml("BOE-A-2017-2633", "261/2017", "20170310", "20170311", titulo("261/2017", "10 de marzo", NOMBRA)),
        "BOE-A-2022-12651": _xml("BOE-A-2022-12651", "661/2022", "20220728", "20220729", "Real Decreto 661/2022, de 28 de julio, por el que " + CESE,
                                 "De conformidad con lo dispuesto en el artículo 23 de la Ley Orgánica 2/1979, y por renuncia al cargo aceptada por el Presidente del Tribunal,",
                                 "Vengo en declarar el cese de don NOMBRE APELLIDO como Magistrado nombrado a propuesta del Senado."),
        "BOE-A-2024-15661": _xml("BOE-A-2024-15661", "757/2024", "20240729", "20240730", titulo("757/2024", "29 de julio", NOMBRA)),
    }
    for id_, x in xmls.items():
        (dec / f"{id_}.xml").write_bytes(x)
    (sumarios / "20170311.json").write_text(json.dumps(_sumario([
        {"identificador": "BOE-A-2017-2631", "titulo": "Real Decreto 259/2017, de 10 de marzo, por el que se declara el cese de don X."},
        {"identificador": "BOE-A-2017-2632", "titulo": "Real Decreto 260/2017, de 10 de marzo, por el que se nombra Magistrado a don X."},
        {"identificador": "BOE-A-2017-2633", "titulo": "Real Decreto 261/2017, de 10 de marzo, por el que se nombra Magistrado a don X."}])), encoding="utf-8")
    (sumarios / "20220729.json").write_text(json.dumps(_sumario([
        {"identificador": "BOE-A-2022-12651", "titulo": "Real Decreto 661/2022, de 28 de julio, por el que se declara el cese de don X."}])), encoding="utf-8")
    (sumarios / "20240730.json").write_text(json.dumps(_sumario([
        {"identificador": "BOE-A-2024-15661", "titulo": "Real Decreto 757/2024, de 29 de julio, por el que se nombra Magistrado a don X."}])), encoding="utf-8")
    fichas = {
        74: _ficha([("/BOE-A-2014-2873-x.pdf", _rd("175/2014", "17 de marzo", NOMBRA)), ("/c.pdf", "Real Decreto 259/2017, de 10 de marzo, por el que " + CESE),
                    ("/n.pdf", _rd("260/2017", "10 de marzo", NOMBRA))]),
        85: _ficha([("/n.pdf", _rd("261/2017", "10 de marzo", NOMBRA)), ("/c.pdf", "Real Decreto 661/2022, de 28 de julio, por el que " + CESE)], cargo="Magistrado (2017-2022)"),
        107: _ficha([("/n.pdf", _rd("757/2024", "29 de julio", NOMBRA))], cargo="Magistrado (2024)"),
        108: _ficha([("/p.pdf", "Acuerdo de la Presidencia, de 3 de septiembre de 2026, por el que se nombra Delegado")], cargo=None, organo=None),
        109: _ficha([], cargo=None, organo=None, cabecera=False),
    }
    return tmp_path, fichas


def test_construye_agregado_y_detalle(cache):
    tmp, fichas = cache
    agregado, detalle = tc.construir(fichas, tmp, red=False)
    r = {x["fecha"]: x for x in agregado["renovaciones"]}
    # 10/03/2017: dos nombramientos del Senado, uno de ellos de quien cesa ese mismo día (RD 259 cese por expiración y RD 260 nuevo)
    a = r["2017-03-10"]
    assert a["tipo"] == "renovacion" and a["entran"]["n"] == 2 and a["entran"]["por_organo"] == {"Senado": 2}
    assert a["salen"]["n"] == 1 and a["reelegidos_mismo_dia"] == [74] and a["entran_nuevos"] == 1
    assert a["salen"]["decretos"][0]["causa"] == "por expiración del plazo de nombramiento"
    assert a["entran"]["decretos"][0]["url"] == "https://www.boe.es/buscar/doc.php?id=BOE-A-2017-2632"
    # renuncia: cese con causa y órgano del propio RD; sin nombramiento ese día
    b = r["2022-07-28"]
    assert b["tipo"] == "cese_sin_nombramiento" and b["salen"]["decretos"][0]["causa"].startswith("por renuncia")
    # un nombramiento suelto: no se dice qué vacante cubre
    assert r["2024-07-29"]["tipo"] == "nombramiento_individual" and "pendiente" in agregado["criterio"]["vacantes"]
    assert agregado["en_cargo"] == {"n": 2, "por_organo": {"Senado": 2}, "fichas": [74, 107]}
    # no parseadas, con motivo
    assert agregado["fichas_no_parseadas"]["por_motivo"] == {"inexistente": [109], "personal_tribunal": [108]}
    # duración de RD a RD: el mandato 2014-2017 de la ficha 74, y el segundo, abierto
    m = {x["id"]: x for x in next(f for f in detalle["fichas"] if f["ficha"] == 74)["mandatos"]}
    assert (m["74-m1"]["desde"], m["74-m1"]["hasta"], m["74-m1"]["dias_entre_fechas_rd"]) == ("2014-03-17", "2017-03-10", 1089)
    assert m["74-m2"]["en_cargo"] and m["74-m2"]["dias_entre_fechas_rd"] is None
    # sin nombres en ninguna salida
    texto = json.dumps([agregado, detalle], ensure_ascii=False)
    assert "NOMBRE" not in texto and "APELLIDO" not in texto


def test_sin_red_lo_que_falta_queda_pendiente_sin_inventar(cache):
    tmp, fichas = cache
    vacio = tmp / "otro"
    agregado, detalle = tc.construir({107: fichas[107]}, vacio, red=False)
    e = detalle["fichas"][0]["eventos"][0]
    assert e["boe_id"] is None and e["organo_proponente"] == "Senado" and e["fuente_organo"] == "ficha"  # respaldo, y dicho
    assert agregado["renovaciones"][0]["entran"]["decretos"][0]["organo_fuente"] == "ficha"


def test_discrepancia_entre_cabecera_y_decreto_se_avisa(cache):
    tmp, fichas = cache
    fichas = {107: _ficha([("/n.pdf", _rd("757/2024", "29 de julio", NOMBRA))], cargo="Magistrado (2024)", organo="Congreso")}
    _, detalle = tc.construir(fichas, tmp, red=False)
    assert any("la cabecera dice Congreso y el Real Decreto 757/2024 dice Senado" in a for a in detalle["avisos"])
    assert detalle["fichas"][0]["eventos"][0]["organo_proponente"] == "Senado"  # manda el Real Decreto


def test_salida_sin_decreto_fallecimiento_con_y_sin_fecha(cache):
    tmp, _ = cache
    fichas = {5: _ficha([("/a.pdf", _rd("175/2014", "17 de marzo", NOMBRA)), ("/b.pdf", "El 15 de abril de 2015 falleció el Excmo. Sr. don X, Magistrado del Tribunal Constitucional.")],
                        cargo="Magistrado (2014-2015)"),
              6: _ficha([("/a.pdf", _rd("175/2014", "17 de marzo", NOMBRA)), ("/b.pdf", "Renuncia como Magistrado.")], cargo="Magistrado (2014)")}
    agregado, detalle = tc.construir(fichas, tmp, red=False)
    m5 = detalle["fichas"][0]["mandatos"][0]
    assert (m5["fin"], m5["hasta"], m5["dias_entre_fechas_rd"]) == ("fallecimiento", "2015-04-15", 394)
    m6 = detalle["fichas"][1]["mandatos"][0]
    assert (m6["fin"], m6["hasta"], m6["dias_entre_fechas_rd"]) == ("renuncia", None, None)  # sin fecha en la ficha: no se supone
    assert {(s["ficha"], s["tipo"], s["fecha"]) for s in agregado["salidas_sin_real_decreto"]} == {(5, "fallecimiento", "2015-04-15"), (6, "renuncia", None)}


def test_descarga_de_fichas_no_repite_lo_guardado_y_para_tras_varias_vacias(tmp_path, monkeypatch):
    monkeypatch.setattr(tc, "ULTIMA_CONOCIDA", 2)
    pedidas = []

    class R:
        status_code = 200

        def __init__(self, n):
            self.content = (_ficha([("/a.pdf", _rd("1/2012", "20 de julio", NOMBRA))]) if n <= 3 else _ficha([], cargo=None, organo=None, cabecera=False)).encode()

    monkeypatch.setattr(tc.descargar, "pedir", lambda url, cab, pausa: (pedidas.append(int(url.rsplit("=", 1)[1])), R(pedidas[-1]))[1])
    (tmp_path / "1.html").write_text(_ficha([("/a.pdf", _rd("1/2012", "20 de julio", NOMBRA))]), encoding="utf-8")
    fichas = tc.descargar_fichas(tmp_path, red=True, pausa=0)
    assert 1 not in pedidas                         # ya guardada: no se pide otra vez
    assert pedidas == [2, 3, 4, 5, 6, 7, 8, 9]       # 6 vacías seguidas pasada la última conocida y para
    assert sorted(fichas) == list(range(1, 10))
    pedidas.clear()
    tc.descargar_fichas(tmp_path, red=True, pausa=0)
    assert pedidas == [4, 5, 6, 7, 8, 9]         # solo se repiten las vacías posteriores a la última con datos
    pedidas.clear()
    assert sorted(tc.descargar_fichas(tmp_path, red=False)) == list(range(1, 10)) and pedidas == []


def test_decreto_fuera_de_la_ventana_de_15_dias_queda_sin_url_boe(cache):
    tmp, _ = cache
    # el sumario con el Real Decreto 260/2017 existe, pero a 20 días de la fecha de la ficha: fuera de la ventana
    fichas = {9: _ficha([("/n.pdf", _rd("260/2017", "18 de febrero", NOMBRA))], cargo="Magistrado (2017)")}
    _, detalle = tc.construir(fichas, tmp, red=False)
    e = detalle["fichas"][0]["eventos"][0]
    assert e["boe_id"] is None and "url_boe" not in e and e["organo_proponente"] == "Senado" and e["fuente_organo"] == "ficha"


def test_fecha_de_la_ficha_distinta_de_la_del_boe_se_avisa_y_manda_el_boe(cache):
    tmp, _ = cache
    fichas = {9: _ficha([("/BOE-A-2017-2632-x.pdf", _rd("260/2017", "11 de marzo", NOMBRA))], cargo="Magistrado (2017)")}
    _, detalle = tc.construir(fichas, tmp, red=False)
    e = detalle["fichas"][0]["eventos"][0]
    assert e["fecha"] == "2017-03-10" and "fecha en la ficha 2017-03-11 y en el BOE 2017-03-10" in e["aviso"]
    assert any("Real Decreto 260/2017" in a and "2017-03-11" in a for a in detalle["avisos"])


def test_el_agregado_aclara_que_salen_solo_cuenta_ceses_por_real_decreto(cache):
    tmp, fichas = cache
    agregado, _ = tc.construir(fichas, tmp, red=False)
    assert "ceses por Real Decreto" in agregado["criterio"]["salen"] and "16.5" in agregado["criterio"]["salen"]


def test_estado_http_distinto_de_200_se_avisa_salvo_tras_la_ultima_ficha_con_datos(tmp_path, monkeypatch):
    monkeypatch.setattr(tc, "ULTIMA_CONOCIDA", 2)
    pedidas = []

    class R:
        content = b""

        def __init__(self, n):
            self.status_code = 403 if n == 2 else 404

    monkeypatch.setattr(tc.descargar, "pedir", lambda url, cab, pausa: (pedidas.append(int(url.rsplit("=", 1)[1])), R(pedidas[-1]))[1])
    ficha = _ficha([("/a.pdf", _rd("1/2012", "20 de julio", NOMBRA))])
    (tmp_path / "1.html").write_text(ficha, encoding="utf-8")
    (tmp_path / "3.html").write_text(ficha, encoding="utf-8")
    avisos = []
    fichas = tc.descargar_fichas(tmp_path, red=True, pausa=0, avisos=avisos)
    assert sorted(fichas) == [1, 3]
    assert avisos == ["ficha 2: no se ha podido descargar (http_403); no se usa"]  # 4.. son 404 posteriores a la última con datos: sin aviso
    _, detalle = tc.construir(fichas, tmp_path, red=False, avisos_previos=avisos)
    assert detalle["avisos"][0] == avisos[0]


def test_hasta_limita_las_fichas(tmp_path):
    ficha = _ficha([("/a.pdf", _rd("1/2012", "20 de julio", NOMBRA))])
    for n in (1, 2, 3):
        (tmp_path / f"{n}.html").write_text(ficha, encoding="utf-8")
    assert sorted(tc.descargar_fichas(tmp_path, hasta=2, red=False)) == [1, 2]


DATOS = Path("datos/tc_renovaciones.json")


@pytest.mark.skipif(not DATOS.exists(), reason="datos/tc_renovaciones.json aún no generado")
def test_datos_reales_los_doce_actuales_y_renovaciones_conocidas():
    # PRUEBA DE HUMO sobre los datos publicados: fija el estado actual (12 en cargo, renovaciones hasta 2024). Tras una
    # nueva renovación habrá que actualizar estas cifras a propósito; si falla sin renovación, algo se ha roto al generar.
    a = json.loads(DATOS.read_text(encoding="utf-8"))
    assert a["en_cargo"]["fichas"] == [74, 84, 86, 91, 92, 93, 94, 97, 98, 99, 100, 107]
    assert a["en_cargo"]["por_organo"] == {"CGPJ": 2, "Congreso": 4, "Gobierno": 2, "Senado": 4}
    r = {x["fecha"]: x for x in a["renovaciones"]}
    assert (r["2017-03-10"]["entran"]["por_organo"], r["2017-03-10"]["reelegidos_mismo_dia"]) == ({"Senado": 4}, [74])
    assert r["2021-11-17"]["entran"]["por_organo"] == {"Congreso": 4}
    assert r["2022-12-30"]["entran"]["por_organo"] == {"CGPJ": 2, "Gobierno": 2}
    assert r["2022-07-28"]["salen"]["decretos"][0]["numero"] == "661/2022" and r["2024-07-29"]["entran"]["decretos"][0]["numero"] == "757/2024"
    assert all(x["boe_id"] for v in r.values() for lado in ("entran", "salen") for x in v[lado]["decretos"])  # todos localizados en el BOE
    no = a["fichas_no_parseadas"]["por_motivo"]
    assert 76 in no["fiscal"] and 67 not in sum(no.values(), []) and 70 not in sum(no.values(), [])
