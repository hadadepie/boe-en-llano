"""Pruebas de boe/relaciones.py y boe/avisos.py. Solo datos de ejemplo (la Action pasa las pruebas antes de
descargar: no pueden depender de lo que haya en datos/)."""

import json
import re
from pathlib import Path

from boe import avisos, relaciones

APP = (Path(__file__).resolve().parent.parent / "web" / "app.js").read_text(encoding="utf-8")


def test_el_catalogo_se_normaliza_como_vida_despues_y_el_codigo_sale_del_texto():
    assert relaciones.CATALOGO["301"] == "Se publica acuerdo de convalidación"
    assert relaciones.CATALOGO["217"] == "Se deroga tácitamente"
    assert relaciones.codigo_de({"relacion": "Se deroga"}) == "210"
    assert relaciones.codigo_de({"relacion": "Recurso"}) == "552"
    assert relaciones.codigo_de({"relacion": "Recurso", "codigo": "694"}) == "694"
    assert relaciones.codigo_de({"relacion": "Se inventa"}) is None


def test_los_patrones_de_python_son_los_de_app_js():
    assert relaciones.DECLARA_DESPUES.pattern == re.search(r"const DECLARA_DESPUES = /(.+)/i;", APP).group(1)
    assert [p.pattern for p in relaciones.NOTAS_SIN_VIGENCIA] == re.findall(r"patron: /(.+?)/, texto:", APP)


def test_lo_que_python_da_por_tratado_esta_en_app_js():
    def textos(bloque):
        return set(re.findall(r'"([^"]+)"', bloque))

    grupos = set().union(*(textos(b) for b in re.findall(r"relaciones: \[(.*?)\]", APP, re.DOTALL)))
    aparte = textos(re.search(r"const RELACIONES_APARTE = \[(.*?)\];", APP).group(1))
    assert {relaciones.CATALOGO[c] for c in relaciones.EN_GRUPOS_WEB} == grupos & set(relaciones.CATALOGO.values())
    assert {relaciones.CATALOGO[c] for c in relaciones.APARTE_EN_WEB} == aparte


def _norma(despues=(), notas=(), marcas=None):
    hechos = [{"relacion": r, "texto": t, "id": f"BOE-A-2026-{i}"} for i, (r, t) in enumerate(despues)]
    vida = {"consolidada": True, "notas": list(notas), "despues": hechos}
    if marcas:
        vida["marcas"] = {"derogada": False, "anulada": False, "vigencia_agotada": False, **marcas}
    return {"id": "BOE-A-2025-1", "vida": vida}


def test_lo_conocido_no_avisa():
    norma = _norma(
        [("Se modifica", "por otra"), ("Se publica acuerdo de convalidación", "por Resolución"),
         ("Se declara", "la nulidad del art. 1"), ("Se declara", "en el Recurso 1/2024, su desestimación"),
         ("Se declara", "en el recurso de inconstitucionalidad 2/2024, la pérdida sobrevenida de objeto"),
         ("Se declara", "en la Cuestión 3/2024, la extinción por la pérdida sobrevenida del objeto y la constitucionalidad"),
         ("Se declara", "el levantamiento de la suspensión del art. 2"), ("Se declara", "la suspensión cautelar del art. 1")],
        ["Entrada en vigor el 1 de enero de 2025.", "Vigencia hasta el 31 de diciembre de 2026.",
         "Esta disposición dejará de estar vigente el 31 de diciembre de 2028.",
         "La derogación del Decreto 1/2000, de 1 de mayo, se establece por la modificación de la Ley 2/2001.",
         "La derogación del Real Decreto 1566/1998, de 17 de julio, tiene efectos desde el 15 de mayo de 2025.",
         "El dejar sin efecto la derogación de la disposición adicional 9 se establece de acuerdo con otra.",
         "Contiene : relación de normas derogadas.", "Publicada en el BOA núm. 134."])
    assert avisos.revisar([norma, {"id": "BOE-A-2025-2"}]) == []


def test_avisa_de_relaciones_declaraciones_y_notas_sin_reconocer():
    norma = _norma(
        [("Se interpreta", "por Sentencia"), ("Se inventa", "algo"), ("Se declara", "que no es de aplicación"),
         ("Se declara", "en el Recurso 1/2024, la desestimación y la inconstitucionalidad y nulidad del art. 2")],
        ["La derogación de esta norma se establece por otra.", "Se suspende la vigencia del art. 3."])
    salida = avisos.revisar([norma])
    assert len(salida) == 6 and all(a.startswith("BOE-A-2025-1: ") for a in salida)
    texto = "\n".join(salida)
    for trozo in ("«Se interpreta» (código 402)", "«Se inventa» (código desconocido)", "sin reconocer: «que no es de aplicación»",
                  "menciona nulidad o inconstitucionalidad", "«La derogación de esta norma", "«Se suspende la vigencia"):
        assert trozo in texto, trozo


def test_avisa_de_una_marca_que_la_tarjeta_no_dice():
    marca = {"derogada": True}
    sin_senal = _norma([("Se modifica", "por otra")], marcas=marca)
    assert avisos.revisar([sin_senal]) == [
        "BOE-A-2025-1: el BOE la marca como derogada y «Después» no lo dice"]
    for norma in (_norma([("Se deroga tácitamente", "por otra")], marcas=marca),
                  _norma([("Se deja sin efecto", "por otra")], marcas=marca),
                  _norma([("Se anula", "por Sentencia")], marcas={"anulada": True}),
                  _norma([("Se declara", "la nulidad del art. 1")], marcas=marca),
                  _norma(notas=["Esta disposición ha dejado de estar vigente"], marcas=marca),
                  _norma(marcas={"derogada": False})):
        assert avisos.revisar([norma]) == [], norma
    sentencia = {"id": "BOE-A-2026-9", "normas": [{"id": "BOE-A-2025-1", "resultado": "nulidad"}]}
    assert avisos.revisar([sin_senal], [sentencia]) == []


def test_en_la_action_salen_como_avisos_y_en_el_resumen_y_nunca_falla(tmp_path, monkeypatch, capsys):
    (tmp_path / "normas").mkdir()
    (tmp_path / "normas" / "BOE-A-2025-1.json").write_text(json.dumps(_norma([("Se interpreta", "x")])), encoding="utf-8")
    (tmp_path / "normas" / "BOE-A-2025-2.json").write_text("{roto", encoding="utf-8")
    resumen = tmp_path / "resumen.md"
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(resumen))
    avisos.main(tmp_path)
    salida = capsys.readouterr().out
    assert salida.count("::warning::") == 2 and "Avisos: 2" in salida
    assert "«Se interpreta»" in resumen.read_text(encoding="utf-8")
    (tmp_path / "sentencias_tc.json").write_text("{roto", encoding="utf-8")
    avisos.main(tmp_path)  # ni con un archivo roto lanza nada
    assert "No se pudieron calcular los avisos" in capsys.readouterr().out
