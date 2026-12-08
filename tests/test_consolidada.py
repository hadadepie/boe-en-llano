"""Pruebas de boe/consolidada.py (vida de la norma). Sin red: respuestas
reducidas copiadas del formato real de la API de legislación consolidada."""

import json
from datetime import date, timedelta

from boe import consolidada

ANALISIS = {"status": {"code": "200"}, "data": [{
    "notas": {"nota": "Entrada en vigor, con las excepciones indicadas, el 3 de septiembre de 2026."},
    "referencias": {
        "anteriores": [{"anterior": [
            {"id_norma": "BOE-A-2023-625", "relacion": {"codigo": "270", "texto": "MODIFICA"},
             "texto": ", con efectos desde el 1 de septiembre de 2026, el art. 31 del Real Decreto-ley 1/2023"},
            {"id_norma": "BOE-A-2003-21614", "relacion": {"codigo": "440", "texto": "DE CONFORMIDAD con"},
             "texto": "la Ley 47/2003, de 26 de noviembre"},
        ]}],
        "posteriores": [{"posterior": [
            {"id_norma": "BOE-A-2026-24120", "relacion": {"codigo": "270", "texto": "SE MODIFICA"},
             "texto": "el art. 15.2, por Real Decreto-ley 38/2026, de 17 de noviembre"},
            {"id_norma": "BOE-A-2026-19420", "relacion": {"codigo": "301", "texto": "SE PUBLICA  Acuerdo de convalidación"},
             "texto": ", por Resolución de 16 de septiembre de 2026"},
        ]}],
    },
}]}


def test_leer_analisis():
    v = consolidada.leer_analisis(ANALISIS)
    assert v["entrada_en_vigor"] == "Entrada en vigor, con las excepciones indicadas, el 3 de septiembre de 2026."
    # Solo cambios reales en otras normas (no las meras citas "de conformidad con")
    assert [m["id"] for m in v["modifica"]] == ["BOE-A-2023-625"]
    assert v["modifica"][0]["texto"].startswith("con efectos desde")  # sin la coma inicial
    # Hechos posteriores ordenados por fecha; la que no trae año queda al final
    assert [h["id"] for h in v["despues"]] == ["BOE-A-2026-19420", "BOE-A-2026-24120"]
    assert v["despues"][0] == {"relacion": "Se publica acuerdo de convalidación",
                               "texto": "por Resolución de 16 de septiembre de 2026",
                               "id": "BOE-A-2026-19420", "fecha": "2026-09-16", "codigo": "301"}


def test_notas_como_lista_y_referencias_vacias():
    v = consolidada.leer_analisis({"data": [{"notas": [{"nota": "Efectos desde el 1 de enero hasta el 31 de diciembre de 2027."}],
                                             "referencias": []}]})
    assert v["entrada_en_vigor"].startswith("Efectos desde el 1 de enero")
    assert v["modifica"] == [] and v["despues"] == []


class Respuesta:
    def __init__(self, codigo, datos=None):
        self.status_code, self._datos = codigo, datos

    def json(self):
        return self._datos

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)


def test_norma_no_consolidada_y_cache(tmp_path, monkeypatch):
    llamadas = []
    def get(url, **k):
        llamadas.append(url)
        return Respuesta(404)
    monkeypatch.setattr(consolidada.requests, "get", get)
    norma = {"id": "BOE-A-2026-23896"}
    assert consolidada.vida_de(norma, tmp_path, hoy=date(2026, 11, 22))["consolidada"] is False
    consolidada.vida_de(norma, tmp_path, hoy=date(2026, 11, 22))
    assert len(llamadas) == 1  # la segunda vez usa la caché


def test_procesar_guarda_la_vida_en_la_norma(tmp_path, monkeypatch):
    monkeypatch.setattr(consolidada.requests, "get", lambda url, **k: Respuesta(200, ANALISIS))
    (tmp_path / "normas").mkdir()
    (tmp_path / "normas" / "BOE-A-2026-18429.json").write_text(json.dumps({"id": "BOE-A-2026-18429"}), encoding="utf-8")
    assert consolidada.procesar(tmp_path, hoy=date(2026, 11, 22)) == 1
    norma = json.loads((tmp_path / "normas" / "BOE-A-2026-18429.json").read_text(encoding="utf-8"))
    assert norma["vida"]["consolidada"] is True and len(norma["vida"]["despues"]) == 2
    assert consolidada.procesar(tmp_path, hoy=date(2026, 11, 22)) == 0  # sin cambios, no reescribe


def test_procesar_por_fechas_y_las_que_ya_tienen_vida(tmp_path, monkeypatch):
    pedidas = []  # solo los análisis; los metadatos van detrás de cada uno
    monkeypatch.setattr(consolidada.requests, "get",
                        lambda url, **k: (url.endswith("/analisis") and pedidas.append(url)) or Respuesta(200, ANALISIS))
    monkeypatch.setattr(consolidada.descargar.time, "sleep", lambda s: None)
    (tmp_path / "normas").mkdir()
    for id, fecha, vida in (("BOE-A-2023-1", "2023-09-05", None), ("BOE-A-2026-1", "2026-10-01", None),
                            ("BOE-A-2024-1", "2024-03-01", {"consolidada": True}),
                            ("BOE-A-2024-2", "2024-03-02", {"consolidada": False})):
        n = {"id": id, "fecha_publicacion": fecha}
        if vida:
            n["vida"] = vida
        (tmp_path / "normas" / f"{id}.json").write_text(json.dumps(n), encoding="utf-8")
    # La Action semanal: las recientes y las consolidadas con vida; ni las antiguas sin vida ni las no consolidadas.
    consolidada.procesar(tmp_path, hoy=date(2026, 11, 22), desde="2026-05-26", con_vida=True, turnos=1)
    assert sorted(u.split("/id/")[1].split("/")[0] for u in pedidas) == ["BOE-A-2024-1", "BOE-A-2026-1"]
    # Una tanda a mano: solo su intervalo.
    pedidas.clear()
    consolidada.procesar(tmp_path, hoy=date(2026, 11, 22), desde="2023-08-17", hasta="2023-12-31")
    assert [u.split("/id/")[1].split("/")[0] for u in pedidas] == ["BOE-A-2023-1"]


def test_un_corte_del_boe_se_reintenta(tmp_path, monkeypatch):
    llamadas = []

    def get(url, **k):
        llamadas.append(url)
        if len(llamadas) == 1:
            raise consolidada.requests.Timeout("lento")
        return Respuesta(200, ANALISIS)

    monkeypatch.setattr(consolidada.requests, "get", get)
    monkeypatch.setattr(consolidada.descargar.time, "sleep", lambda s: None)
    assert consolidada.descargar_analisis("BOE-A-2024-1", tmp_path, pausa=0) is not None
    assert len(llamadas) == 2


def test_las_antiguas_se_refrescan_por_turnos(tmp_path, monkeypatch):
    """Cada consolidada antigua, una vez cada 4 semanas; las recientes, todas las semanas."""
    pedidas = []
    monkeypatch.setattr(consolidada.requests, "get", lambda url, **k: (url.endswith("/analisis") and pedidas.append(url.split("/id/")[1].split("/")[0])) or Respuesta(200, ANALISIS))
    monkeypatch.setattr(consolidada.descargar.time, "sleep", lambda s: None)
    monkeypatch.setattr(consolidada, "DIAS_CACHE", -10**6)  # como en la Action: sin caché de datos/crudo
    (tmp_path / "normas").mkdir()
    antiguas = [f"BOE-A-2024-{i}" for i in range(1, 41)]
    for id in antiguas:
        (tmp_path / "normas" / f"{id}.json").write_text(json.dumps({"id": id, "fecha_publicacion": "2024-03-01", "vida": {"consolidada": True}}), encoding="utf-8")
    (tmp_path / "normas" / "BOE-A-2026-9.json").write_text(json.dumps({"id": "BOE-A-2026-9", "fecha_publicacion": "2026-10-01"}), encoding="utf-8")
    por_semana = []
    for semana in range(4):
        pedidas.clear()
        hoy = date(2026, 11, 22) + timedelta(weeks=semana)
        consolidada.procesar(tmp_path, hoy=hoy, desde="2026-05-26", con_vida=True)
        assert "BOE-A-2026-9" in pedidas  # la reciente, siempre
        por_semana.append({p for p in pedidas if p != "BOE-A-2026-9"})
    assert sorted(x for s in por_semana for x in s) == sorted(antiguas)  # cada antigua, exactamente una vez
    assert all(5 <= len(s) <= 15 for s in por_semana), [len(s) for s in por_semana]  # repartidas


METADATOS = {"status": {"code": "200"}, "data": [{"identificador": "BOE-A-2026-1", "estatus_derogacion": "S",
                                                  "estatus_anulacion": "N", "vigencia_agotada": "S"}]}


def _boe_con_metadatos(monkeypatch, metadatos):
    """El BOE de mentira: el análisis siempre responde; los metadatos, lo que diga `metadatos()`."""
    pedidas = []

    def get(url, **k):
        pedidas.append(url.rsplit("/", 1)[1])
        return metadatos() if url.endswith("/metadatos") else Respuesta(200, ANALISIS)

    monkeypatch.setattr(consolidada.requests, "get", get)
    monkeypatch.setattr(consolidada.descargar.time, "sleep", lambda s: None)
    return pedidas


def test_las_marcas_salen_de_los_metadatos_y_se_cachean(tmp_path, monkeypatch):
    pedidas = _boe_con_metadatos(monkeypatch, lambda: Respuesta(200, METADATOS))
    v = consolidada.vida_de({"id": "BOE-A-2026-1"}, tmp_path)
    assert v["marcas"] == {"derogada": True, "anulada": False, "vigencia_agotada": True}
    consolidada.vida_de({"id": "BOE-A-2026-1"}, tmp_path)
    assert pedidas == ["analisis", "metadatos"]


def test_sin_los_campos_en_la_respuesta_no_se_inventan_ni_se_borran_marcas(tmp_path, monkeypatch):
    _boe_con_metadatos(monkeypatch, lambda: Respuesta(200, {"data": [{"identificador": "X"}]}))
    assert "marcas" not in consolidada.vida_de({"id": "BOE-A-2026-1"}, tmp_path)
    anterior = {"marcas": {"derogada": True, "anulada": False, "vigencia_agotada": False}}
    assert consolidada.vida_de({"id": "BOE-A-2026-1", "vida": anterior}, tmp_path)["marcas"] == anterior["marcas"]


def test_si_fallan_los_metadatos_se_conservan_las_marcas(tmp_path, monkeypatch):
    def cortado():
        raise consolidada.requests.ConnectionError("sin conexión")

    marcas = {"derogada": False, "anulada": True, "vigencia_agotada": False}
    for fallo in (cortado, lambda: Respuesta(503)):
        _boe_con_metadatos(monkeypatch, fallo)
        v = consolidada.vida_de({"id": "BOE-A-2026-1", "vida": {"marcas": marcas}}, tmp_path)
        assert v["consolidada"] and v["marcas"] == marcas and v["despues"]
        assert "marcas" not in consolidada.vida_de({"id": "BOE-A-2026-1"}, tmp_path)
    assert not (tmp_path / "crudo" / "consolidada_metadatos").exists()


def _tres_consolidadas(carpeta):
    marcas = {"derogada": True, "anulada": False, "vigencia_agotada": False}
    (carpeta / "normas").mkdir()
    for i in range(1, 4):
        n = {"id": f"BOE-A-2026-{i}", "fecha_publicacion": "2026-10-01", "vida": {"consolidada": True, "marcas": marcas}}
        (carpeta / "normas" / f"{n['id']}.json").write_text(json.dumps(n), encoding="utf-8")
    return marcas


def _marcas_guardadas(carpeta):
    return [json.loads(p.read_text(encoding="utf-8"))["vida"].get("marcas") for p in sorted((carpeta / "normas").glob("*.json"))]


def test_si_caen_los_metadatos_no_se_vuelven_a_pedir_en_la_ejecucion(tmp_path, monkeypatch):
    def cortado():
        raise consolidada.requests.ConnectionError("sin conexión")

    for i, fallo in enumerate((cortado, lambda: Respuesta(503))):
        carpeta = tmp_path / str(i)
        carpeta.mkdir()
        marcas = _tres_consolidadas(carpeta)
        pedidas = _boe_con_metadatos(monkeypatch, fallo)
        consolidada.procesar(carpeta)
        # Un solo ciclo de reintentos (para la primera norma) y los análisis de las tres.
        assert pedidas.count("metadatos") == len(consolidada.descargar.ESPERAS_REINTENTO) + 1
        assert pedidas.count("analisis") == 3
        assert _marcas_guardadas(carpeta) == [marcas] * 3


def test_un_404_de_metadatos_no_corta_los_demas(tmp_path, monkeypatch):
    class NoEsta(Respuesta):
        def raise_for_status(self):
            raise consolidada.requests.HTTPError("404", response=self)

    marcas = _tres_consolidadas(tmp_path)
    pedidas = _boe_con_metadatos(monkeypatch, lambda: NoEsta(404))
    consolidada.procesar(tmp_path)
    assert pedidas.count("metadatos") == 3
    assert _marcas_guardadas(tmp_path) == [marcas] * 3
