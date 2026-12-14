"""Pruebas de boe.lector_decretos con XML y sumarios como los del BOE (recortados, sin nombres reales)."""

import json

from boe import lector_decretos as ld

P1_NOMBRA = ("De conformidad con lo dispuesto en los artículos 159 de la Constitución y 16 de la Ley Orgánica 2/1979, "
             "de 3 de octubre, del Tribunal Constitucional, y a propuesta del Senado,")
P1_CESE = ("De conformidad con lo dispuesto en los artículos 17.2 y 23 de la Ley Orgánica 2/1979, de 3 de octubre, "
           "del Tribunal Constitucional, y por expiración del plazo de nombramiento,")


def _xml(id_="BOE-A-2017-2632", numero="260/2017", fecha="20170310", pub="20170311", titulo=None, p1=P1_NOMBRA,
         p2="Vengo en nombrar Magistrado del Tribunal Constitucional a don NOMBRE APELLIDO SEGUNDO."):
    titulo = titulo or f"Real Decreto {numero}, de 10 de marzo, por el que se nombra Magistrado del Tribunal Constitucional a don NOMBRE APELLIDO SEGUNDO."
    return (f"<?xml version='1.0' encoding='UTF-8'?><documento><metadatos><identificador>{id_}</identificador>"
            f"<rango>Real Decreto</rango><fecha_disposicion>{fecha}</fecha_disposicion><numero_oficial>{numero}</numero_oficial>"
            f"<titulo>{titulo}</titulo><fecha_publicacion>{pub}</fecha_publicacion></metadatos>"
            f"<texto><p class='parrafo'>{p1}</p><p class='parrafo'>{p2}</p><p class='parrafo_2'>Dado en Madrid, el 10 de marzo de 2017.</p>"
            f"<p class='firma_rey'>FELIPE R.</p></texto></documento>").encode("utf-8")


def test_lee_nombramiento_sin_nombres():
    d = ld.leer_decreto_xml(_xml())
    assert (d["id"], d["fecha"], d["fecha_publicacion"], d["numero"]) == ("BOE-A-2017-2632", "2017-03-10", "2017-03-11", "260/2017")
    assert (d["tipo"], d["cargo"], d["organo_proponente"]) == ("nombramiento", "magistrado", "Senado")
    assert d["formula"] == P1_NOMBRA and d["causa"] is None
    assert d["url"] == "https://www.boe.es/buscar/doc.php?id=BOE-A-2017-2632"
    assert "NOMBRE" not in json.dumps(d)


def test_lee_cese_con_causa_y_organo_del_texto():
    titulo = "Real Decreto 259/2017, de 10 de marzo, por el que se declara el cese de don NOMBRE APELLIDO como Magistrado del Tribunal Constitucional."
    d = ld.leer_decreto_xml(_xml("BOE-A-2017-2631", "259/2017", titulo=titulo, p1=P1_CESE,
                                 p2="Vengo en declarar el cese en sus funciones de don NOMBRE APELLIDO como Magistrado del Tribunal "
                                    "Constitucional nombrado a propuesta del Senado, agradeciéndole los servicios prestados."))
    assert (d["tipo"], d["cargo"], d["organo_proponente"]) == ("cese", "magistrado", "Senado")
    assert d["causa"] == "por expiración del plazo de nombramiento"
    assert "NOMBRE" not in json.dumps(d)


def test_vocabulario_cerrado_de_organos():
    assert ld.organo_de("y a propuesta del Congreso de los Diputados,")[0] == "Congreso"
    assert ld.organo_de("a propuesta del Consejo General del Poder Judicial, ")[0] == "Consejo General del Poder Judicial"
    assert ld.organo_de("nombrado a propuesta del Gobierno,")[0] == "Gobierno"
    # no se adivina: «Presidente del Gobierno» o la ausencia de «a propuesta» no son el Gobierno
    assert ld.organo_de("a propuesta del Presidente del Gobierno")[0] is None
    assert ld.organo_de("Vengo en nombrar")[0] is None


def test_fecha_solo_si_esta_completa():
    assert ld.fecha_de("El 15 de abril de 2015 falleció") == "2015-04-15"
    assert ld.fecha_de("falleció en abril de 2015") is None
    assert ld.fecha_de("31 de febrero de 2015") is None


def test_leer_decreto_usa_la_cache_y_sin_red_no_pide(tmp_path, monkeypatch):
    monkeypatch.setattr(ld.descargar, "pedir", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no debe pedir")))
    assert ld.leer_decreto("BOE-A-2017-2632", tmp_path, red=False) is None
    (tmp_path / "BOE-A-2017-2632.xml").write_bytes(_xml())
    assert ld.leer_decreto("BOE-A-2017-2632", tmp_path, red=True)["organo_proponente"] == "Senado"


def _sumario(items):
    return {"data": {"sumario": {"diario": [{"seccion": [{"codigo": "2A", "departamento": {"nombre": "JEFATURA DEL ESTADO", "item": items}}]}]}}}


def test_localizar_decreto_por_el_sumario(tmp_path):
    (tmp_path / "20170311.json").write_text(json.dumps(_sumario([
        {"identificador": "BOE-A-2017-9999", "titulo": "Corrección de errores del Real Decreto 260/2017, de 10 de marzo, por el que se nombra Magistrado."},
        {"identificador": "BOE-A-2017-2631", "titulo": "Real Decreto 259/2017, de 10 de marzo, por el que se declara el cese de don X."},
        {"identificador": "BOE-A-2017-2632", "titulo": "Real Decreto 260/2017, de 10 de marzo, por el que se nombra Magistrado del Tribunal Constitucional a don X."},
    ])), encoding="utf-8")
    (tmp_path / "20170312.json").write_text("null", encoding="utf-8")  # domingo: sin BOE
    ids = lambda n, f="2017-03-10": ld.localizar_decreto(n, f, tmp_path, carpetas_lectura=(), red=False)
    assert ids("260/2017") == "BOE-A-2017-2632"
    assert ids("259/2017") == "BOE-A-2017-2631"
    assert ids("261/2017") is None          # no aparece: pendiente, no se inventa
    assert ids("260/2017", "2017-03-09") is None  # otra fecha
